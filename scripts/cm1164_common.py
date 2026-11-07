"""COMMUTE puzzle experiment: owned paths, one worker, timed own children."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/cm1164'
R = ROOT/'results/commute_1164_20261107'
for p in (G,R,G/'tmp',G/'cache',G/'books',G/'logs',G/'inputs',G/'answers',G/'outputs'):
    p.mkdir(parents=True,exist_ok=True)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS'):
    os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
import ast, collections, ctypes, datetime as dt, functools, hashlib, itertools, json, math, random, re, subprocess, time
PY='/Users/vycdev/eyeloop/venv/bin/python'
START=dt.datetime.fromisoformat('2026-11-07T03:22:20+00:00')
DEADLINE=START+dt.timedelta(seconds=12600)
L=[98,102,117,101,136,123,118,119,113]
ABC='abcdefghijklmnopqrstuvwxyz '
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
OPEN=[24,24,24,5,9,5,20,20,20]
ALIGN=[54,57,60,50,52,54,56,58,60]
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
    p=Path(p);return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def defs(p,names,ns):
    nodes=[n for n in ast.parse(Path(p).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names),(p,names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),ns)
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,method='All elapsed time charged on owner-declared nonsleeping Mac',numerical_workers=1,threads=1,**kw)
    with (R/'CLOCK1164.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    print(json.dumps(row),flush=True);assert now<DEADLINE;return elapsed
def child(script,args,cap,tag,memory=6*1024**3):
    clock('child_before',tag=tag,cap=cap)
    assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+30
    attempts=[]
    for attempt,mode in enumerate(('libproc','libproc','self')):
        log=G/'logs'/f'{tag}_{attempt}.log';rp=G/'logs'/f'{tag}_{attempt}.monitor.json'
        cmd=[PY,str(ROOT/'scripts/cm1164_limit.py'),'--cap',str(cap),'--memory',str(memory),'--mode',mode,'--receipt',str(rp),'--',str(ROOT/script),*map(str,args)]
        with log.open('w') as f:p=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
        assert rp.exists(),str(log)
        row=read(rp)|dict(tag=tag,attempt=attempt,mode=mode,log=pin(log),receipt=pin(rp),supervisor_returncode=p.returncode)
        attempts.append(row)
        with (R/'CHILDREN1164.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
        if row['reason']!='MONITOR_FAULT':break
    return attempts[-1]
def checkpoint(label):
    paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('cm1164_*')]+[str(R.relative_to(ROOT)),'notes/COMMUTE_20261107.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html']
    paths += [str(p.relative_to(ROOT)) for p in (ROOT/'notes/pending').glob('*_IDEAS_ROWS.md') if not re.search(r'step(?:1160|1162)_',p.name)]
    tracked=set(subprocess.check_output(['git','ls-files','--',*paths],text=True).splitlines())
    paths=[p for p in paths if (ROOT/p).exists() or p in tracked]
    subprocess.run(['git','add','-A','--',*paths],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
    subprocess.run(['git','-c','pack.threads=1','commit','-m','COMMUTE step1164: '+label],check=True)
    for _ in range(20):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
    raise RuntimeError('Push retry limit')
def folds():
    ledger=ROOT/'notes/IDEAS.md';body=ledger.read_bytes();rows=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        if re.search(r'step(?:1160|1162)_',p.name):continue
        raw=p.read_bytes();h=hashlib.sha256(raw).hexdigest();body+=f'\n\n<!-- FOLDED1164 {p.name} {h} -->\n'.encode()+raw+b'\n'
        rows.append(pin(p));p.unlink()
    ledger.write_bytes(body)
    write(R/'LEDGER_FOLD1164.json',dict(files=rows,excluded_running=[1160,1162]))
def mapchecks():
    subprocess.run([PY,'scripts/build_research_map.py'],check=True)
    subprocess.run(['node','tests/test_research_map.cjs'],check=True)
