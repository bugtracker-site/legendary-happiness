"""Scope gate, restricted node syntax, and trace replay with localization."""
import json,re,subprocess,sys
from pathlib import Path
class Rejected(Exception): pass

def gate(definition,changed):
    allowed="nodes/"+definition+".rs"
    for path in changed:
        if path!=allowed:
            raise Rejected(f"NODO DESCONOCIDO | scope: {path} not allowed for {definition} | input: proposal")
    src=Path(allowed).read_text()
    src=re.sub(r"//[^\n]*|/\*[\s\S]*?\*/","",src)
    # Deliberately narrow arithmetic/boolean Rust subset; no paths, strings, macros,
    # imports, external calls, attributes, global items or arbitrary identifiers.
    m=re.fullmatch(r"\s*pub\s+fn\s+run\s*\(([^()]*)\)\s*->\s*\(([^()]*)\)\s*\{([\s\S]*)\}\s*",src)
    if not m:
        raise Rejected(f"{definition} | node purity: signature/body subset | input: source")
    params=set(re.findall(r"(\w+)\s*:",m[1]))
    body=m[3]
    words=set(re.findall(r"[A-Za-z_]\w*",body))
    if words-params-{"if","else","true","false","return"} or re.search(r"[^A-Za-z0-9_\s+*/%<>=!&|(),{};-]",body) or "::" in body or re.search(r"\w+\s*\(",body):
        raise Rejected(f"{definition} | node purity: forbidden operation | input: source")

def value(v):
    if isinstance(v,dict) and "#bigint" in v: return int(v["#bigint"])
    return v

def render(v):
    return str(v).lower()

def compare(traces, binary="target/debug/puente"):
    m=json.loads(Path("generated/map.json").read_text())
    inp=[]; expected=[]
    for trace in traces:
        inp.append("")
        for s in trace["states"][1:]:
            s={k:value(v) for k,v in s.items()}
            port,val=s["last_port"],s["last_value"]
            inp.append(f"{port} {val}")
            expected.append((port,val,s))
    p=subprocess.run([binary],input="\n".join(inp)+"\n",text=True,capture_output=True,check=True)
    rows=p.stdout.splitlines()
    if len(rows)!=len(expected): raise RuntimeError("replay row count mismatch")
    for row,(port,val,s) in zip(rows,expected):
        actual=row.split(",")
        if len(actual)!=len(m["fields"]): raise RuntimeError("snapshot width mismatch")
        for k,a in zip(m["fields"],actual):
            if a!=render(s[k]):
                path=m["owners"][k]
                node=m["nodes"].get(path,{})
                raise Rejected(f"{path} ({node.get('definition','unknown')}) | rule: {node.get('rule','output mismatch')} | input: {m['ports'][port]} {val} | {k}: expected {render(s[k])}, got {a}")
    return len(expected)

def check(definition,changed,traces):
    gate(definition,changed)
    subprocess.run(["cargo","build","--locked","--quiet"],check=True)
    return compare(traces)

if __name__=="__main__":
    try:
        definition=sys.argv[1]
        changed=json.loads(sys.argv[2])
        traces=[json.loads(p.read_text()) for p in Path(sys.argv[3]).glob("*.itf.json")]
        if not traces: raise RuntimeError("no traces")
        print("checked steps:",check(definition,changed,traces))
    except Rejected as e: print(e); sys.exit(1)
    except Exception as e: print("NODO DESCONOCIDO |",e); sys.exit(2)
