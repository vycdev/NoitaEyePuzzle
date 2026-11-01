"""Owned step804 I/O. No historical runner or natural-source imports."""
import os, sys, json, hashlib, datetime, time, signal
from pathlib import Path
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
G=D/'generated'
START=datetime.datetime.fromisoformat('2026-11-01T06:29:43+00:00')
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS',
            'MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[key]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),
                  CLANG_MODULE_CACHE_PATH=str(G/'cache'),UV_THREADPOOL_SIZE='1')
sys.path.insert(0,str(D))

def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True)

def save(path,x):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(canonical(x)+'\n')

def read(path):
    # Reject duplicate object keys: an authenticated string has one interpretation.
    def unique(items):
        result={}
        for k,v in items:
            if k in result:raise ValueError('duplicate JSON key')
            result[k]=v
        return result
    return json.loads(Path(path).read_text(),object_pairs_hook=unique)

def digest(path):
    path=Path(path).resolve();raw=path.read_bytes()
    return dict(path=str(path),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def sha(x):return hashlib.sha256(canonical(x).encode()).hexdigest()

def checkpoint(stage):
    now=datetime.datetime.now(datetime.timezone.utc)
    record=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),
                cpu_seconds=time.process_time())
    assert record['awake_seconds']<10800,'HARD_TIME_LIMIT'
    with (D/'CHECKPOINTS.jsonl').open('a') as f:f.write(canonical(record)+'\n')
    print(canonical(record),flush=True)
    return record

def passing():
    return dict(controls=True,control_order=True,inputs=True,complete=True,
                sensitive=True,budget=True,bound=True,obstruction=False)

def finalizer(state):
    if not state['controls']:return 'FAILED_CONTROL'
    if not state['control_order']:return 'CONTROL_ORDER_MISSED'
    if not state['inputs'] or not state['complete']:return 'INPUT_LIMITED/INCOMPLETE'
    if not state['sensitive'] or not state['budget']:return 'INSTRUMENT_WEAK/PILOT_TOO_SLOW'
    if state['bound']:return 'VALIDATOR_BOUND_COMPLETE'
    if state['obstruction']:return 'CERTIFICATE_LIMIT'
    return 'THEORY_PARTIAL'

FIELDS=('id','R','J','M','largest','label')
def render(rows):
    lines=['|'+'|'.join(FIELDS)+'|','|---|---:|---:|---:|---:|---|']
    return '\n'.join(lines+['|'+'|'.join(str(r[k]) for k in FIELDS)+'|' for r in rows])+'\n'

def parse(table):
    assert table.splitlines()[:2]==['|'+'|'.join(FIELDS)+'|','|---|---:|---:|---:|---:|---|']
    rows=[]
    for line in table.splitlines()[2:]:
        v=line.strip('|').split('|');assert len(v)==6
        rows.append(dict(id=v[0],R=int(v[1]),J=int(v[2]),M=int(v[3]),largest=int(v[4]),label=v[5]))
    return rows

def locate_native():
    # Resolve only the sixteen exact native paths named in 801's manifest.
    old=ROOT/'results/donor_context_theorem_20261101'
    manifest=read(old/'GENERATED_MANIFEST.json')
    names=('CONTEXT_SHORT','CONTEXT_BREAK','SHARED_TWO','COORDINATE_BREAK',
           'CLIPPED_CONTEXT','OVERWRITE_CONTEXT','PERIODIC_BOUNDARY','UNKNOWN_RESIDUAL')
    entries={r['path']:r for r in manifest['files']}
    out=[]
    for name in names:
        for s in (0,3):
            path=old/'generated/native'/f'{name}_s{s}.json'
            pin=entries[str(path)];assert digest(path)==pin
            cert=read(path);assert cert['id']==name and cert['s']==s and cert['L']==24
            out.append((pin,cert))
    return out

def cpu_used():
    # Scientific workers never spawn children; supervisor's wait4 is the inclusive receipt.
    return time.process_time()

def science_budget():
    previous=read(D/'CPU_BUDGET.json') if (D/'CPU_BUDGET.json').exists() else dict(used=0,stages=[])
    # Arm an own-worker CPU timer, not a wall estimate. Include interpreter and
    # import CPU already spent. A timeout stops the affected stage, never grades
    # a capped graph as complete. Science children have no descendants.
    left=600-previous['used']-cpu_used()
    assert left>0,'SCALING_INCLUSIVE_CPU_CAP'
    def timeout(signum,frame):raise TimeoutError('SCALING_INCLUSIVE_CPU_CAP')
    signal.signal(signal.SIGPROF,timeout)
    signal.setitimer(signal.ITIMER_PROF,left)
    return previous,cpu_used()

def finish_budget(stage,previous,begin):
    used=cpu_used()
    previous['used']+=used;previous['stages'].append(dict(stage=stage,cpu_seconds=used,
                                                        cold_start_and_import_cpu=begin))
    save(D/'CPU_BUDGET.json',previous)
    assert previous['used']<600,'SCALING_INCLUSIVE_CPU_CAP'
