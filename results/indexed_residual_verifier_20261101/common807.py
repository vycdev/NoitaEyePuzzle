"""Task-local I/O; no import-time clocks or writes, no historical runner imports."""
import os,sys,json,hashlib,datetime,time,signal
from pathlib import Path
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
G=D/'generated'
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True)
def save(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(canonical(x)+'\n')
def read(p):
    def unique(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError('duplicate key')
            d[k]=v
        return d
    return json.loads(Path(p).read_text(),object_pairs_hook=unique)
def sha(x):return hashlib.sha256(canonical(x).encode()).hexdigest()
def digest(p):
    p=Path(p).resolve();b=p.read_bytes()
    return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def setup():
    for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
    os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache'),UV_THREADPOOL_SIZE='1')
    (G/'tmp').mkdir(parents=True,exist_ok=True);(G/'cache').mkdir(parents=True,exist_ok=True)
def checkpoint(stage):
    now=datetime.datetime.now(datetime.timezone.utc)
    start=datetime.datetime.fromisoformat(read(D/'START.json')['utc'])
    row=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-start).total_seconds(),cpu=time.process_time())
    assert row['awake_seconds']<10800,'HARD_TIME_LIMIT'
    with (D/'CHECKPOINTS.jsonl').open('a') as f:f.write(canonical(row)+'\n')
    print(canonical(row),flush=True);return row
def passing():return dict(controls=True,control_order=True,inputs=True,complete=True,sensitive=True,budget=True,bound=True,runs_only=False,obstruction=False)
def finalizer(s):
    if not s['controls']:return 'FAILED_CONTROL'
    if not s['control_order']:return 'CONTROL_ORDER_MISSED'
    if not s['inputs'] or not s['complete']:return 'INPUT_LIMITED/INCOMPLETE'
    if not s['sensitive'] or not s['budget']:return 'INSTRUMENT_WEAK/PILOT_TOO_SLOW'
    if s['bound']:return 'INDEXED_VALIDATOR_COMPLETE'
    if s['runs_only']:return 'INDEXED_RUNS_ONLY'
    return 'PROOF_PARTIAL/FORMAT_OBSTRUCTION'
FIELDS=('id','R','J','M','largest','label')
def render(rows):return '\n'.join(['|'+'|'.join(FIELDS)+'|','|---|---:|---:|---:|---:|---|']+['|'+'|'.join(str(r[k]) for k in FIELDS)+'|' for r in rows])+'\n'
def parse(table):
    assert table.splitlines()[:2]==['|'+'|'.join(FIELDS)+'|','|---|---:|---:|---:|---:|---|']
    rows=[]
    for line in table.splitlines()[2:]:
        v=line.strip('|').split('|');assert len(v)==6
        rows.append(dict(zip(FIELDS,[v[0],*map(int,v[1:5]),v[5]])))
    return rows
def arm_budget():
    # All science workers are childless. Summed wait4 user+system is inclusive.
    used=sum(read(p)['cpu_seconds'] for p in G.glob('*.watch.json'))
    left=600-used-time.process_time()-2
    assert left>0
    def stop(sig,frame):raise TimeoutError('INCLUSIVE_600_CPU_CAP')
    signal.signal(signal.SIGPROF,stop);signal.setitimer(signal.ITIMER_PROF,left)
    return used
