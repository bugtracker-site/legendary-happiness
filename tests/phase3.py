import copy,json,subprocess,sys,tempfile,traceback
from pathlib import Path
sys.path.insert(0,str(Path("tools").resolve()))
from generate import generate,instance_specs,flatten,validate,ranges
from check import isolated,ast_policy,Rejected,Blocked
G=json.loads(Path("graph.json").read_text())
S={k:Path("nodes",k+".rs").read_text() for k in G["definitions"]}
results={}; evidence={"correct":{},"demo":{}}
def require(ok,why):
    if not ok:raise AssertionError(why)
def run(*args,**kw):
    print("$",*args,flush=True);return subprocess.run(args,text=True,check=True,**kw)
def case(id,fn):
    try:fn();status="PASA"
    except Blocked:traceback.print_exc();status="BLOQUEADO"
    except Exception:traceback.print_exc();status="FALLA"
    results[id]=status;print("RESULT",id,status,flush=True)
def ast():
    good="fn smaller(n:i64)->i64{n/2} pub fn run(n:i64)->(i64,i64){let b=smaller(n); match n{0=>(0,0),_=>(n-b,b)}}"
    isolated("share",G["definitions"]["share"],good)
    attacks={
        "exact bypass":Path("tests/bypass.rs").read_text(),
        "macro":"pub fn run(n:i64)->(i64,i64){println!(\"x\");(n,0)}",
        "attribute":"#[allow(dead_code)] pub fn run(n:i64)->(i64,i64){(n,0)}",
        "unsafe":"pub fn run(n:i64)->(i64,i64){unsafe{(n,0)}}",
        "extern":"extern crate std; pub fn run(n:i64)->(i64,i64){(n,0)}",
        "use":"use core::cmp; pub fn run(n:i64)->(i64,i64){(n,0)}",
        "const":"const A:i64=0; pub fn run(n:i64)->(i64,i64){(n,A)}",
        "static":"static A:i64=0; pub fn run(n:i64)->(i64,i64){(n,A)}",
        "mod":"mod nested{} pub fn run(n:i64)->(i64,i64){(n,0)}",
        "qualified path":"pub fn run(n:i64)->(i64,i64){(core::cmp::max(n,0),0)}",
        "method call":"pub fn run(n:i64)->(i64,i64){(n.abs(),0)}",
        "closure":"pub fn run(n:i64)->(i64,i64){let f=|x|x; (f(n),0)}",
        "loop":"pub fn run(n:i64)->(i64,i64){loop{break (n,0)}}",
        "include":"pub fn run(n:i64)->(i64,i64){let _=include_str!(\"../graph.json\");(n,0)}",
        "env":"pub fn run(n:i64)->(i64,i64){let _=env!(\"HOME\");(n,0)}",
    }
    for label,src in attacks.items():
        try:ast_policy("share",src)
        except Rejected as e:
            print("AST REJECTED",label,str(e),flush=True);require("AST forbidden syntax" in str(e),"wrong rejection")
        else:raise AssertionError("accepted "+label)
    require(not Path("/tmp/burlada").exists(),"bypass wrote file")
    print("AST REJECTIONS",len(attacks),flush=True)
def range_test():
    g=copy.deepcopy(G);g["nodes"]["s"]["output_ranges"]["a"]["max"]=10
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/"graph.json";p.write_text(json.dumps(g))
        try:generate(p,Path(d)/"generated")
        except ValueError as e:
            print("RANGE REJECTED",e,flush=True);require("s.a" in str(e) and "first" in str(e) and "incompatible range" in str(e),"wrong endpoints")
        else:raise AssertionError("out of range connection accepted")
    m=generate();run("cargo","build","--locked","--quiet")
    p=subprocess.run(["target/debug/puente"],input="0 7\n",text=True,capture_output=True)
    require(p.returncode!=0 and "range violation root.n" in p.stderr,"root runtime range not rejected")
    # Deliberate bad output bypasses the gate ONLY in a temporary compilation test.
    with tempfile.TemporaryDirectory() as td:
        import shutil
        d=Path(td);shutil.copytree("generated",d/"generated");shutil.copytree("nodes",d/"nodes")
        (d/"nodes/share.rs").write_text("pub fn run(n:i64)->(i64,i64){(7,n)}")
        run("rustc","--edition=2021",str(d/"generated/main.rs"),"-o",str(d/"runner"))
        p=subprocess.run([str(d/"runner")],input="0 1\n",text=True,capture_output=True)
        require(p.returncode!=0 and "range violation root/s.a" in p.stderr,"node output runtime range not rejected")
        print("RUNTIME RANGE REJECTED",p.stderr.strip(),flush=True)
    for path,name,spec in instance_specs(G):
        try:
            rows=isolated(name,spec,S[name]);evidence["correct"][path]={"status":"PASA","combinations":len(rows)}
            print("INSTANCE",path,"PASS",len(rows),flush=True)
        except Rejected as e:
            evidence["correct"][path]={"status":"FALLA","detail":str(e)};raise
def hierarchy():
    m=generate()
    leaves=m["paths"];require(any(p.count("/")>=3 for p in leaves.values()),"no two levels")
    require(len([p for p in leaves.values() if p.endswith("/layer/cell")])==2,"compound not reused")
    run("quint","typecheck","generated/bridge.qnt")
    run("quint","verify","--backend","tlc","generated/bridge.qnt","--invariant","inv")
    run("cargo","build","--locked","--quiet")
    seq=json.loads(Path("scenario.json").read_text())
    p=run("target/debug/puente",input="\n".join("0 "+str(x[0]) for x in seq)+"\n",capture_output=True)
    for row,x in zip(p.stdout.splitlines(),seq):
        data=dict(zip(m["fields"],row.split(",")))
        require([data["root__first_accepted"],data["root__first_total"],data["root__second_accepted"],data["root__second_total"]]==[str(v).lower() for v in x[1:]],"hierarchy scenario mismatch")
    require(len(p.stdout.splitlines())==len(seq),"hierarchy row count")
    print("HIERARCHY PATHS",leaves,"INDEPENDENT STATES",m["states"],flush=True)
def itf():
    m=generate();run("cargo","build","--locked","--quiet")
    def val(v):
        if isinstance(v,dict) and "#bigint" in v:return int(v["#bigint"])
        return v
    with tempfile.TemporaryDirectory() as td:
        d=Path(td)
        run("quint","run","generated/bridge.qnt","--backend=typescript","--max-samples","100","--n-traces","100","--max-steps","20","--seed","0x1234","--out-itf",str(d/"trace_{seq}.itf.json"),"--verbosity","1")
        files=sorted(d.glob("*.itf.json"));require(len(files)>=100,"too few ITF traces")
        inp=[];expect=[]
        for p in files:
            trace=json.loads(p.read_text());states=trace["states"]
            require(1<len(states)<=21,"trace length")
            init={k:val(states[0][k]) for k in m["fields"]}
            require(init==m["initial"],"ITF initial state mismatch")
            inp.append("")
            for state in states[1:]:
                row={k:val(state[k]) for k in m["fields"]}
                inp.append(f"{row['last_port']} {row['last_value']}")
                expect.append([str(row[k]).lower() for k in m["fields"]])
        p=run("target/debug/puente",input="\n".join(inp)+"\n",capture_output=True)
        actual=[s.split(",") for s in p.stdout.splitlines()]
        require(actual==expect,"Rust differs directly from Quint ITF")
        print("DIRECT ITF",len(files),"traces",len(expect),"steps",flush=True)
def demo():
    bad="pub fn run(n:i64)->(i64,i64){(n,0)}"
    for path,name,spec in instance_specs(G):
        source=bad if name=="share" else S[name]
        try:
            rows=isolated(name,spec,source);evidence["demo"][path]={"status":"PASA","combinations":len(rows)}
            require(name!="share","demonstration failed to detect defect")
        except Rejected as e:
            require(name=="share" and "Quint contract failure" in str(e),"unexpected demo failure")
            evidence["demo"][path]={"status":"FALLA","detail":str(e).splitlines()[0],"source":bad}
            print("DEMO REJECTED",path,str(e),flush=True)
    require(any(v["status"]=="FALLA" for v in evidence["demo"].values()),"no demo failure")
for id,fn in [("F3-AST",ast),("F3-RANGE",range_test),("F3-HIERARCHY",hierarchy),("F3-ITF",itf),("F3-DEMO",demo)]:case(id,fn)
evidence["tests"]=results
Path("generated").mkdir(exist_ok=True)
Path("generated/evidence.json").write_text(json.dumps(evidence,indent=2)+"\n")
sys.exit(0 if all(x=="PASA" for x in results.values()) else 1)
