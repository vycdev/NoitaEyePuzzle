import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[_v]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import datetime,hashlib,json,pathlib,subprocess,time
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
START=datetime.datetime.fromisoformat('2026-10-30T08:45:45+00:00');CAP=10800;RESERVE=1200
def save(p,x):
    p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(p):return json.loads(pathlib.Path(p).read_text())
def rows(p):return [json.loads(s) for s in pathlib.Path(p).read_text().splitlines() if s]
def pin(p):
    b=pathlib.Path(p).read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage,delivery=False):
    now=datetime.datetime.now(datetime.timezone.utc);used=(now-START).total_seconds();x=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=used,remaining_seconds=CAP-used)
    with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
    print(json.dumps(x),flush=True);assert used<CAP-(0 if delivery else RESERVE),'time limit';return CAP-used
def env():
    return os.environ|dict(EDIT_NAMESPACE='582000000',NOITA_DATA_ROOT=str(G/'deps'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
def node(script,*args):
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/script),*map(str,args)],cwd=ROOT,env=env(),check=True,timeout=max(1,clock('before_node:'+script)-RESERVE))
def trials(base,n):
    residues={'en':[0,1,2],'fi':[3,4,5,6,7,8]};out=[];used=set()
    for k in range(n//2):
        for l in ('en','fi'):
            r=residues[l][k%len(residues[l])];t=base+(r-base)%9
            while t in used:t+=9
            used.add(t);out.append(t)
    return out
def generate(dest,base,n):
    dest=pathlib.Path(dest)
    jobs=[dict(id=f,trial=t,stage=dest.name) for t in trials(base,n) for f in ('K0','QT_TC6_3')]
    return generate_jobs(dest,jobs)
def generate_jobs(dest,jobs):
    dest=pathlib.Path(dest);dest.mkdir(parents=True,exist_ok=False)
    save(dest/'jobs.json',jobs);deadline=START.timestamp()+CAP-RESERVE
    node('generate602.cjs',dest/'jobs.json',dest/'originals.jsonl',deadline)
    node('null602.cjs',dest/'originals.jsonl',dest/'nulls.jsonl',dest/'traces.jsonl',deadline)
    return rows(dest/'originals.jsonl'),rows(dest/'nulls.jsonl')
def freeze(name):
    ps=[p for p in D.iterdir() if p.suffix in ('.py','.cjs') or p.name in ('PROTOCOL.json','INPUTS.json','EXPECTED_CONTROLS.json','EXPECTED_ADDENDUM.json')]
    save(D/name,dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={p.name:pin(p) for p in sorted(ps)}))
def checkfreeze(name):
    for name,q in load(D/name)['files'].items():assert pin(D/name)==q,name
    for q in load(D/'INPUTS.json')['files']:
        assert pin(D/q['destination'])=={k:q[k] for k in ('bytes','sha256')},q['destination']
