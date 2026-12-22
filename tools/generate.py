"""Finite contract compiler. No implementation formulas are translated."""
import json, sys
from pathlib import Path

def fields(d, kinds):
    return [(k,s) for kind in kinds for k,s in d.get(kind,{}).items()]

def inputs(d):
    return fields(d,("inputs","params","state"))

def outputs(d):
    return fields(d,("outputs",))+[(k+"_next",s) for k,s in d.get("state",{}).items()]

def lit(v):
    return str(v).lower() if isinstance(v,bool) else str(v)

def bound(v, env):
    return env[v] if isinstance(v,str) else lit(v)

def qset(s,env):
    if "values" in s:return "Set("+", ".join(map(lit,s["values"]))+")"
    return f"{bound(s['min'],env)}.to({bound(s['max'],env)})"

def domain(s,env):
    if "values" in s:return s["values"]
    def b(v):return env[v] if isinstance(v,str) else v
    return range(b(s["min"]),b(s["max"])+1)

def validate(g):
    nodes,defs,root=g["nodes"],g["definitions"],g["root"]
    def source_type(src):
        a,b=src.split(".")
        return (root["inputs"][b] if a=="root" else defs[nodes[a]["use"]]["outputs"][b])["type"]
    for name,n in nodes.items():
        d=defs[n["use"]]
        for port,s in d["inputs"].items():
            if port not in n["inputs"]:raise ValueError(f"{name}: unconnected input {port}")
            src=n["inputs"][port]
            try:
                if source_type(src)!=s["type"]:raise ValueError(f"{name}: incompatible {src} -> {name}.{port}")
            except KeyError:raise ValueError(f"{name}: unconnected source {src}")
        if set(n["inputs"])!=set(d["inputs"]):raise ValueError(f"{name}: unexpected inputs")
    order=[]; active=set(); origins={}
    def visit(name):
        if name in active:raise ValueError(f"{name}: cycle")
        if name in origins:return origins[name]
        active.add(name); roots=set()
        for src in nodes[name]["inputs"].values():
            a,b=src.split(".")
            roots.update([b] if a=="root" else visit(a))
        if len(roots)!=1:raise ValueError(f"{name}: inputs from different root ports {sorted(roots)}")
        active.remove(name); origins[name]=roots; order.append(name)
        return roots
    for name in sorted(nodes):visit(name)
    for k,v in root["outputs"].items():source_type(v)
    return order,origins

def contract(name,d):
    args=inputs(d)+outputs(d)
    params=", ".join(f"{k}: {s['type']}" for k,s in args)
    env={k:k for k,_ in args}
    conditions=list(d["conditions"])
    # Output domains are part of the contract, not a calculation of output values.
    conditions += [f"{k}.in({qset(s,env)})" for k,s in outputs(d)]
    return "pure def holds_"+name+"("+params+"): bool = and {\n    "+",\n    ".join(conditions)+"\n  }"

def choices(name,d):
    ins=inputs(d); outs=outputs(d)
    params=", ".join(f"{k}: {s['type']}" for k,s in ins)
    env={k:k for k,_ in ins}
    sets=", ".join(qset(s,env) for _,s in outs)
    actual=[k for k,_ in ins]+[f"candidate._{i+1}" for i in range(len(outs))]
    result_type="Set[("+", ".join(s["type"] for _,s in outs)+")]"
    return f"pure def choices_{name}({params}): {result_type} = tuples({sets}).filter(candidate => holds_{name}("+", ".join(actual)+"))"

def rusttype(s):return {"int":"i64","bool":"bool"}[s["type"]]
def generate(graph_path="graph.json", dest="generated"):
    g=json.loads(Path(graph_path).read_text()); order,origins=validate(g)
    root,nodes,defs=g["root"],g["nodes"],g["definitions"]
    out=Path(dest);out.mkdir(parents=True,exist_ok=True)
    q=["module Bridge {"]
    for name,d in sorted(defs.items()):
        q+=["  "+contract(name,d),"  "+choices(name,d)]
    # Keep root-visible outputs and all state; use aliases to preserve invariant text.
    variables={}; initial={}; states={}
    for name in order:
        d=defs[nodes[name]["use"]]
        states[name]={}
        for k,s in d.get("state",{}).items():
            field=name+"__"+k;states[name][k]=field
            variables[field]=s;initial[field]=s["init"]
    for k,src in root["outputs"].items():
        n,p=src.split(".");s=defs[nodes[n]["use"]]["outputs"][p]
        variables["root__"+k]=s;initial["root__"+k]=False if s["type"]=="bool" else 0
    q += [f"  var {k}: {s['type']}" for k,s in variables.items()]
    q += ["  action init = all {",",\n".join(f"    {k}' = {lit(v)}" for k,v in initial.items()),"  }"]
    invariants=[]
    for name in order:
        d=defs[nodes[name]["use"]]
        if states[name]:
            q.append("  val "+name+" = { "+", ".join(f"{k}: {v}" for k,v in states[name].items())+" }")
        if "invariant" in d:
            args=fields(d,("params","state"))
            q.append("  pure def inv_"+name+"("+", ".join(f"{k}: {s['type']}" for k,s in args)+"): bool = "+d["invariant"])
            values=[lit(v) for v in nodes[name].get("params",{}).values()]+list(states[name].values())
            invariants.append("inv_"+name+"("+", ".join(values)+")")
    if root.get("invariant"):invariants.append(root["invariant"])
    q += ["  val inv = and {",",\n".join("    "+i for i in invariants),"  }"]
    rust=["#![allow(non_snake_case)]","use std::io::{self, BufRead};"]
    for name in sorted(defs):rust.append(f'#[path = "../nodes/{name}.rs"] mod node_{name};')
    rust+=["fn main() {"]+[f" let mut {k}: {rusttype(s)} = {lit(initial[k])};" for k,s in variables.items()]
    rust+=[" for line in io::stdin().lock().lines() {","  let line = line.unwrap();","  let parts: Vec<i64> = line.split_whitespace().map(|x| x.parse().unwrap()).collect();","  if parts.is_empty() {"]
    rust += [f"    {k} = {lit(v)};" for k,v in initial.items()]+["    continue;","  }","  let value = parts[1];","  match parts[0] {"]
    mapping={"order":order,"states":states,"fields":list(variables),"ports":list(root["inputs"]),"events":{}}
    for i,(port,s) in enumerate(root["inputs"].items()):
        qa={f"root.{port}":"value"}; ra=dict(qa); updates={}; rc=[]
        q += [f"  action event_{i} = {{",f"    nondet value = {qset(s,{})}.oneOf()"]
        for name in order:
            if port not in origins[name]:continue
            n=nodes[name];d=defs[n["use"]]
            qi=[qa[n["inputs"][k]] for k in d["inputs"]]+[lit(n["params"][k]) for k in d.get("params",{})]+list(states[name].values())
            ri=[ra[n["inputs"][k]] for k in d["inputs"]]+[lit(n["params"][k]) for k in d.get("params",{})]+list(states[name].values())
            candidate="pick__"+name
            q.append(f"    nondet {candidate} = choices_{n['use']}("+", ".join(qi)+").oneOf()")
            targets=[]
            for j,(k,_) in enumerate(outputs(d)):
                local=f"new__{name}__{k}";targets.append(local)
                q.append(f"    val {local} = {candidate}._{j+1}")
                if k in d["outputs"]:qa[name+"."+k]=local;ra[name+"."+k]=local
                else:updates[states[name][k.removesuffix("_next")]]=local
            rc.append("    let ("+", ".join(targets)+",) = node_"+n["use"]+"::run("+", ".join(ri)+");")
        for k,src in root["outputs"].items():
            if src in qa:updates["root__"+k]=qa[src]
        q += ["    all {",",\n".join(f"      {k}' = {updates.get(k,k)}" for k in variables),"    }","  }"]
        rust += [f"   {i} => {{"]+rc+[f"    {k} = {v};" for k,v in updates.items()]+["   }"]
        mapping["events"][port]={"nodes":[n for n in order if port in origins[n]]}
    q += ["  action step = any {",",\n".join(f"    event_{i}" for i in range(len(root["inputs"]))),"  }","}"]
    rust += ['   _ => panic!("invalid port"),',"  }",'  println!("'+",".join("{}" for _ in variables)+'", '+", ".join(variables)+");"," }","}"]
    (out/"bridge.qnt").write_text("\n".join(q)+"\n")
    (out/"main.rs").write_text("\n".join(rust)+"\n")
    (out/"map.json").write_text(json.dumps(mapping,indent=2)+"\n")
    return mapping

if __name__=="__main__":
    try:generate(*sys.argv[1:])
    except (ValueError,KeyError) as e:print(e,file=sys.stderr);sys.exit(1)
