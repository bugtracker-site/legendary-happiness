"""Static mobile-first views from the hierarchy, source, and actual node evidence."""
import html,json,os,sys
from pathlib import Path
g=json.loads(Path("graph.json").read_text())
e=json.loads(Path("generated/evidence.json").read_text())
dest=Path(sys.argv[1] if len(sys.argv)>1 else "site")
dest.mkdir(parents=True,exist_ok=True)
esc=html.escape
css="""<style>*{box-sizing:border-box}body{font:16px system-ui,sans-serif;background:#f5f6f8;color:#18212d;margin:0}main{max-width:760px;margin:auto;padding:16px}h1{font-size:1.5rem}a{color:#075b99}header{padding:14px;background:white;border-bottom:1px solid #ddd}nav{display:flex;gap:12px;flex-wrap:wrap}section{border:1px solid #ccd2d9;border-radius:12px;background:white;padding:13px;margin:12px 0}summary{cursor:pointer;font-weight:650;min-height:48px;padding:12px 0}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#edf1f4;padding:10px;border-radius:6px;font-size:.85rem}small{display:block}.fail{border:2px solid #b42318;background:#fff3f1}.pass{border-left:5px solid #23845a}.unknown{border-left:5px solid #888}.wire{padding:10px;background:#e8eef6;border-radius:8px;overflow-wrap:anywhere}code{overflow-wrap:anywhere}</style>"""
def pre(v):return "<pre>"+esc(json.dumps(v,ensure_ascii=False,indent=2))+"</pre>"
def view(nodes,prefix,mode,outer=None):
    out=[];outer=outer or {}
    for name,n in nodes.items():
        path=prefix+"/"+name;definition=n["use"]
        params={k:outer[v[1:]] if isinstance(v,str) and v.startswith("$") else v for k,v in n.get("params",{}).items()}
        if definition in g.get("composites",{}):
            d=g["composites"][definition]
            out.append(f'<section><details><summary>{esc(name)} · compuesto {esc(definition)}</summary><small>{esc(path)}</small><p>Parámetros</p>{pre(params)}<p>Conexiones internas</p>'+view(d["nodes"],path,mode,params)+"<p>Salidas</p>"+pre(d["exports"])+"</details></section>")
        else:
            d=g["definitions"][definition];status=e[mode].get(path,{})
            state=status.get("status","sin comprobar");cl={"PASA":"pass","FALLA":"fail"}.get(state,"unknown")
            source=status.get("source",Path("nodes",definition+".rs").read_text())
            out.append(f'<section class="{cl}"><details><summary>{esc(name)} · {esc(definition)} · {esc(state)}</summary><small>{esc(path)}</small><p>Entradas y conexiones</p>{pre(n["inputs"])}{pre(d["inputs"])}<p>Parámetros y estado</p>{pre(params)}{pre(d.get("state",{}))}<p>Salidas</p>{pre(d["outputs"])}<p>Condiciones</p>{pre(d["conditions"])}<p>Código Rust</p><pre>{esc(source)}</pre><p>Evidencia</p>{pre(status)}</details></section>')
        out.append('<div class="wire">'+esc(" · ".join(f"{src} → {name}.{port}" for port,src in n["inputs"].items()))+"</div>")
    return "".join(out)
for mode,title,filename in [("correct","Versión correcta","index.html"),("demo","Demostración · error deliberado","demo.html")]:
    run=os.environ.get("GITHUB_RUN_ID"); repo=os.environ.get("GITHUB_REPOSITORY")
    link=f"https://github.com/{repo}/actions/runs/{run}" if run and repo else ""
    body=f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title>{css}</head><body><header><nav><a href="index.html">Correcta</a><a href="demo.html">Demostración</a></nav></header><main><h1>{title}</h1><p>Toca un compuesto para entrar; toca un nodo para ver su contrato, código y evidencia.</p><p><a href="{esc(link)}">Ejecución de GitHub Actions</a></p><h2>Entrada raíz</h2>{pre(g["root"]["inputs"])}<h2>Grafo</h2>{view(g["nodes"],"root",mode)}<h2>Salidas raíz</h2>{pre(g["root"]["outputs"])}<h2>Pruebas de fase 3</h2>{pre(e["tests"])}</main></body></html>"""
    (dest/filename).write_text(body)
    print("PAGE GENERATED",filename,len(body),flush=True)
