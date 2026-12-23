"""Trusted-base proposal gate and exhaustive isolated contract checks."""
import itertools,json,subprocess,sys,tempfile
from pathlib import Path
from generate import inputs,outputs,domain,contract,lit,rusttype,validate,instance_specs

class Rejected(Exception):pass
class Blocked(Exception):pass
def process(args,**kw):
    return subprocess.run(args,text=True,capture_output=True,**kw)

def checked(args,**kw):
    p=process(args,**kw)
    if p.returncode:raise Blocked("command failed: "+" ".join(map(str,args))+"\n"+p.stdout+p.stderr)
    return p.stdout

def combinations(d):
    items=inputs(d); ordered=list(d.get("params",{}).items())+list(d["inputs"].items())+list(d.get("state",{}).items())
    def walk(i,env):
        if i==len(ordered):
            yield tuple(env[k] for k,_ in items);return
        k,s=ordered[i]
        for v in domain(s,env):yield from walk(i+1,dict(env,**{k:v}))
    return list(walk(0,{}))

def ast_policy(name,source):
    import os
    manifest=Path(__file__).resolve().parent/"ast"/"Cargo.toml"
    binary=Path(os.environ.get("NODE_POLICY",str(manifest.parent/"target"/"debug"/"node-policy")))
    if not binary.exists():
        checked(["cargo","build","--quiet","--manifest-path",str(manifest)])
    res=process([str(binary)],input=source,timeout=10)
    if res.returncode==1:
        # "compilation rejected" retains the R4 diagnostic contract: rejection
        # occurs in the AST preflight, before invoking rustc on untrusted input.
        raise Rejected(f"{name}: isolated compilation rejected by AST preflight; purity forbidden syntax; input=source state=source\n"+res.stderr)
    if res.returncode:raise Blocked("AST tool failed: "+res.stderr)

def compile_rows(name,d,source,rows):
    ast_policy(name,source)
    with tempfile.TemporaryDirectory() as td:
        p=Path(td); lib=p/"node.rs"
        lib.write_text("#![no_std]\n#![forbid(unsafe_code)]\n"+source)
        cmd=["rustc","--edition=2021","--crate-type=rlib","--crate-name=isolated",str(lib),"-o",str(p/"libisolated.rlib")]
        res=process(cmd)
        if res.returncode:
            raise Rejected(f"{name}: isolated no_std/forbid(unsafe_code) compilation rejected; input=source state=source\n"+res.stderr)
        args=inputs(d); outs=outputs(d)
        parse=[]
        for i,(k,s) in enumerate(args):parse.append(f"let {k}: {rusttype(s)} = words[{i}].parse().unwrap();")
        names=[f"o{i}" for i in range(len(outs))]
        body="use std::io::{self, BufRead};\nfn main(){ for line in io::stdin().lock().lines(){let line=line.unwrap();let words:Vec<&str>=line.split_whitespace().collect();\n"
        body+="\n".join(parse)+"\nlet ("+", ".join(names)+",)=isolated::run("+", ".join(k for k,_ in args)+");\n"
        body+='println!("'+",".join("{}" for _ in names)+'",'+", ".join(names)+");}}\n"
        runner=p/"runner.rs";runner.write_text(body)
        res=process(["rustc","--edition=2021",str(runner),"--extern",f"isolated={p/'libisolated.rlib'}","-o",str(p/"runner")])
        if res.returncode:raise Rejected(f"{name}: signature mismatch; input=source state=source\n"+res.stderr)
        res=process([str(p/"runner")],input="\n".join(" ".join(map(lit,row)) for row in rows)+"\n",timeout=30)
        if res.returncode:raise Rejected(f"{name}: execution failure; input=domain state=domain\n"+res.stderr)
        result=[]
        for line in res.stdout.splitlines():
            vals=line.split(",")
            if len(vals)!=len(outs):raise Blocked("output arity")
            result.append(tuple(v=="true" if s["type"]=="bool" else int(v) for v,(_,s) in zip(vals,outs)))
        if len(result)!=len(rows):raise Blocked("output row count")
        return result

def quint_check(name,d,rows,result):
    # All concrete inputs and outputs are supplied to Quint, not interpreted in Python.
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)/"contracts.qnt"
        def evaluate(ids):
            lines=["module Contracts {","  "+contract(name,d)]
            for i in ids:
                args=", ".join(map(lit,rows[i]+result[i]))
                lines.append(f"  run row_{i:04d}Test = assert(holds_{name}({args}))")
            p.write_text("\n".join(lines+["}"])+"\n")
            return process(["quint","test",str(p),"--backend=typescript","--verbosity","2"],timeout=90)
        all_ids=list(range(len(rows)));r=evaluate(all_ids)
        if r.returncode==0:return
        log=r.stdout+"\n"+r.stderr
        # Diagnose using a separate successful typecheck, then identify failed rows.
        t=process(["quint","typecheck",str(p)])
        if t.returncode:raise Blocked("Quint contract module invalid\n"+t.stdout+t.stderr)
        # Confirm a concrete failing row by recursively checking the same tests.
        ids=all_ids
        while len(ids)>1:
            mid=len(ids)//2
            sub=ids[:mid]
            if evaluate(sub).returncode:ids=sub
            else:ids=ids[mid:]
        final=evaluate(ids)
        if final.returncode==0 or "QNT508" not in final.stdout+final.stderr:raise Blocked("Quint assertion failure could not be localized\n"+log)
        i=ids[0]; args=dict(zip((k for k,_ in inputs(d)),rows[i]))
        state={k:args[k] for k in d.get("state",{})}
        ins={k:args[k] for k in d["inputs"]}
        params={k:args[k] for k in d.get("params",{})}
        raise Rejected(f"{name}: Quint contract failure; input={ins} params={params} state={state} result={dict(zip((k for k,_ in outputs(d)),result[i]))}\n"+final.stdout+final.stderr)

def isolated(name,d,source):
    rows=combinations(d);result=compile_rows(name,d,source,rows)
    quint_check(name,d,rows,result)
    print(f"ISOLATED {name} {len(rows)} combinations PASS",flush=True)
    return dict(zip(rows,result))

def git(*args):
    return checked(["git",*args]).strip()

def proposal(base,head):
    # The workflow checks out base before invoking this file.
    if git("rev-parse","HEAD")!=git("rev-parse",base):raise Blocked("gate is not running from base")
    g=json.loads(git("show",base+":graph.json"))
    changes=git("diff","--no-renames","--name-only",base+"..."+head).splitlines()
    allowed={"nodes/"+n+".rs":n for n in g["definitions"]}
    if len(changes)!=1 or changes[0] not in allowed:
        raise Rejected("SCOPE REJECTED: "+repr(changes)+"; exactly one node .rs required")
    path=changes[0];name=allowed[path]
    status=git("diff","--no-renames","--name-status",base+"..."+head)
    if status!="M\t"+path:raise Rejected("SCOPE REJECTED: expected modification, got "+status)
    source=git("show",head+":"+path)
    isolated(name,g["definitions"][name],source)
    for path,definition,spec in instance_specs(g):
        if definition==name:isolated(definition,spec,source)
    print("PROPOSAL PASS",name,flush=True)

if __name__=="__main__":
    try:proposal(*sys.argv[1:])
    except Rejected as e:print(e);sys.exit(1)
    except Exception as e:print("BLOQUEADO",e);sys.exit(2)
