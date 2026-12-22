import copy, json, os, pathlib, shutil, subprocess, sys, tempfile, time, traceback
from pathlib import Path
sys.path.insert(0,str(Path("tools").resolve()))
from generate import generate
from check import check, gate, compare, Rejected, value

ROOT=Path.cwd()
CASES=json.loads(Path("tests/cases/cases.json").read_text())
GRAPH=json.loads(Path("graph.json").read_text())
RESULTS={}
DETAIL={}
def run(*args,**kw):
    print("$"," ".join(map(str,args)),flush=True)
    return subprocess.run(args,check=True,text=True,**kw)
def case(id,fn):
    start=time.monotonic()
    try:
        fn(); status="PASA"
    except Exception as e:
        status="FALLA"; print(type(e).__name__,str(e),flush=True); traceback.print_exc()
    elapsed=time.monotonic()-start
    RESULTS[id]=status; DETAIL[id]=f"{status} ({elapsed:.2f}s)"
    print(f"RESULT {id} {status} {elapsed:.2f}s",flush=True)
def require(ok,msg):
    if not ok: raise AssertionError(msg)
def traces(folder, count, step="step"):
    folder.mkdir(parents=True,exist_ok=True)
    run("quint","run","generated/bridge.qnt","--backend=typescript","--step",step,"--max-samples",str(count),"--n-traces",str(count),"--max-steps","20","--seed","0x1234","--out-itf",str(folder/"trace_{seq}.itf.json"),"--verbosity","1")
    paths=sorted(folder.glob("*.itf.json"))
    require(len(paths)>=count,f"wanted {count} traces, got {len(paths)}")
    t=[json.loads(p.read_text()) for p in paths]
    require(all(1<len(x["states"])<=21 for x in t),"trace length")
    return t
def build():
    run("cargo","build","--locked","--quiet")
def scenario():
    m=json.loads(Path("generated/map.json").read_text())
    s=json.loads(Path("scenario.json").read_text())
    p=run("target/debug/puente",input="\n".join(f"{m['ports'].index(a)} {b}" for a,b,*_ in s)+"\n",capture_output=True)
    rows=p.stdout.splitlines(); require(len(rows)==len(s),"scenario rows")
    for row,(port,x,accepted,l,r) in zip(rows,s):
        actual=dict(zip(m["fields"],row.split(",")))
        require(actual["root__out__"+port+"_accepted"]==str(accepted).lower() and actual["root__out__left_total"]==str(l) and actual["root__out__right_total"]==str(r),f"scenario mismatch {port} {x}: {actual}")
        print("SCENARIO",port,x,accepted,l,r)
def connect_attempt():
    # Separate temporary crate: production nodes and Cargo.lock remain dependency-free.
    with tempfile.TemporaryDirectory() as d:
        p=Path(d); shutil.copytree("generated",p/"generated"); shutil.copytree("nodes",p/"nodes")
        (p/"Cargo.toml").write_text('[package]\nname="connect-attempt"\nversion="0.1.0"\nedition="2021"\n[dev-dependencies]\nquint-connect="=0.1.2"\nserde={version="1",features=["derive"]}\n[[test]]\nname="replay"\npath="generated/connect.rs"\n')
        try:
            run("cargo","test","--manifest-path",str(p/"Cargo.toml"),"--test","replay","--","--nocapture",cwd=p,timeout=180)
            print("QUINT_CONNECT PASA")
        except (subprocess.CalledProcessError,subprocess.TimeoutExpired) as e:
            print("QUINT_CONNECT FALLA; fallback ITF reader:",e,flush=True)
def p1():
    global BASE
    generate()
    run("quint","typecheck","generated/bridge.qnt")
    run("quint","verify","--backend","tlc","generated/bridge.qnt","--invariant","inv")
    build(); scenario()
    connect_attempt()
    BASE=traces(TMP/"base",100)
    print("ITF VARS",BASE[0]["vars"])
    print("TRACE COMPARISON",len(BASE),"traces",compare(BASE),"steps")
def p2():
    generate()
    a={p.name:p.read_bytes() for p in Path("generated").iterdir()}
    generate()
    b={p.name:p.read_bytes() for p in Path("generated").iterdir()}
    require(a==b,"generation differs")
    print("byte-identical:",sorted(a))
def negative_mutation(id):
    c=CASES[id]; node=c["node"]; p=Path("nodes")/(node+".rs"); original=p.read_text()
    try:
        if "replace" in c:
            a,b=c["replace"]; require(a in original,"mutation target missing"); p.write_text(original.replace(a,b))
        else: p.write_text(c["body"])
        try:
            check(node,[str(p)],BASE)
        except Rejected as e:
            print("REJECTED",e)
            if id=="P5b": require("purity" in str(e) and node in str(e),"wrong rejection")
            else: require("root/" in str(e) and f"({node})" in str(e) and "rule:" in str(e) and "input:" in str(e),"wrong rejection")
        else: raise AssertionError("mutation accepted")
    finally:
        p.write_text(original); build()
def p5a():
    c=CASES["P5a"]
    try: gate(c["node"],c["changed"])
    except Rejected as e:
        print("REJECTED",e); require("scope" in str(e) and "graph.json" in str(e),"wrong rejection")
    else: raise AssertionError("scope accepted")
def p6():
    c=CASES["P6"]; p=Path("nodes")/(c["node"]+".rs"); original=p.read_text()
    try:
        p.write_text(c["comment"]+original); generate()
        require(p.read_text()==c["comment"]+original,"manual edit lost")
        check(c["node"],[str(p)],BASE); scenario()
    finally: p.write_text(original); build()
def p7():
    c=CASES["P7"]; g=copy.deepcopy(GRAPH); g["definitions"][c["definition"]]["in"][c["port"]]=c["type"]
    p=TMP/"p7.json"; p.write_text(json.dumps(g))
    try: generate(p,TMP/"p7")
    except ValueError as e:
        print("REJECTED",e); require("incompatible connection" in str(e) and "/d/out/y" in str(e) and "/a/in/v" in str(e),"wrong rejection")
    else: raise AssertionError("type mismatch accepted")
def p8():
    t=traces(TMP/"left",10,"event_0")
    m=json.loads(Path("generated/map.json").read_text())
    for trace in t:
        init=trace["states"][0]
        for s in trace["states"][1:]:
            require(value(s["last_port"])==0,"wrong port")
            for k in m["fields"]:
                if k.startswith("root__g2__") or k.startswith("root__out__right_"):
                    require(value(s[k])==value(init[k]),"right changed "+k)
    print("ISOLATION",compare(t),"steps")
def p9():
    c=CASES["P9"]; g=copy.deepcopy(GRAPH); dn=c["definitions"]; nn=c["nodes"]
    def rename(spec):
        if "nodes" not in spec:return
        spec["nodes"]={nn[k]:dict(v,use=dn[v["use"]]) for k,v in spec["nodes"].items()}
        spec["edges"]=[[nn.get(x.split(".")[0],x.split(".")[0])+"."+x.split(".")[1] for x in e] for e in spec["edges"]]
    for d in g["definitions"].values(): rename(d)
    g["definitions"]={dn[k]:v for k,v in g["definitions"].items()}
    rename(g["root"])
    for ref,limit in zip(g["root"]["nodes"].values(),c["limits"]):ref["params"]["limit"]=limit
    p=TMP/"p9.json"; p.write_text(json.dumps(g))
    dest=TMP/"renamed"; generate(p,dest)
    run("quint","typecheck",str(dest/"bridge.qnt"))
    run("quint","verify","--backend","tlc",str(dest/"bridge.qnt"),"--invariant","inv")
    # Compile renamed wiring against renamed copies of the same editable node bodies.
    (TMP/"nodes").mkdir()
    for a,b in dn.items():
        if (ROOT/"nodes"/(a+".rs")).exists(): shutil.copy(ROOT/"nodes"/(a+".rs"),TMP/"nodes"/(b+".rs"))
    run("rustc","--edition=2021",str(dest/"main.rs"),"-o",str(TMP/"renamed-bin"))
    print("RENAMED",json.loads((dest/"map.json").read_text())["nodes"])
def report():
    link=os.environ.get("GITHUB_SERVER_URL","https://github.com")+"/"+os.environ.get("GITHUB_REPOSITORY","bugtracker-site/legendary-happiness")+"/actions/runs/"+os.environ.get("GITHUB_RUN_ID","local")
    lines=["# REPORT.md","",f"Execution: {link}","","| ID | Result | Log marker |","|---|---|---|"]
    for id in ["P1","P2","P3","P4","P5a","P5b","P6","P7","P8","P9"]:
        lines.append(f"| {id} | {DETAIL.get(id,'BLOQUEADO')} | RESULT {id} {RESULTS.get(id,'BLOQUEADO')} |")
    for title,cmd in [("Tracked files",["git","ls-files"]),("Commit history",["git","log","--stat"]),("Versions",["rustc","--version"]),("Cargo",["cargo","--version"]),("Quint",["quint","--version"]),("Java",["java","-version"]),("Python",["python3","--version"])]:
        p=subprocess.run(cmd,text=True,capture_output=True)
        lines += ["","## "+title,"","~~~",p.stdout+p.stderr,"~~~"]
    lines += ["","## Deviations","Public repo legendary-happiness instead of prueba-puente (user-directed). Generated files are reconstructed in CI and attached as artifact, not edited by hand. Restricted rule grammar and Rust syntax are specific to experiment. Temporary Quint Connect test crate has dependencies only for its adapter; production nodes have none. If Connect fails, fallback reason appears in the log.","","## Other work","None.","","## Failed attempts","Initial GitHub 403 (repository not authorized); user granted access. See execution log for all test failures and Connect attempt.","","## Example-specific patches","No node or graph data modified for baseline; mutations confined to test cases. Scenario uses fixed expected table. P7/P8 assertions refer to fixed instance names.","","## ITF variables",str(BASE[0].get("vars")) if BASE else "Unavailable"]
    Path("REPORT.md").write_text("\n".join(lines)+"\n")
BASE=[]
with tempfile.TemporaryDirectory() as d:
    TMP=Path(d)
    case("P1",p1)
    case("P2",p2)
    for id,fn in [("P3",lambda:negative_mutation("P3")),("P4",lambda:negative_mutation("P4")),("P5a",p5a),("P5b",lambda:negative_mutation("P5b")),("P6",p6),("P7",p7),("P8",p8),("P9",p9)]:
        if id in ("P3","P4","P6") and not BASE:
            RESULTS[id]="BLOQUEADO"; DETAIL[id]="BLOQUEADO: no baseline traces"; print("RESULT",id,"BLOQUEADO")
        else: case(id,fn)
    report()
sys.exit(0 if all(x=="PASA" for x in RESULTS.values()) else 1)
