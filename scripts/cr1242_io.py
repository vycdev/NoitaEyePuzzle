"""Read receipts and clock checkpoints for the independent puzzle rebuild."""
from pathlib import Path
import datetime, hashlib, json, os, sys, time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/cleanroom_1242_20261110'
START = '2026-11-10T03:41:00+00:00'

def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def record(path, purpose, data=None):
    p = Path(path)
    if not p.is_absolute(): p = ROOT / p
    if data is None: data = p.read_bytes()
    row = dict(utc=utc(), path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),
               purpose=purpose, bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    journal=OUT/'READS1242.jsonl';part=0
    while journal.exists() and journal.stat().st_size>=600_000:
        part+=1;journal=OUT/f'READS1242_PART{part:03d}.jsonl'
    with journal.open('a') as f: f.write(json.dumps(row, sort_keys=True)+'\n')
    return data

def read(path, purpose):
    return record(path, purpose)

def checkpoint(stage, **kw):
    elapsed=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(START)).total_seconds()
    st=os.statvfs(ROOT)
    row=dict(utc=utc(), stage=stage, elapsed_awake_seconds=elapsed,
             clock='UTC elapsed; owner states this Mac never sleeps', free_bytes=st.f_bavail*st.f_frsize, **kw)
    with (OUT / 'CHECKPOINTS1242.jsonl').open('a') as f: f.write(json.dumps(row, sort_keys=True)+'\n')
    print(json.dumps(row, sort_keys=True))
    if row['free_bytes'] < 8*1024**3: raise RuntimeError('Own new bulk stopped: less than 8 GiB free')
    return row

if __name__=='__main__':
    if sys.argv[1]=='checkpoint': checkpoint(sys.argv[2])
    else:
        for p in sys.argv[1:]: print('\nFILE '+p+'\n'+read(p,'cleanroom allowed note or housekeeping').decode())
