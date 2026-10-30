"""Step548 single-worker clock, exact allowlist, and local artifacts."""
import os
for _name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_name]='1'
import datetime as dt, hashlib, json, pathlib, time
D=pathlib.Path(__file__).resolve().parent
ROOT=D.parents[1]
G=D/'generated'
PY='/Users/vycdev/eyeloop/venv/bin/python'
START=dt.datetime.fromisoformat('2026-10-30T06:48:55+00:00')
CAP=14400
RESEARCH_CAP=CAP-1500
def save(name,obj):
    p=D/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
    p=pathlib.Path(p);b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage,delivery=False):
    now=dt.datetime.now(dt.timezone.utc);used=(now-START).total_seconds()
    z=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=used,remaining_seconds=CAP-used)
    with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
    print(json.dumps(z),flush=True)
    if used>=(CAP-60 if delivery else RESEARCH_CAP):raise TimeoutError(stage)
    return (CAP if delivery else RESEARCH_CAP)-used
def env():
    e=os.environ.copy();e.update(PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),NOITA_DATA_ROOT=str(ROOT),EDIT_NAMESPACE='548000000')
    return e
def seal(name):
    paths=[p for p in D.iterdir() if p.suffix in ('.py','.cjs','.cpp')]
    paths += [D/x for x in ('MENU.json','PROTOTYPES.json','DESIGN.json','INPUTS.json','PIPELINE_INPUT_CLOSURE.json','SOURCE_LAWS.json','THEORY.md','PREDICTIONS.json') if (D/x).exists()]
    save(name,dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(p) for p in sorted(paths)]))
def checkseal(name):
    for x in json.loads((D/name).read_text())['files']:assert pin(ROOT/x['path'])==x,x['path']
