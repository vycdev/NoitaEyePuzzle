"""Step 239: one serial worker, explicit synthetic inputs, bounded clock."""
import os
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_k]='1'
import datetime as dt, hashlib, importlib.util, json, math, statistics, sys, time
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
GEN=OUT/'generated'
OLD=ROOT/'results/joint_corner_encoder_20261029'
PACKETS=OLD/'generated/pilot_packets.jsonl'
START=dt.datetime.fromisoformat('2026-10-29T18:05:57+00:00')
CAP=12600
OPEN=[24,24,24,5,9,5,20,20,20]
ARMS=['TB3','DP2','GX']
COPY_CLASSES=['copied_aligned','copied_misaligned','one_copied','background']
RELATIONS=['R2','R3','chance']
def sha(b): return hashlib.sha256(b).hexdigest()
def save(name,z):
    (OUT/name).write_text(json.dumps(z,indent=2,allow_nan=False)+'\n')
def pin(p):
    p=Path(p).resolve()
    assert '/scratch/' not in str(p) and '/marathon17_20261029/' not in str(p)
    assert p.name!='messages.json' and not p.name.startswith('EYE_')
    b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=sha(b))
def clock(stage):
    now=dt.datetime.now(dt.timezone.utc);used=(now-START).total_seconds()
    z=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=used,remaining_seconds=CAP-used,
           basis='UTC elapsed conservatively charged as awake; owner-described never-sleep Mac; no power/event logs')
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
    print(json.dumps(z),flush=True)
    assert used<CAP,'3.5-hour time limit'
    return z
def dist(xs):
    a=sorted(x for x in xs if x is not None);n=len(a)
    return dict(n=n,missing=len(xs)-n,median=statistics.median(a) if n else None,
                central95=[a[max(0,math.ceil(.025*n)-1)],a[math.ceil(.975*n)-1]] if n else None)
def packets(mechanism=None):
    with PACKETS.open() as f:
        for line in f:
            q=json.loads(line)
            if mechanism is None or q['mechanism']==mechanism:yield q
def load(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def initialize():
    GEN.mkdir(exist_ok=True)
    for s in ['tmp','cache']:(GEN/s).mkdir(exist_ok=True)
    os.environ.update(TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'))
    try:os.nice(10);priority='nice +10'
    except OSError as e:priority='nice +10 denied by sandbox: '+str(e)
    if not (OUT/'START.json').exists():
        save('START.json',dict(start_utc=START.isoformat(),cap_awake_seconds=CAP,namespace=239000000,worker_processes=1,
                              numerical_threads=1,priority=priority,synthetic_only=True,owner_gate_unchanged=True))
    return priority
