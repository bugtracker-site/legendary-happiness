import copy,itertools,json,random,subprocess,sys,tempfile,time,traceback
from pathlib import Path
sys.path.insert(0,str(Path("tools").resolve()))
from generate import generate,validate,inputs,outputs
from check import isolated,Rejected,Blocked

G=json.loads(Path("graph.json").read_text())
S={n:Path("nodes",n+".rs").read_text() for n in G["definitions"]}
RESULT={}
def run(*args,**kwargs):
    print("$",*args,flush=True)
    return subprocess.run(args,check=True,text=True,**kwargs)
def require(ok,why):
    if not ok:raise AssertionError(why)
def case(id,fn):
    start=time.monotonic()
    try:fn();status="PASA"
    except Blocked as e:print(e);status="BLOQUEADO"
    except Exception:traceback.print_exc();status="FALLA"
    RESULT[id]=status;print("RESULT",id,status,f"{time.monotonic()-start:.2f}s",flush=True)
def r1():
    global TABLE
    m=generate()
    run("quint","typecheck","generated/bridge.qnt")
    run("quint","verify","--backend","tlc","generated/bridge.qnt","--invariant","inv")
    TABLE={n:isolated(n,d,S[n]) for n,d in G["definitions"].items()}
    run("cargo","build","--locked","--quiet")
    rows=json.loads(Path("scenario.json").read_text())
    def replay(seq):
        r=run("target/debug/puente",input="\n".join(f"0 {x}" for x in seq)+"\n",capture_output=True)
        data=[line.split(",") for line in r.stdout.splitlines()]
        require(len(data)==len(seq),"missing rows")
        return [dict(zip(m["fields"],[True if x=="true" else False if x=="false" else int(x) for x in row])) for row in data]
    def expected(seq):
        state={name:{k:s["init"] for k,s in G["definitions"][n["use"]].get("state",{}).items()} for name,n in G["nodes"].items()}
        results=[]
        for x in seq:
            wire={"root.n":x}; row={}
            for name in m["order"]:
                n=G["nodes"][name];d=G["definitions"][n["use"]]
                key=tuple([wire[n["inputs"][k]] for k in d["inputs"]]+[n["params"][k] for k in d.get("params",{})]+[state[name][k] for k in d.get("state",{})])
                out=dict(zip((k for k,_ in outputs(d)),TABLE[n["use"]][key]))
                for k in d["outputs"]:wire[name+"."+k]=out[k]
                for k in state[name]:state[name][k]=out[k+"_next"];row[name+"__"+k]=state[name][k]
            for k,src in G["root"]["outputs"].items():row["root__"+k]=wire[src]
            require(state["first"]["total"]>=state["second"]["total"],"system invariant")
            results.append(row)
        return results
    seq=[r[0] for r in rows]; actual=replay(seq)
    for x,row in zip(rows,actual):
        require([row["root__first_accepted"],row["root__first_total"],row["root__second_accepted"],row["root__second_total"]]==x[1:],"fixed scenario mismatch")
        print("SCENARIO",x,flush=True)
    require(actual==expected(seq),"wiring mismatch")
    rng=random.Random(2026)
    for _ in range(100):
        seq=[rng.randrange(7) for _ in range(20)]
        require(replay(seq)==expected(seq),"random wiring mismatch")
    print("RUST REPLAY 100 executions 2000 steps PASS",flush=True)

def r2():
    mutants=[("share","reverse", "pub fn run(n:i64)->(i64,i64){let a=n/2;(a,n-a)}"),
             ("share","unbalanced","pub fn run(n:i64)->(i64,i64){(n,0)}"),
             ("accum","strict",S["accum"].replace("<= limit","< limit"))]
    count=0
    for name,label,source in mutants:
        for order in itertools.permutations(G["nodes"]):
            g=copy.deepcopy(G);g["nodes"]={n:g["nodes"][n] for n in order}
            with tempfile.TemporaryDirectory() as td:
                p=Path(td)/"graph.json";p.write_text(json.dumps(g));generate(p,Path(td)/"generated")
            blamed=[]
            for definition,d in g["definitions"].items():
                try:isolated(definition,d,source if definition==name else S[definition])
                except Rejected as e:
                    message=str(e);print("MUTANT",label,order,message,flush=True)
                    require(message.startswith(definition+": Quint contract failure") and "input=" in message and "state=" in message,"wrong cause")
                    blamed.append(definition)
            require(blamed==[name],f"wrong blame {blamed}");count+=1
    print("BLAME",count,"/18",flush=True)

def r3():
    tests=[]
    g=copy.deepcopy(G);del g["nodes"]["first"]["inputs"]["v"];tests.append((g,"first","unconnected input"))
    g=copy.deepcopy(G);g["root"]["inputs"]["other"]={"type":"int","min":0,"max":6};g["definitions"]["accum"]["inputs"]["w"]={"type":"int","min":0,"max":6};g["nodes"]["first"]["inputs"]["w"]="root.other";g["nodes"]["second"]["inputs"]["w"]="s.b";tests.append((g,"first","different root ports"))
    g=copy.deepcopy(G);g["nodes"]["s"]["inputs"]["n"]="first.out";tests.append((g,None,"cycle"))
    for g,name,cause in tests:
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"g.json";p.write_text(json.dumps(g))
            try:generate(p,Path(td)/"out")
            except ValueError as e:
                msg=str(e);print("GRAPH REJECTED",msg,flush=True)
                require(cause in msg and (name is None or msg.startswith(name+":")),"wrong graph rejection")
            else:raise AssertionError("invalid graph accepted")

def r4():
    name="share";d=G["definitions"][name]
    valid="fn small(n:i64)->i64{n/2}\npub fn run(n:i64)->(i64,i64){let b=small(n);match n {0=>(0,0),_=>(n-b,b)}}"
    isolated(name,d,valid)
    attempts=[("file",'pub fn run(n:i64)->(i64,i64){let _=std::fs::read("graph.json");(n,0)}',"compilation rejected"),
        ("include",'pub fn run(n:i64)->(i64,i64){let _=include_str!("../graph.json");(n,0)}',"forbidden syntax"),
        ("unsafe",'pub fn run(n:i64)->(i64,i64){unsafe {(n,0)}}',"compilation rejected"),
        ("extern",'extern crate std; pub fn run(n:i64)->(i64,i64){(n,0)}',"forbidden syntax"),
        ("env",'pub fn run(n:i64)->(i64,i64){let _=env!("HOME");(n,0)}',"forbidden syntax")]
    for label,src,cause in attempts:
        try:isolated(name,d,src)
        except Rejected as e:
            print("PURITY REJECTED",label,str(e),flush=True);require(cause in str(e),"wrong purity cause")
        else:raise AssertionError("impure node accepted")

def r6():
    generate();a={p.name:p.read_bytes() for p in Path("generated").iterdir()}
    generate();b={p.name:p.read_bytes() for p in Path("generated").iterdir()}
    require(a==b,"non-deterministic output")
    print("BYTE IDENTICAL",sorted(a),flush=True)

def r7():
    d=copy.deepcopy(G["definitions"]["share"]);d["conditions"].remove("a - b <= 1")
    isolated("share",d,"pub fn run(n:i64)->(i64,i64){(n,0)}")
    print("WEAK CONDITIONS ACCEPT UNBALANCED OUTPUT",flush=True)

TABLE={}
for id,fn in [("R1",r1),("R2",r2),("R3",r3),("R4",r4),("R6",r6),("R7",r7)]:case(id,fn)
sys.exit(0 if all(s=="PASA" for s in RESULT.values()) else 1)
