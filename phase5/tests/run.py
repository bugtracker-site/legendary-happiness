import json,os,random,shutil,subprocess,sys,tempfile,traceback
from pathlib import Path
G=json.loads(Path("graph.json").read_text())
names=["link","ingress","settle","retry"]
fields=list(G["types"]["State"]["struct"])
enum={k:{v:i for i,v in enumerate(d["enum"])} for k,d in G["types"].items() if "enum" in d}
result={}
def run(args,**kw):
    print("$",*map(str,args),flush=True);return subprocess.run(args,text=True,check=True,**kw)
def case(id,fn):
    try:fn();s="PASA"
    except Exception:traceback.print_exc();s="FALLA"
    result[id]=s;print("RESULT",id,s,flush=True)
def policy():
    binary="../tools/ast/target/debug/node-policy"
    for n in names:run([binary,"--world"],input=Path("nodes",n+".rs").read_text())
    attempts=[Path("../tests/bypass.rs").read_text(),
       "pub fn run(s:State,e:Event)->(State,Order){let x=std::fs::read(\"x\");(s,Order{kind:Op::None,id:0,value:0})}",
       "pub fn run(s:State,e:Event)->(State,Order){let x=std::env::var(\"HOME\");(s,Order{kind:Op::None,id:0,value:0})}",
       "pub fn run(s:State,e:Event)->(State,Order){let x=State::decode(&[]);(s,Order{kind:Op::None,id:0,value:0})}",
       "struct State {a:i64} pub fn run(s:State,e:Event)->(State,Order){(s,Order{kind:Op::None,id:0,value:0})}",
       "pub fn run(s:State,e:Event)->(State,Order){let x=s.encode();(s,Order{kind:Op::None,id:0,value:0})}",
       "pub fn run(s:State,e:Event)->(State,Order){let x=std::path::Path{a:0};(s,Order{kind:Op::None,id:0,value:0})}",
       "pub fn run(s:State,e:Event)->(State,Order){let x=Order{kind:Op::None,id:include!(\"x\"),value:0};(s,x)}"]
    for i,a in enumerate(attempts):
        p=subprocess.run([binary,"--world"],input=a,text=True,capture_output=True)
        assert p.returncode==1,(i,p.stderr)
        print("WORLD AST REJECTED",i,p.stderr.strip())
def d1():
    run(["quint","typecheck","model.qnt"])
    run(["quint","verify","--backend","tlc","model.qnt","--invariant","inv"],timeout=240)
def val(x):
    if isinstance(x,dict) and "#bigint" in x:return int(x["#bigint"])
    if isinstance(x,dict):return {k:val(v) for k,v in x.items()}
    if isinstance(x,list):return [val(v) for v in x]
    return x
def state(s):return [int(s[k]) for k in fields]
def event(e):return [e[k] for k in ("kind","id","value")]
def order(o):return [o[k] for k in ("kind","id","value")]
def replay(binary,rows):
    p=run([str(binary)],input="\n".join(" ".join(map(str,row)) for row in rows)+"\n",capture_output=True,timeout=60)
    return [list(map(int,x.split())) for x in p.stdout.splitlines()]
def trace():
    d=Path("evidence/traces");d.mkdir(parents=True,exist_ok=True)
    run(["quint","run","model.qnt","--backend=typescript","--max-samples","500","--n-traces","500","--max-steps","16","--seed","0x505","--out-itf",str(d/"trace_{seq}.itf.json"),"--verbosity","1"],timeout=180)
    files=sorted(d.glob("*.itf.json"));assert len(files)==500
    rows=[];expected=[];contexts=[]
    for p in files:
        states=val(json.loads(p.read_text())["states"])
        for i,x in enumerate(states[1:],1):
            old=states[i-1]["app"];assert old==x["previous"]
            rows.append([-1]+state(old)+event(x["last"]))
            # ITF contains both candidate transition and committed checkpoint.
            expected.append((x["crash"],state(x["app"]),state(x["candidate"]),sum(map(order,x["orders"]),[])))
            contexts.append((p.name,i))
    return rows,expected,contexts
ROWS=[];EXPECTED=[];CONTEXTS=[]
def d3():
    global ROWS,EXPECTED,CONTEXTS
    ROWS,EXPECTED,CONTEXTS=trace()
    got=replay(Path("target/debug/world-bridge").resolve(),ROWS)
    assert len(got)==len(EXPECTED)
    for i,(x,(crash,s,candidate,o)) in enumerate(zip(got,EXPECTED)):
        assert x[9:]==o and x[:9]==candidate and (ROWS[i][1:10] if crash==1 else x[:9])==s,(CONTEXTS[i],x,s,candidate,o)
    print("D3 DIRECT ITF 500 traces",len(got),"steps; all candidate states, committed states and orders compared")
def quint_literal(s,e):
    vals=[]
    for k,v in zip(fields,s):vals.append(k+": "+(str(bool(v)).lower() if G["types"]["State"]["struct"][k]=="bool" else str(v)))
    return "{"+",".join(vals)+"}"+",{kind:"+str(e[0])+",id:"+str(e[1])+",value:"+str(e[2])+"}"
def d2():
    # Independently feed each node 5000 reachable samples and assert its exact
    # postcondition in Quint; split into chunks to bound parser resource use.
    if len(ROWS)<5000:raise RuntimeError("D2 blocked: no sufficient traces")
    samples=random.Random(505).sample(range(len(ROWS)),5000)
    current=[ROWS[i][1:10] for i in samples];events=[ROWS[i][10:] for i in samples]
    for j,n in enumerate(names):
        rows=[[j]+s+e for s,e in zip(current,events)]
        got=replay(Path("target/debug/world-bridge").resolve(),rows)
        assert len(got)==5000
        # Assert conjunctions in Quint, including all state fields and order.
        # Reuse model definitions by importing World from a generated sibling module.
        p=Path("sample_checks.qnt")
        base=Path("model.qnt").read_text().rsplit("}",1)[0]
        for start in range(0,5000,500):
            tests=[]
            for i in range(start,start+500):
                s,e=current[i],events[i];r=got[i]
                s_lit=quint_literal(r[:9],[0,0,0]).split(",{kind:")[0]
                o="{kind:"+str(r[9])+",id:"+str(r[10])+",value:"+str(r[11])+"}"
                tests.append(f"{n}({quint_literal(s,e)}) == ({s_lit},{o})")
            p.write_text(base+"\n  run sampleTest = assert(and {\n"+",\n".join(tests)+"\n  })\n}\n")
            run(["quint","test",str(p),"--backend=typescript","--verbosity","1"],timeout=60)
        p.unlink()
        current=[r[:9] for r in got]
        print("D2",n,5000,"cases PASS")
def d4():
    run(["cargo","test","--test","sim","thousand","--","--nocapture"],timeout=240)
def d6():
    cmd=["cargo","test","--test","sim","adapter_checks","--","--nocapture"]
    run(cmd)
    p=Path("src/adapter.rs");src=p.read_text()
    mutations=[("checkpoint","{save(path,s)}","{let _=(path,s);Ok(())}","adapter lost checkpoint"),
        ("id","Operation::Send{id:o.id,value:o.value}","Operation::Send{id:3-o.id,value:o.value}","adapter corrupted id")]
    for name,a,b,reason in mutations:
        assert a in src
        try:
            p.write_text(src.replace(a,b,1))
            r=subprocess.run(cmd,text=True,capture_output=True,timeout=60)
            print(r.stdout+r.stderr)
            assert r.returncode!=0 and reason in r.stdout+r.stderr,(name,"mutation not detected for expected reason")
            print("D6 DETECTED",name,reason,flush=True)
        finally:p.write_text(src)
    run(cmd)
def d5():
    if not ROWS:raise RuntimeError("D5 blocked: no traces")
    binary=Path("target/debug/world-bridge").resolve()
    mutants=[("link","online: false","online: true"),("link","Op::Reconnect","Op::None"),
      ("ingress","e.id != s.next","false"),("ingress","active: e.id","active: 1"),
      ("settle","e.id == s.active","true"),("settle","Status::Confirmed","Status::Rejected"),
      ("retry","s.tries >= 4","s.tries >= 3"),("retry","id: s.active","id: 1")]
    # Isolate each stage using the known-good intermediate states of earlier nodes.
    base=[r[1:10] for r in ROWS];events=[r[10:] for r in ROWS]
    stage={}
    for j,n in enumerate(names):
        rows=[[j]+s+e for s,e in zip(base,events)]
        outputs=replay(binary,rows);stage[n]=(rows,outputs)
        base=[r[:9] for r in outputs]
    detected=0
    for n,a,b in mutants:
        p=Path("nodes",n+".rs");src=p.read_text()
        assert a in src
        try:
            p.write_text(src.replace(a,b,1));run(["../tools/ast/target/debug/node-policy","--world"],input=p.read_text());run(["cargo","build","--quiet"])
            rows,expect=stage[n];got=replay(binary,rows)
            match=next((i for i,(x,y) in enumerate(zip(got,expect)) if x!=y),None)
            if match is not None:
                detected+=1;print("D5 DETECTED",n,a,"=>",b,"trace",CONTEXTS[match],"input",rows[match],"expected",expect[match],"got",got[match],flush=True)
            else:print("D5 MISSED",n,a,b)
        finally:p.write_text(src)
    run(["cargo","build","--quiet"])
    print("D5 DETECTED COUNT",detected,"/8");assert detected==8
def d7():
    # Exercise the requested change in a temporary copy, without changing baseline.
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)/"phase5";shutil.copytree(".",p,ignore=shutil.ignore_patterns("target","evidence","generated"))
        g=json.loads((p/"graph.json").read_text());g["bounds"]["retries"]=5;g["bounds"]["delay"]="increasing";(p/"graph.json").write_text(json.dumps(g,indent=2))
        n=p/"nodes/retry.rs";n.write_text(n.read_text().replace("s.tries >= 4","s.tries >= 6").replace("wait: 1","wait: s.tries + 1"))
        q=p/"model.qnt";q.write_text(q.read_text().replace("s.tries >= 4","s.tries >= 6").replace('.with("wait",1)', '.with("wait",s.tries+1)').replace("s.tries>4","s.tries>6").replace("app.tries<=4","app.tries<=6").replace("app.wait<=1","app.wait<=6"))
        run([sys.executable,"generate.py"],cwd=p);run(["cargo","build","--quiet"],cwd=p)
        run(["quint","typecheck","model.qnt"],cwd=p)
        formal=subprocess.run(["quint","verify","--backend","tlc","model.qnt","--invariant","inv"],cwd=p,text=True,capture_output=True,timeout=240)
        print(formal.stdout+formal.stderr,flush=True)
        print("D7 changed graph.json nodes/retry.rs model.qnt; retry/timeout bounds in sim.rs would need adjustment; D2-D6 not rerun in variant")
        # Direct check of increasing waits and six sends in the variant.
        s=[1,0,0,0,0,1,0,0,0];seq=[[0,1,1]]+[[5,0,0]]*24
        sends=[];waits=[]
        for i,e in enumerate(seq):
            r=replay((p/"target/debug/world-bridge").resolve(),[[-1]+s+e])[0];s=r[:9]
            if r[-3]==1:sends.append(i);waits.append(s[4])
        assert len(sends)==6 and waits==[1,2,3,4,5,6] and s[6]==4,(sends,waits,s)
        print("D7 increasing delay",waits,"unknown visible",flush=True)
        assert formal.returncode==0,"D7 variant retains a formal counterexample"
Path("evidence").mkdir(exist_ok=True)
run([sys.executable,"generate.py"]);run(["cargo","build","--quiet"])
for id,fn in [("GATE",policy),("D1",d1),("D3",d3),("D2",d2),("D4",d4),("D5",d5),("D6",d6),("D7",d7)]:case(id,fn)
Path("evidence/results.json").write_text(json.dumps(result,indent=2))
sys.exit(0 if all(v=="PASA" for v in result.values()) else 1)
