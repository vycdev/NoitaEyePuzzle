print('784_COMMON_ENTRY', flush=True)
import faulthandler; faulthandler.enable()
import os, sys, json, hashlib, time, datetime
from pathlib import Path
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
G=D/'generated'
OLD=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/slip_twin_text_20261031/generated')
START='2026-10-31T22:01:36+00:00'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'): os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='784000000')
sys.path.insert(0,str(D))
def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def canonical(x): return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def digest(x): return hashlib.sha256(canonical(x).encode()).hexdigest()
def filehash(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1048576),b''): h.update(b)
    return h.hexdigest()
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    t=p.with_suffix(p.suffix+'.tmp');t.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n');t.replace(p)
def checkpoint(stage,**kw):
    x={'stage':stage,'utc':utc(),'elapsed_awake_s':time.time()-datetime.datetime.fromisoformat(START).timestamp(),**kw}
    with (D/'CLOCK.jsonl').open('a') as f:f.write(canonical(x)+'\n')
    write(D/(stage.upper()+'_CHECKPOINT.json'),x);return x
