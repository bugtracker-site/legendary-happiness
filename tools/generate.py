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


def params_for(d,n,outer=None):
    outer=outer or {}; bindings=n.get("params",{})
    if set(bindings)!=set(d.get("params",{})):raise ValueError("parameter bindings do not match declaration")
    result={}
    for k,s in d.get("params",{}).items():
        v=bindings[k]
        if isinstance(v,str) and v.startswith("$"):v=outer[v[1:]]
        if v not in domain(s,result):raise ValueError(f"parameter {k} outside range: {v}")
        result[k]=v
    return result

def finite(s,env):
    return set(domain(s,env))

def flatten(g):
    import copy
    g=copy.deepcopy(g)
    if not g.get("composites"):return g
    defs=g["definitions"]; comps=g["composites"]; leaves={}; aliases={}; sa={}; boundaries=[]; paths={}; groups={}
    def ref(src,prefix):
        a,b=src.split(".")
        if a=="root":return (prefix or "root")+"."+b
        return (prefix+"__" if prefix else "")+a+"."+b
    def expand(nodes,prefix,outer,stack):
        for local,n in nodes.items():
            name=(prefix+"__" if prefix else "")+local
            d=defs.get(n["use"],comps.get(n["use"]))
            if d is None:raise ValueError(f"{name}: unknown definition")
            try:params=params_for(d,n,outer)
            except (ValueError,KeyError) as e:raise ValueError(f"{name}: {e}") from e
            ins={}
            for k in d["inputs"]:
                if k not in n["inputs"]:raise ValueError(f"{name}: unconnected input {k}")
                ins[k]=ref(n["inputs"][k],prefix)
            if set(ins)!=set(n["inputs"]):raise ValueError(f"{name}: unexpected inputs")
            if n["use"] in comps:
                if n["use"] in stack:raise ValueError(f"{name}: recursive composite cycle")
                groups[name]={"params":params,"definition":n["use"]}
                for k,src in ins.items():
                    aliases[name+"."+k]=src
                    boundaries.append((src,name+"."+k,d["inputs"][k],params))
                expand(d["nodes"],name,params,stack+[n["use"]])
                for k,src in d["exports"].items():
                    aliases[name+"."+k]=ref(src,name)
                    boundaries.append((ref(src,name),name+"."+k,d["outputs"][k],params))
                for k,src in d.get("state_exports",{}).items():sa[name+"."+k]=ref(src,name)
            else:
                leaves[name]=dict(n,params=params,inputs=ins)
                paths[name]="root/"+name.replace("__","/")
    expand(g["nodes"],"",{},[])
    def resolve(src,table):
        seen=set()
        while src in table:
            if src in seen:raise ValueError(f"{src}: alias cycle")
            seen.add(src);src=table[src]
        return src
    for n in leaves.values():n["inputs"]={k:resolve(v,aliases) for k,v in n["inputs"].items()}
    g["root"]["outputs"]={k:resolve(v,aliases) for k,v in g["root"]["outputs"].items()}
    g["nodes"]=leaves;g["paths"]=paths;g["groups"]=groups
    g["state_aliases"]={k:resolve(v,sa) for k,v in sa.items()}
    g["boundaries"]=[(resolve(src,aliases),dst,s,env) for src,dst,s,env in boundaries]
    return g

def ranges(g,order):
    nodes,defs,root=g["nodes"],g["definitions"],g["root"]
    result={"root."+k:(s["type"],finite(s,{})) for k,s in root["inputs"].items()}
    for name in order:
        n=nodes[name];d=defs[n["use"]]
        try:p=params_for(d,n)
        except (ValueError,KeyError) as e:raise ValueError(f"{name}: {e}") from e
        for k,s in d["inputs"].items():
            src=n["inputs"][k]; t,values=result[src]; target=finite(s,p)
            if t!=s["type"] or not values<=target:
                raise ValueError(f"{src} -> {name}.{k}: incompatible range {sorted(values)} not contained in {sorted(target)}")
        for k,s in d.get("state",{}).items():
            if s["init"] not in finite(s,p):raise ValueError(f"{name}.{k}: initial state outside range")
        for k,s in d["outputs"].items():
            effective=n.get("output_ranges",{}).get(k,s); vals=finite(effective,p)
            if effective["type"]!=s["type"] or not vals<=finite(s,p):raise ValueError(f"{name}.{k}: invalid instance output range")
            result[name+"."+k]=(s["type"],vals)
    for src,dst,s,p in g.get("boundaries",[]):
        t,vals=result[src]
        if t!=s["type"] or not vals<=finite(s,p):raise ValueError(f"{src} -> {dst}: incompatible range")
    return result

def instance_specs(raw):
    import copy
    g=flatten(raw);order,_=validate(g);rs=ranges(g,order)
    for name in order:
        n=g["nodes"][name];d=copy.deepcopy(g["definitions"][n["use"]])
        for k,v in n.get("params",{}).items():d["params"][k]={"type":d["params"][k]["type"],"values":[v]}
        for k,src in n["inputs"].items():
            t,values=rs[src];d["inputs"][k]={"type":t,"values":sorted(values)}
        for k,s in n.get("output_ranges",{}).items():d["outputs"][k]=s
        yield g.get("paths",{}).get(name,"root/"+name),n["use"],d

def rust_range(expr,s,env,label):
    if "values" in s:
        cond=" || ".join(f"{expr} == {lit(v)}" for v in s["values"]) or "false"
    else:
        cond=f"{expr} >= {bound(s['min'],env)} && {expr} <= {bound(s['max'],env)}"
    return '    assert!('+cond+', "range violation '+label+': {}", '+expr+');'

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
    g=flatten(json.loads(Path(graph_path).read_text())); order,origins=validate(g); rs=ranges(g,order)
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
    if g.get("trace"):
        variables.update(last_port={"type":"int"},last_value={"type":"int"},range_ok={"type":"bool"})
        initial.update(last_port=-1,last_value=0,range_ok=True)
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
    alias_records={}
    for alias,target in g.get("state_aliases",{}).items():
        name,k=alias.split(".");leaf,field=target.split(".")
        alias_records.setdefault(name,{})[k]=states[leaf][field]
    for name,record in alias_records.items():
        q.append("  val "+name+" = { "+", ".join(f"{k}: {v}" for k,v in record.items())+" }")
    if root.get("invariant"):invariants.append(root["invariant"])
    if g.get("trace"):invariants.append("range_ok")
    q += ["  val inv = and {",",\n".join("    "+i for i in invariants),"  }"]
    rust=["#![allow(non_snake_case)]","use std::io::{self, BufRead};"]
    for name in sorted(defs):rust.append(f'#[path = "../nodes/{name}.rs"] mod node_{name};')
    rust+=["fn main() {"]+[f" let mut {k}: {rusttype(s)} = {lit(initial[k])};" for k,s in variables.items()]
    rust+=[" for line in io::stdin().lock().lines() {","  let line = line.unwrap();","  let parts: Vec<i64> = line.split_whitespace().map(|x| x.parse().unwrap()).collect();","  if parts.is_empty() {"]
    rust += [f"    {k} = {lit(v)};" for k,v in initial.items()]+["    continue;","  }","  let value = parts[1];","  match parts[0] {"]
    mapping={"order":order,"states":states,"fields":list(variables),"ports":list(root["inputs"]),"events":{},"paths":g.get("paths",{}),"initial":initial}
    for i,(port,s) in enumerate(root["inputs"].items()):
        qa={f"root.{port}":"value"}; ra=dict(qa); updates={}; rc=[rust_range("value",s,{},"root."+port)]; checks=[]
        q += [f"  action event_{i} = {{",f"    nondet value = {qset(s,{})}.oneOf()"]
        for name in order:
            if port not in origins[name]:continue
            n=nodes[name];d=defs[n["use"]]
            qi=[qa[n["inputs"][k]] for k in d["inputs"]]+[lit(n["params"][k]) for k in d.get("params",{})]+list(states[name].values())
            ri=[ra[n["inputs"][k]] for k in d["inputs"]]+[lit(n["params"][k]) for k in d.get("params",{})]+list(states[name].values())
            label=g.get("paths",{}).get(name,"root/"+name)
            env={k:lit(v) for k,v in n.get("params",{}).items()}
            for (k,spec),expr in zip(inputs(d),ri):
                rc.append(rust_range(expr,spec,env,label+"."+k))
                checks.append(f"{expr}.in({qset(spec,env)})")
            candidate="pick__"+name
            q.append(f"    nondet {candidate} = choices_{n['use']}("+", ".join(qi)+").oneOf()")
            targets=[]
            for j,(k,_) in enumerate(outputs(d)):
                local=f"new__{name}__{k}";targets.append(local)
                q.append(f"    val {local} = {candidate}._{j+1}")
                if k in d["outputs"]:qa[name+"."+k]=local;ra[name+"."+k]=local
                else:updates[states[name][k.removesuffix("_next")]]=local
            rc.append("    let ("+", ".join(targets)+",) = node_"+n["use"]+"::run("+", ".join(ri)+");")
            for (k,spec),expr in zip(outputs(d),targets):
                spec=n.get("output_ranges",{}).get(k,spec)
                rc.append(rust_range(expr,spec,env,label+"."+k))
                checks.append(f"{expr}.in({qset(spec,env)})")
        for k,src in root["outputs"].items():
            if src in qa:updates["root__"+k]=qa[src]
        if g.get("trace"):
            updates.update(last_port=str(i),last_value="value")
            q_updates=dict(updates,range_ok="and { "+", ".join(checks)+" }")
            rust_updates=dict(updates,range_ok="true")
        else:q_updates=rust_updates=updates
        q += ["    all {",",\n".join(f"      {k}' = {q_updates.get(k,k)}" for k in variables),"    }","  }"]
        rust += [f"   {i} => {{"]+rc+[f"    {k} = {v};" for k,v in rust_updates.items()]+["   }"]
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
