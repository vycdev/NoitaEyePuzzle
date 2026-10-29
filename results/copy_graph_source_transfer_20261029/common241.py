"""Owned files, exact external allowlist and conservative awake clock."""
import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[v]='1'
import datetime as dt,hashlib,json,time,sys
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1];GEN=OUT/'generated'
def save(name,q):
    p=OUT/name;assert p.is_relative_to(OUT)
    p.write_text(json.dumps(q,indent=2,sort_keys=True,allow_nan=False)+'\n')
def read(name):return json.loads((OUT/name).read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(path):
    p=Path(path).resolve();allowed={str((ROOT/x).resolve()) for x in read('ACCESS.json')['read_exact']}
    assert p.is_relative_to(OUT) or str(p) in allowed,('unlisted',str(p))
    b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=sha(b))
def clock(stage):
    s=read('START.json');now=dt.datetime.now(dt.timezone.utc)
    elapsed=max((now-dt.datetime.fromisoformat(s['utc'])).total_seconds(),time.monotonic()-s['monotonic_reference']+(dt.datetime.fromisoformat(s['monotonic_reference_utc'])-dt.datetime.fromisoformat(s['utc'])).total_seconds())
    q=dict(stage=stage,utc=now.isoformat(),charged_seconds=elapsed,remaining_seconds=12600-elapsed)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
    print(json.dumps(q),flush=True);assert elapsed<12600,'HARD_TIME_LIMIT';return q
def freeze(name,files,**kw):
    save(name,dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(OUT/f) for f in files],**kw))
    (OUT/(name+'.sha256')).write_text(pin(OUT/name)['sha256']+'\n')
def verify(name):
    assert pin(OUT/name)['sha256']==(OUT/(name+'.sha256')).read_text().strip()
    for q in read(name)['files']:assert pin(q['path'])==q,q['path']
def rows(file):
    with (GEN/file).open() as f:
        for line in f:
            if line.strip():yield json.loads(line)
if __name__=='__main__':clock(sys.argv[1])
