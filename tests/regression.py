"""Run the original R2 test file unchanged with its flat fixture and new tools."""
import os,shutil,subprocess,sys,tempfile
from pathlib import Path
root=Path.cwd()
with tempfile.TemporaryDirectory() as td:
    p=Path(td)
    for name in ("tools","nodes","tests"):
        shutil.copytree(root/name,p/name,ignore=shutil.ignore_patterns("target","__pycache__"))
    for name in ("scenario.json","Cargo.toml","Cargo.lock"):
        shutil.copy2(root/name,p/name)
    shutil.copy2(root/"tests/ronda2_graph.json",p/"graph.json")
    env=dict(os.environ,NODE_POLICY=str(root/"tools/ast/target/debug/node-policy"))
    sys.exit(subprocess.run([sys.executable,"-u","tests/run_cases.py"],cwd=p,env=env).returncode)
