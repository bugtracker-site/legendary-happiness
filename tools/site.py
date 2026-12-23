"""Generate self-contained graph views from graph.json and measured evidence."""
import ast, copy, json, os, re, subprocess, sys, tempfile
from pathlib import Path
from generate import contract, inputs, outputs, lit
from check import isolated, Rejected

def read(path):return json.loads(Path(path).read_text())

def annotate(g,evidence):
    """Recover a structured counterexample and check each condition in Quint."""
    def walk(nodes,prefix):
        for name,n in nodes.items():
            path=prefix+"/"+name
            if n["use"] in g.get("composites",{}):
                walk(g["composites"][n["use"]]["nodes"],path)
                continue
            d=g["definitions"][n["use"]]
            status=evidence.get(path,{})
            if status.get("status")!="FALLA":continue
            m=re.search(r"input=(\{.*?\}) params=(\{.*?\}) state=(\{.*?\}) result=(\{.*?\})",status.get("detail",""))
            if not m:continue
            inp,params,state,result=map(ast.literal_eval,m.groups())
            vals={**inp,**params,**state,**result}
            fields=inputs(d)+outputs(d)
            signature=", ".join(f"{k}: {s['type']}" for k,s in fields)
            args=", ".join(lit(vals[k]) for k,_ in fields)
            violated=[]
            with tempfile.TemporaryDirectory() as tmp:
                p=Path(tmp)/"condition.qnt"
                for condition in d["conditions"]:
                    p.write_text("module Condition {\n  pure def holds("+signature+"): bool = "+condition+"\n  run conditionTest = assert(holds("+args+"))\n}\n")
                    r=subprocess.run(["quint","test",str(p),"--backend=typescript","--verbosity","2"],text=True,capture_output=True)
                    if r.returncode:
                        if "QNT508" not in r.stdout+r.stderr:raise RuntimeError("Condition evaluation blocked: "+r.stdout+r.stderr)
                        violated.append(condition)
            if not violated:raise RuntimeError("No violated contract condition located for "+path)
            status["counterexample"]={"input":inp,"params":params,"state":state,"result":result,"violated":violated}
            print("CONDITION WITNESS",path,json.dumps(status["counterexample"],ensure_ascii=False),flush=True)
    walk(g["nodes"],"root")

def fixture_evidence(g):
    # Run a real negative test in a deeply nested leaf, not invented UI data.
    path="root/west/middle/deep/leaf_01"
    d=g["definitions"]["share"]
    source="pub fn run(n:i64)->(i64,i64){(n,0)}"
    try:isolated("share",d,source)
    except Rejected as e:
        if "Quint contract failure" not in str(e):raise
        print("FIXTURE REAL FAILURE",path,str(e).splitlines()[0],flush=True)
        return {path:{"status":"FALLA","detail":str(e).splitlines()[0],"source":source}}
    raise AssertionError("fixture negative test unexpectedly passed")

def emit(g,evidence,mode,title,dest):
    annotate(g,evidence)
    sources={name:Path("nodes",name+".rs").read_text() for name in g["definitions"]}
    contracts={name:contract(name,d) for name,d in g["definitions"].items()}
    repo=os.environ.get("GITHUB_REPOSITORY","")
    run=os.environ.get("GITHUB_RUN_ID","")
    data={"graph":g,"evidence":evidence,"sources":sources,"contracts":contracts,"mode":mode,"title":title,
          "run":f"https://github.com/{repo}/actions/runs/{run}" if repo and run else ""}
    payload=json.dumps(data,ensure_ascii=False).replace("<",r"\u003c")
    template=Path("tools/graph_view.html").read_text()
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(template.replace("__GRAPH_DATA__",payload))
    print("PAGE GENERATED",dest.name,dest.stat().st_size,flush=True)

if __name__=="__main__":
    g=read("graph.json"); e=read("generated/evidence.json")
    dest=Path(sys.argv[1] if len(sys.argv)>1 else "site")
    emit(g,copy.deepcopy(e["correct"]),"correct","Versión correcta",dest/"index.html")
    emit(g,copy.deepcopy(e["demo"]),"demo","Demostración · error deliberado",dest/"demo.html")
    fixture=read("tests/layout_graph.json")
    emit(fixture,fixture_evidence(fixture),"fixture","Grafo de prueba · fallo deliberado",Path("layout-test/fixture.html"))
