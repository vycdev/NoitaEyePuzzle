import os
for _name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[_name]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import datetime, hashlib, json, pathlib, time
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';ROOT=D.parents[1]
START=datetime.datetime.fromisoformat('2026-10-30T12:46:34+00:00')
DEADLINE=START.timestamp()+14400
ARMS=('R_6_3','K0')
def put(path,obj):path.write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n')
def get(path):return json.loads(path.read_text())
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def stamp(stage,**kw):
    now=datetime.datetime.now(datetime.timezone.utc)
    with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=now.isoformat(),elapsed_awake=(now-START).total_seconds(),monotonic=time.monotonic(),**kw))+'\n')
    if now.timestamp()>=DEADLINE:raise TimeoutError('4-hour measured awake cap')
def check(stage,reserve=1500):
    stamp(stage)
    if time.time()+reserve>=DEADLINE:raise TimeoutError('delivery reserve reached')
def lines(path):
    with path.open() as f:
        for line in f:
            if line.strip():yield json.loads(line)
