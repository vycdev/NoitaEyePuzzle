"""Owned utilities. No target loader or target input is imported."""
import os
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import pathlib,json,hashlib,datetime,time,subprocess
D=pathlib.Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'
PY='/Users/vycdev/eyeloop/venv/bin/python'
START=datetime.datetime.fromisoformat('2026-10-30T13:39:26+00:00')
DEADLINE=START.timestamp()+10800
LENGTHS=[98,102,117,101,136,123,118,119,113]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
FAMILIES=['BG','DG','SF','SL','WF','CG','RF','AP','NT','SP']
IDS=[f+str(a)+str(b) for f in FAMILIES for a in range(2) for b in range(2)]
def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def clock(stage,reserve=1200):
    now=datetime.datetime.now(datetime.timezone.utc)
    v={'stage':stage,'utc':now.isoformat(),'elapsed_seconds':now.timestamp()-START.timestamp(),'remaining_seconds':DEADLINE-now.timestamp()}
    with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(v)+'\n')
    print(json.dumps(v),flush=True)
    if v['remaining_seconds']<reserve:raise TimeoutError('delivery reserve')
    return v['remaining_seconds']
def env():
    z=os.environ.copy();z.update(EDIT_NAMESPACE='725000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
    return z
def node(script,*args):
    return subprocess.run(['nice','-n','10','node','--single-threaded','--v8-pool-size=1',str(script),*map(str,args)],env=env(),text=True,capture_output=True,check=True)
def lcp(a,b):
    i=0
    while i<min(len(a),len(b)) and a[i]==b[i]:i+=1
    return i
def tree(s):return [lcp(a,b) for i,a in enumerate(s) for b in s[i+1:]]
def solve(s,tag,ids=None,amax=41,amin=1,cap=120,binary='solver725',fault='none'):
    folder=G/tag;folder.mkdir(parents=True,exist_ok=True)
    inp=folder/'input.txt';out=folder/'output.json'
    selected=IDS if ids is None else ids
    inp.write_text(' '.join(map(str,[len(selected),*[IDS.index(x) for x in selected],amin,amax,len(s)]))+'\n'+'\n'.join(' '.join(map(str,[len(x),*x])) for x in s)+'\n')
    t=time.monotonic()
    run=subprocess.run(['nice','-n','10',str(G/binary),str(G/'geometry.txt'),str(inp),str(out),str(cap),fault],env=env(),check=True,timeout=cap+10,capture_output=True,text=True)
    (folder/'stderr.log').write_text(run.stderr)
    v=read(out);v['process_seconds']=time.monotonic()-t
    return v
