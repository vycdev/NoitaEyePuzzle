"""Regenerate scientific outputs in a fresh task-local replica; keep all originals."""
from common554 import *
import shutil, sys, subprocess
def run():
    # A reproduction is a separate run with a fresh clock. It never overwrites
    # the original run, its receipts, code pins, or generated output.
    target=G/('reproduction_'+dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
    target.mkdir(exist_ok=False)
    replica=target/'results'/D.name;replica.mkdir(parents=True)
    inputs=json.loads((D/'INPUTS.json').read_text())['files']
    for item in inputs:
        src=ROOT/item['path'];assert canonical(pin(src))==canonical(item)
        dst=target/item['path'];dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
    files=('common554.py','counter554.py','theory554.py','study554.py','worker554.cjs','PROTOCOL.json','THEORY.md')
    for name in files:shutil.copy2(D/name,replica/name)
    for sub in ('tmp','cache'):(replica/'generated'/sub).mkdir(parents=True,exist_ok=True)
    entry=target/'entry.py'
    entry.write_text('import sys,datetime\nsys.path.insert(0,'+repr(str(replica))+')\nimport common554\ncommon554.START=datetime.datetime.now(datetime.timezone.utc)\nimport theory554,study554\ntheory554.run()\nstudy554.init()\nstudy554.stage("pilot")\nstudy554.stage("main")\n')
    subprocess.run([sys.executable,str(entry)],cwd=target,env=env(),check=True,timeout=10800)
    results=[]
    for name in ('THEORY_CHECKS.json','RANKING.json','CONTROLS.json','PILOT_SUMMARY.json','PILOT_GATE.json','MAIN_SUMMARY.json','VERDICT.json'):
        expected=json.loads((D/name).read_text());got=json.loads((replica/name).read_text());assert canonical(got)==canonical(expected),name;results.append(name)
    (target/'REPRODUCTION_COMPARISON.json').write_text(canonical(dict(status='PASS',canonical_scientific_outputs=results,clock='fresh reproduction clock; original scientific settings and receipts preserved'))+'\n')
    print(target)
if __name__=='__main__':run()
