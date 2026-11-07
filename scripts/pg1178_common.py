"""POLEGATE puzzle campaign; exact inherited decoder, relocated output paths."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/pg1178'
R = ROOT/'results/polegate_1178_20261107'
for p in (G,R,*[G/s for s in ('tmp','cache','books','inputs','answers','outputs','logs','pinned','menu')]):
    p.mkdir(parents=True,exist_ok=True)
import np1174_common as common
import np1174_models as models
import np1174_solver as solver
import np1174_source as source
import np1174_nulls as nulls
import np1174_independent as independent
import datetime as dt
START=dt.datetime.fromisoformat('2026-11-07T15:24:55+00:00')
DEADLINE=START+dt.timedelta(seconds=12600)
# The source files and solving algorithm remain byte-identical. Only inherited
# global output locations are redirected, including the identical native binary.
for module in (common,models,solver,source,nulls,independent):
    module.G=G;module.R=R;module.START=START;module.DEADLINE=DEADLINE
from np1174_solver import *
G=ROOT/'generated/pg1178';R=ROOT/'results/polegate_1178_20261107'
from concurrent.futures import ThreadPoolExecutor
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS'):
    os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
PY='/Users/vycdev/eyeloop/venv/bin/python'
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc)
    x=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),**kw)
    with (R/'CLOCK1178.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
    print(json.dumps(x),flush=True)
    assert now<DEADLINE
    return x
def remaining(boundary=12600):
    return (START+dt.timedelta(seconds=boundary)-dt.datetime.now(dt.timezone.utc)).total_seconds()
def checkpoint(label):
    paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('pg1178_*')]
    paths += [str(R.relative_to(ROOT)),'notes/POLEGATE_20261107.md','notes/pending/step1178_IDEAS_ROWS.md']
    paths=[p for p in paths if (ROOT/p).exists()]
    subprocess.run(['git','add','--',*paths],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode:
        subprocess.run(['git','-c','pack.threads=1','commit','-m','POLEGATE step1178: '+label],check=True)
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    for _ in range(30):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:
            return commit
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
        commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    raise RuntimeError('Could not deliver checkpoint')
def child(script,args,cap,tag,memory=6*1024**3):
    log=G/'logs'/f'{tag}.log';receipt=G/'logs'/f'{tag}.monitor.json'
    cmd=[PY,str(ROOT/'scripts/np1174_limit.py'),'--cap',str(cap),'--memory',str(memory),'--mode','libproc','--receipt',str(receipt),'--',str(ROOT/script),*map(str,args)]
    with log.open('w') as f:p=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=os.environ.copy())
    x=read(receipt)|dict(tag=tag,log=pin(log),receipt=pin(receipt),supervisor_returncode=p.returncode)
    with (R/'CHILDREN1178.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
    return x
def call(spec,tag,cap):
    ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json'
    assert not op.exists(),tag
    write(ip,spec|dict(seconds=cap));clock('call_before',tag=tag,cap=cap)
    mon=child('scripts/pg1178_worker.py',[ip,op],cap+15,tag)
    seal=pin(op) if op.exists() else None
    out=read(op) if seal and mon['reason']=='EXIT' else dict(status='CAPPED',monitor_reason=mon['reason'])
    row=dict(status=out['status'],input=pin(ip),output=seal,monitor=mon,nodes=out.get('nodes'),seconds=out.get('total_seconds'),initial=out.get('phase_candidates_initial'))
    write(R/f'SEAL_{tag}.json',row)
    return out,row
def crib_for(answer,rung):
    if rung=='R':return None
    n=int(rung[1:])
    return [row[:min(n,OPEN[b])] for b,row in enumerate(answer['plaintext'])]
def grade(out,a):
    if out['status']!='SAT':return dict(correct=None,total=1027,success=False)
    assert len(sum(out['plaintext'],[]))==1027
    assert independent.replay('POLEFIX17',out['key'],out['sigma'],out['plaintext'])==a['ciphertext']
    correct=sum(x==y for x,y in zip(sum(out['plaintext'],[]),sum(a['plaintext'],[])))
    return dict(correct=correct,total=1027,success=correct>=1007,exact_reencryption=True,residual_equivalence='trivial' if correct==1027 else 'All residuals jointly witnessed by legal recovered key and exact full ciphertext re-encryption')
def pair_calls(specs,tags,cap):
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures=[pool.submit(call,s,t,cap) for s,t in zip(specs,tags)]
        return [f.result() for f in futures]
def check_pins():
    pins=read(R/'PINS1178.json')
    for x in pins['files']:
        p=Path(x['path']);p=p if p.is_absolute() else ROOT/p
        assert pin(p)==x,(p,'pin changed')
    return pins
