"""Generate data types, protocol, bounded order list and acyclic wiring from graph."""
import json
from pathlib import Path
G=json.loads(Path("graph.json").read_text())
D=Path("generated");D.mkdir(exist_ok=True)
def traversal(c):
    names=list(c["nodes"])
    for a,b in c["edges"]:
        if a in names and names.index(a)>=names.index(b):raise ValueError("not topologically ordered")
    for n in names:
        use=c["nodes"][n]["use"]
        if use in G["composites"]:yield from traversal(G["composites"][use])
        else:yield use
order=list(traversal(G["root"]))
assert len(order)==G["order_capacity"] and set(order)==set(G["definitions"])
types=[]
for name,d in G["types"].items():
    types.append("#[derive(Clone,Copy,Debug,PartialEq,Eq)]")
    if "enum" in d:
        types.append("#[repr(i64)]")
        types.append("pub enum "+name+" {"+",".join(d["enum"])+"}")
        types.append("impl "+name+" {pub fn decode(v:i64)->Self {match v {"+",".join(str(i)+"=>Self::"+v for i,v in enumerate(d["enum"]))+",_=>panic!(\"invalid enum\")}}}")
    else:
        types.append("pub struct "+name+" {"+",".join("pub "+k+":"+v for k,v in d["struct"].items())+"}")
fields=G["types"]["State"]["struct"]
def rust(k,v):
    t=fields[k]
    return str(v).lower() if t in ["bool","i64"] else t+"::"+v
types.append("pub fn initial()->State {State{"+",".join(k+":"+rust(k,v) for k,v in G["initial"].items())+"}}")
for name in ["State","Event","Order"]:
    fs=G["types"][name]["struct"]
    types.append("impl "+name+" {")
    types.append("pub fn encode(self)->Vec<i64>{vec!["+",".join("self."+k+" as i64" for k in fs)+"]}")
    types.append("pub fn decode(v:&[i64])->Self {assert_eq!(v.len(),"+str(len(fs))+");Self{"+",".join(k+":"+("v["+str(i)+"]" if t=="i64" else "v["+str(i)+"]!=0" if t=="bool" else t+"::decode(v["+str(i)+"])") for i,(k,t) in enumerate(fs.items()))+"}}}")
types.append("pub type Orders=[Order;"+str(G["order_capacity"])+"];")
(D/"types.rs").write_text("\n".join(types)+"\n")
w=[]
for name in order:w.append('#[path="../nodes/'+name+'.rs"] mod '+name+' { }' if False else 'mod '+name+' {use super::types::*;include!("../nodes/'+name+'.rs");}')
w.append("pub fn step(s:State,e:Event)->(State,Orders){")
for i,n in enumerate(order):w.append("let (s,o"+str(i)+")="+n+"::run(s,e);")
w.append("(s,["+",".join("o"+str(i) for i in range(len(order)))+"]) }")
w.append("pub fn isolated(n:i64,s:State,e:Event)->(State,Order){match n {"+",".join(str(i)+"=>"+n+"::run(s,e)" for i,n in enumerate(order))+",_=>panic!(\"invalid node\")}}")
(D/"wire.rs").write_text("\n".join(w)+"\n")
print("GENERATED",order,flush=True)
