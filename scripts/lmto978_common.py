"""Owned paths, serial resource accounting and sealed synthetic puzzle calls."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / 'results/lm_tied_one_978_20261103'
G = D / 'generated'
START = dt.datetime.fromisoformat(os.environ.get('LMTO978_START','2026-11-03T15:59:38+00:00'))
ABC = 'abcdefghijklmnopqrstuvwxyz '
L = [98,102,117,101,136,123,118,119,113]
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[name] = '1'
sys.dont_write_bytecode = True
for sub in ('tmp','cache','inputs','answers','outputs','books'):
    (G/sub).mkdir(parents=True, exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'))

def read(p): return json.loads(Path(p).read_text())
def canon(x): return json.dumps(x, sort_keys=True, separators=(',',':'), allow_nan=False)
def write(p,x):
    p=Path(p); p.parent.mkdir(parents=True,exist_ok=True)
    q=p.with_suffix(p.suffix+'.tmp'); q.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n'); q.replace(p)
def digest(x): return hashlib.sha256(canon(x).encode()).hexdigest()
def pin(p):
    p=Path(p); b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def used():
    p=D/'MACHINE.jsonl'
    return sum(json.loads(s)['seconds'] for s in p.read_text().splitlines()) if p.exists() else 0
def charge(stage,seconds):
    row=dict(stage=stage,seconds=seconds,total_seconds=used()+seconds)
    with (D/'MACHINE.jsonl').open('a') as f: f.write(canon(row)+'\n')
    assert row['total_seconds']<12000, '200 summed machine minute limit'
def boundary(stage):
    now=dt.datetime.now(dt.timezone.utc)
    clockpath=D/'CLOCK.jsonl'
    if clockpath.exists():
        previous=json.loads(clockpath.read_text().splitlines()[-1]);gap=(now-dt.datetime.fromisoformat(previous['utc'])).total_seconds()
        if gap>1200 and used()-previous.get('machine_seconds',0)<1 and not (G/'ACTIVE.json').exists():
            gp=D/'TIMING_GAP.json';rows=read(gp).get('gaps',[]) if gp.exists() else []
            rows.append(dict(start=previous['utc'],end=now.isoformat(),seconds=gap,cause='UNKNOWN; no own task worker active between checkpoints',charged_awake=True,excluded_new_cell_cutoff=True))
            write(gp,dict(gaps=rows,total_seconds=sum(r['seconds'] for r in rows)))
    slot=subprocess.run([str(Path.home()/'eyeloop/longjob_runner.sh'),'status'],capture_output=True,text=True,check=True).stdout.strip()
    row=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),machine_seconds=used(),slot=slot,workers=1)
    row['new_cell_seconds']=row['awake_seconds']-(read(D/'TIMING_GAP.json')['total_seconds'] if (D/'TIMING_GAP.json').exists() else 0)
    with (D/'CLOCK.jsonl').open('a') as f:f.write(canon(row)+'\n')
    assert row['awake_seconds']<14400, 'four hour awake limit'
    return row

def run_native(tag,inp,cap,binary=None):
    out=G/'outputs'/f'{tag}.json'; seal=out.with_suffix('.SEAL.json')
    assert not out.exists() and not seal.exists()
    binary=Path(binary or G/'solver');binary_pin=pin(binary);tic=time.monotonic()
    with out.with_suffix('.log').open('w') as log:
        subprocess.run([str(binary),str(inp),str(out)],stdout=log,stderr=log,timeout=cap+30,check=True)
    elapsed=time.monotonic()-tic
    write(seal,dict(tag=tag,input=pin(inp),output=pin(out),binary=binary_pin,wall_seconds=elapsed,utc=dt.datetime.now(dt.timezone.utc).isoformat()))
    charge(tag,elapsed)
    return read(out)
