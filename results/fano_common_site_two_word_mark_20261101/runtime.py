import datetime,faulthandler,hashlib,json,os,signal,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
START=1793575525 # 2026-11-01T23:25:25Z
# [record occurrences, coordinate/label checks, scalar/parser visits, processed bytes, inclusive CPU seconds]
LIMIT=[5000000,320000000,500000000,4000000000,2000]
UNIT=[250000,13900000,22000000,160000000,60]
FIXED=[900000,96000000,140000000,1200000000,900]
COMPONENTS={'prepare':[2200,800000,100000,100000,2],
 'atlas':[114000,2700000,2200000,18000000,8],
 'physical':[10000,4600000,300000,3000000,5],
 'C':[122000,5500000,5000000,30000000,20],
 'report':[1500,100000,5000000,40000000,8],
 'parser':[10,10000,4000000,15000000,5],
 'witness':[90,10000,3000000,15000000,5],
 'seal':[200,180000,2400000,38900000,7]}
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def entry():
    faulthandler.enable()
    # Only timers inherited by THIS owned Python are disabled.
    for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF):signal.setitimer(timer,0)
    for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[key]='1'
    assert time.time()-START<10800,'hard deadline'
def clock(stage,checkpoint=False):
    entry();assert time.time()-START<9000 or stage.startswith('delivery'),'science cutoff'
    with (ROOT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'utc':now(),'stage':stage,'checkpoint':checkpoint})+'\n')
def dump(obj):return json.dumps(obj,sort_keys=True,separators=(',',':')).encode()+b'\n'
def write(path,obj):path.write_bytes(dump(obj))
def sha(data):return hashlib.sha256(data).hexdigest()
def parse(data):
    def pairs(items):
        out={}
        for k,v in items:
            if k in out:raise ValueError('duplicate key')
            out[k]=v
        return out
    return json.loads(data,object_pairs_hook=pairs)
def visits(x):
    if isinstance(x,dict):return 1+sum(1+visits(v) for v in x.values())
    if isinstance(x,list):return 1+sum(visits(v) for v in x)
    return 1
def charge(stage,target):
    with (ROOT/'METERS.jsonl').open('a') as f:f.write(json.dumps({'utc':now(),'target':target,'entered':stage,'charged':COMPONENTS[stage]})+'\n')
