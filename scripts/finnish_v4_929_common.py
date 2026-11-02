"""Step929 paths, conservative awake clock and single-worker accounting."""
import os, sys, time, json, hashlib, datetime, random, math, collections, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
R = ROOT / 'results/finnish_readability_v4_20261102'
G = R / 'generated'
O = G / 'books'
START = datetime.datetime.fromisoformat('2026-11-02T19:01:07+00:00')
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS',
          'MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'), PYTHONDONTWRITEBYTECODE='1')
sys.dont_write_bytecode = True
for p in [R,G,O,G/'tmp',G/'cache']: p.mkdir(parents=True,exist_ok=True)
def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    q=p.with_suffix(p.suffix+'.tmp');q.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n');q.replace(p)
def checkpoint(stage,**kw):
    now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds()
    assert elapsed<12600,'3.5h awake cap'
    row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,**kw)
    with (R/'CLOCK.jsonl').open('a') as f:f.write(canon(row)+'\n')
    print(canon(row),flush=True)
def charge(stage,seconds):
    p=R/'MACHINE.jsonl';used=sum(json.loads(x)['seconds'] for x in p.read_text().splitlines()) if p.exists() else 0
    assert used+seconds<=3000,'50 numerical minute cap'
    with p.open('a') as f:f.write(canon(dict(stage=stage,seconds=seconds,total_seconds=used+seconds))+'\n')
POOL=[13593,13580,12612,13663,10863,10481,11940,11967,60049,48387]
TBOOKS=[13662,13691]
HBOOKS=[10927,13850,13919,11296]
KINDS=['NATURAL','NONE','WORD_SALAD','DICTIONARY','REFRAIN','NUMBERS','MARKOV']
