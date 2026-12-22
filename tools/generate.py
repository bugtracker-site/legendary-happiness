"""Deterministic compiler for this experiment's acyclic, single-event graph subset."""
import json, re, sys
from pathlib import Path

def literal(v):
    return str(v).lower() if isinstance(v, bool) else str(v)

def generate(graph_path="graph.json", output="generated"):
    g = json.loads(Path(graph_path).read_text())
    defs, aliases = g["definitions"], g["types"]
    nodes, wires, types = {}, {}, {}
    def typ(t):
        return aliases.get(t, t)
    def expand(path, spec, params):
        for port, t in spec["in"].items():
            types[path+"/in/"+port] = typ(t)
        for port, t in spec["out"].items():
            types[path+"/out/"+port] = typ(t)
        if spec.get("kind") == "code":
            nodes[path] = (spec, params)
            return
        for name, ref in spec["nodes"].items():
            d = defs[ref["use"]]
            bindings = {k: params[v[1:]] if isinstance(v,str) and v.startswith("$") else v
                        for k,v in ref.get("params",{}).items()}
            expand(path+"/"+name, d, bindings)
        def endpoint(s, source):
            n,p = s.split(".")
            return path+("/in/" if source else "/out/")+p if n=="self" else path+"/"+n+("/out/" if source else "/in/")+p
        for a,b in spec["edges"]:
            x,y = endpoint(a,True), endpoint(b,False)
            if types[x]!=types[y]:
                raise ValueError(f"incompatible connection {x} ({types[x]}) -> {y} ({types[y]})")
            if y in wires:
                raise ValueError("multiple drivers: "+y)
            wires[y] = x
    expand("root", g["root"], {})
    def source(p):
        seen=set()
        while p in wires:
            if p in seen: raise ValueError("cycle: "+p)
            seen.add(p)
            p=wires[p]
        return p
    names, fields, initial, owner, rulemap, signatures = {}, {}, {}, {}, {}, {}
    def add(path,t,value,who):
        key=path.replace("/","__")
        if key in fields: raise ValueError("identifier collision: "+key)
        names[path]=key
        fields[key]=t
        initial[key]=literal(value)
        owner[key]=who
        return key
    for p,(d,params) in nodes.items():
        definition=next(k for k,v in defs.items() if v is d)
        rulemap[p]={"definition":definition,"rule":d["rule"],"params":params}
        for k,t in d["out"].items():
            add(p+"/out/"+k,typ(t),False if typ(t)=="bool" else 0,p)
        for k,s in d.get("state",{}).items():
            add(p+"/state/"+k,typ(s["type"]),s["init"],p)
        signatures[definition]=[typ(t) for t in d["in"].values()]+[typ(t) for t in d.get("params",{}).values()]+[typ(s["type"]) for s in d.get("state",{}).values()]
    for k,t in g["root"]["out"].items():
        add("root/out/"+k,typ(t),False if typ(t)=="bool" else 0,"NODO DESCONOCIDO")
    fields.update(last_port="int",last_value="int")
    initial.update(last_port="-1",last_value="0")
    owner.update(last_port="NODO DESCONOCIDO",last_value="NODO DESCONOCIDO")
    def substitute(expr,env):
        def sub(m):
            word=m.group()
            if word in ("true","false","and","or","not"): return word
            if word not in env: raise ValueError("unknown rule identifier: "+word)
            return "("+env[word]+")"
        return re.sub(r"[A-Za-z_][A-Za-z_0-9]*",sub,expr)
    def assignments(s,env):
        result={}
        for item in s.split(","):
            item=item.strip()
            if item.endswith(" unchanged"):
                k=item.split()[0]; result[k]=env[k]
            else:
                k,v=map(str.strip,item.split("=",1))
                result[k]=substitute(v,env)
        return result
    def formulas(d,env):
        r=d["rule"]
        if r.startswith("if "):
            m=re.fullmatch(r"if (.+?): (.+?); else (.+)",r)
            if not m: raise ValueError("unsupported conditional")
            cond=substitute(m[1],env)
            a,b=assignments(m[2],env),assignments(m[3],env)
            if a.keys()!=b.keys(): raise ValueError("branch outputs differ")
            return {k:f"if ({cond}) {a[k]} else {b[k]}" for k in a}
        return assignments(r,env)
    rt={"int":"i64","bool":"bool"}
    q=["module Bridge {"]
    q += [f"  var {k}: {t}" for k,t in fields.items()]
    q += ["  action init = all {",",\n".join(f"    {k}' = {v}" for k,v in initial.items()),"  }"]
    inv=[]
    for p,(d,params) in nodes.items():
        if "invariant" in d:
            env={k:literal(v) for k,v in params.items()}
            env.update({k:names[p+"/state/"+k] for k in d.get("state",{})})
            inv.extend(substitute(part,env) for part in d["invariant"].split(" and "))
    q += ["  val inv = and {",",\n".join("    "+i for i in inv) if inv else "    true","  }"]
    rust=["#![allow(non_snake_case)]","use std::io::{self, BufRead};"]
    for definition in signatures:
        rust.append(f'#[path = "../nodes/{definition}.rs"] mod node_{definition};')
    rust += ["#[derive(Clone, Debug)]","pub struct Machine {"]+[f"    pub {k}: {rt[t]}," for k,t in fields.items()]+["}","impl Default for Machine {"," fn default() -> Self { Self {"]
    rust += [f"    {k}: {v}," for k,v in initial.items()]+[" } }","}","impl Machine {"," pub fn step(&mut self, port: i64, value: i64) {","  assert!((1..=3).contains(&value));","  match port {"]
    ports=list(g["root"]["in"])
    for idx,port in enumerate(ports):
        available={f"root/in/{port}":("value","value")}
        pending=list(nodes)
        qvals=[]; updates={}; code=[]
        while pending:
            progress=False
            for p in pending[:]:
                d,params=nodes[p]
                ins=[source(p+"/in/"+k) for k in d["in"]]
                if not all(s in available for s in ins): continue
                progress=True; pending.remove(p)
                qe={k:available[s][0] for k,s in zip(d["in"],ins)}
                re_={k:available[s][1] for k,s in zip(d["in"],ins)}
                qe.update({k:literal(v) for k,v in params.items()}); re_.update({k:literal(v) for k,v in params.items()})
                for k in d.get("state",{}):
                    field=names[p+"/state/"+k]
                    qe[k]=field; re_[k]="self."+field
                exprs=formulas(d,qe)
                args=[re_[k] for k in d["in"]]+[re_[k] for k in d.get("params",{})]+[re_[k] for k in d.get("state",{})]
                targets=[]
                for kind,keys in [("out",d["out"]),("state",d.get("state",{}))]:
                    for k in keys:
                        field=names[p+"/"+kind+"/"+k]
                        local="new__"+field
                        qvals.append(f"    val {local} = {exprs[k]}")
                        updates[field]=local
                        targets.append(local)
                        if kind=="out": available[p+"/out/"+k]=(local,local)
                definition=rulemap[p]["definition"]
                code.append("    let ("+", ".join(targets)+",) = node_"+definition+"::run("+", ".join(args)+");")
                for local in targets:
                    code.append("    self."+local.removeprefix("new__")+" = "+local+";")
            if not progress: break
        for k in g["root"]["out"]:
            s=source("root/out/"+k)
            if s in available:
                field=names["root/out/"+k]
                updates[field]=available[s][0]
                code.append(f"    self.{field} = {available[s][1]};")
        updates.update(last_port=str(idx),last_value="value")
        q += [f"  action event_{idx} = {{","    nondet value = Set(1, 2, 3).oneOf()"]+qvals+["    all {",",\n".join(f"      {k}' = {updates.get(k,k)}" for k in fields),"    }","  }"]
        rust += [f"   {idx} => {{"]+code+[f"    self.last_port = {idx};","    self.last_value = value;","   }"]
    q += ["  action step = any {",",\n".join(f"    event_{i}" for i in range(len(ports))),"  }","}"]
    rust += ['   _ => panic!("unknown port"),',"  }"," }"," pub fn snapshot(&self) -> String {",'  format!("'+",".join("{}" for _ in fields)+'", '+", ".join("self."+k for k in fields)+")"," }","}","fn main() {"," let mut m = Machine::default();"," for line in io::stdin().lock().lines() {","  let line = line.unwrap();","  let p: Vec<i64> = line.split_whitespace().map(|s|s.parse().unwrap()).collect();","  if p.is_empty() { m = Machine::default(); continue; }","  m.step(p[0],p[1]);","  println!(\"{}\",m.snapshot());"," }","}"]
    out=Path(output); out.mkdir(parents=True,exist_ok=True)
    (out/"bridge.qnt").write_text("\n".join(q)+"\n")
    (out/"main.rs").write_text("\n".join(rust)+"\n")
    mapping={"fields":list(fields),"types":fields,"owners":owner,"nodes":rulemap,"ports":ports,"names":names,"initial":initial,"signatures":signatures}
    (out/"map.json").write_text(json.dumps(mapping,indent=2)+"\n")
    # Test-only adapter for Quint Connect, with dependencies isolated in a temporary crate.
    c=["use quint_connect::*;","use serde::Deserialize;","#[path = \"main.rs\"] mod implementation;","#[derive(Debug, PartialEq, Deserialize)]","struct Model {"]
    c += [f" {k}: {rt[t]}," for k,t in fields.items()]+["}","#[derive(Default)] struct BridgeDriver { m: implementation::Machine }","impl State<BridgeDriver> for Model {"," fn from_driver(d: &BridgeDriver) -> Result<Self> { Ok(Self {"]
    c += [f" {k}: d.m.{k}," for k in fields]+[" }) }","}","impl Driver for BridgeDriver {"," type State = Model;"," fn step(&mut self, step: &Step) -> Result {","  switch!(step {","   init => { self.m = implementation::Machine::default(); },"]
    c += [f"   event_{i}(value) => {{ self.m.step({i}, value); }}," for i in range(len(ports))]
    c += ["  })"," }","}","#[quint_run(spec = \"generated/bridge.qnt\", max_samples = 100, max_steps = 20)]","fn replay() -> impl Driver { BridgeDriver::default() }"]
    (out/"connect.rs").write_text("\n".join(c)+"\n")
    return mapping

if __name__=="__main__":
    try: generate(*sys.argv[1:])
    except (ValueError,KeyError) as e:
        print(e,file=sys.stderr); sys.exit(1)
