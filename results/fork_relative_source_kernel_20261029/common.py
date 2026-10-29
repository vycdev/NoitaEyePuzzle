"""Step260: one serial numerical worker; explicit synthetic input paths."""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[name]='1'
import datetime as dt, hashlib, json, math, statistics, sys
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
GEN=OUT/'generated'
START=dt.datetime.fromisoformat('2026-10-29T19:02:06+00:00')
CAP=12600
S0=ROOT/'results/joint_corner_encoder_20261029/generated/pilot_packets.jsonl'
S234=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/tb3_fresh_onset_baseline_20261029/generated/main_v2_packets.jsonl')
GRID=ROOT/'results/source_agreement_inversion_20261029/generated/grid_packets.jsonl'
PILOT=ROOT/'results/source_agreement_inversion_20261029/generated/grid_pilot_v2_packets.jsonl'
OPEN=[24,24,24,5,9,5,20,20,20]
def sha(b):return hashlib.sha256(b).hexdigest()
def save(name,z):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(z,indent=2,allow_nan=False)+'\n')
def read(name):return json.loads((OUT/name).read_text())
def rows(p):
    with Path(p).open() as f:
        for line in f:
            if line.strip():yield json.loads(line)
def pin(p):
    p=Path(p).resolve()
    assert '/scratch/' not in str(p) and 'step256' not in str(p)
    h=hashlib.sha256();n=0
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b);n+=len(b)
    return dict(path=str(p),bytes=n,sha256=h.hexdigest())
def clock(stage):
    now=dt.datetime.now(dt.timezone.utc);used=(now-START).total_seconds()
    z=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=used,remaining_seconds=CAP-used)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
    print(json.dumps(z),flush=True)
    assert used<CAP,'3.5 hour awake cap'
    return z
def dist(xs):
    a=sorted(float(x) for x in xs if x is not None);n=len(a)
    return dict(n=n,median=statistics.median(a) if n else None,mean=statistics.mean(a) if n else None,
                central95=[a[max(0,math.ceil(.025*n)-1)],a[math.ceil(.975*n)-1]] if n else None)
def canonical(z):return json.dumps(z,sort_keys=True,separators=(',',':'))
def env():
    e=os.environ.copy();e.update(TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),PYTHONDONTWRITEBYTECODE='1',NOITA_DATA_ROOT=str(ROOT))
    return e
