"""Task-local I/O, timing and the actual first-match consumer."""
import os, sys, json, hashlib, datetime, time
from pathlib import Path
D = Path(__file__).resolve().parent
ROOT = D.parents[1]
G = D/'generated'
START = datetime.datetime.fromisoformat('2026-11-01T05:41:44+00:00')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS',
          'MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'),
                  CLANG_MODULE_CACHE_PATH=str(G/'cache'), UV_THREADPOOL_SIZE='1')
sys.path.insert(0,str(D))

def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'))

def save(path, x):
    path = Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(canonical(x)+'\n')

def read(path):
    return json.loads(Path(path).read_text())

def digest(path):
    raw = Path(path).read_bytes()
    return dict(path=str(Path(path).resolve()),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def checkpoint(stage):
    now = datetime.datetime.now(datetime.timezone.utc)
    x = dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),
             cpu_seconds=time.process_time())
    assert x['awake_seconds'] < 10800, 'HARD_TIME_LIMIT'
    with (D/'CHECKPOINTS.jsonl').open('a') as f:
        f.write(canonical(x)+'\n')
    print(canonical(x),flush=True)
    return x

def finalizer(state):
    if not state['controls']: return 'FAILED_CONTROL'
    if not state['control_order']: return 'CONTROL_ORDER_MISSED'
    if not state['inputs'] or not state['complete']: return 'INPUT_LIMITED/INCOMPLETE'
    if not state['sensitive'] or not state['budget']: return 'INSTRUMENT_WEAK/PILOT_TOO_SLOW'
    if state['theorem']: return 'THEOREM_COMPLETE'
    return 'THEORY_PARTIAL'

def passing():
    return dict(controls=True,control_order=True,inputs=True,complete=True,
                sensitive=True,budget=True,theorem=True)

def render(rows):
    lines=['|id|R|J|M|largest|label|','|---|---:|---:|---:|---:|---|']
    for row in rows:
        lines.append('|'+ '|'.join(str(row[k]) for k in ('id','R','J','M','largest','label'))+'|')
    return '\n'.join(lines)+'\n'

def parse(table):
    rows=[]
    for line in table.splitlines()[2:]:
        v=line.strip('|').split('|')
        assert len(v)==6
        rows.append(dict(id=v[0],R=int(v[1]),J=int(v[2]),M=int(v[3]),largest=int(v[4]),label=v[5]))
    return rows
