"""Step995 serial puzzle research IO. Historical paths are read-only."""
import os, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
RUN_NAME=os.environ.get('N1X995_RUN_NAME','naming_1x_995_20261104')
assert RUN_NAME.startswith('naming_1x_995_')and'/'not in RUN_NAME and'..'not in RUN_NAME
R=ROOT/'results'/RUN_NAME; G=R/'generated'
for n in ['tmp','cache','inputs','outputs','answers','books']:(G/n).mkdir(parents=True,exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1');sys.dont_write_bytecode=True
import datetime, hashlib, itertools, json, math, random, re, resource, subprocess, time, functools, collections
START=datetime.datetime.fromisoformat(os.environ.get('N1X995_START_UTC','2026-11-04T02:04:51+00:00'))
S981=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/leading_free_naming_981_20261103/generated')
ABC='abcdefghijklmnopqrstuvwxyz '
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i])for i in range(9)];OPEN=[24,24,24,5,9,5,20,20,20]
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in(4,6,7,8)and j in(4,6,7,8)else 5)for i in range(9)for j in range(i+1,9)]
TOPO=([0,1,2,3,4,5,6,7,8],2,[([0,1,2],24,[0,1,2]),([3,4,5,6,7,8],5,[3,5,([4,6,7,8],9,[4,([6,7,8],20,[6,7,8])])])])
GROUPS=[([0,1,2],[28,31,34]),([0,1,2],[64,67,70]),([3,4,5,6,7],[28,31,34,37,40]),([3,8],[65,73]),([5,8],[78,39])]
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def append(p,x):
 with Path(p).open('a')as f:f.write(canon(x)+'\n')
def flatten(x):return sum(x,[])
def split(x):return[list(x[o:o+n])for o,n in zip(OFF,L)]
def validate_framing(x):
 assert list(map(len,x))==L
 for i,j,f in TREE:assert x[i][:f]==x[j][:f]and x[i][f]!=x[j][f],(i,j,f)
def elapsed():return(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
def clock(stage,**kw):
 status=subprocess.check_output([str(Path.home()/'eyeloop/longjob_runner.sh'),'status'],text=True).strip()
 row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=elapsed(),conservative_machine_seconds=elapsed(),longjob=status,**kw)
 append(R/'CLOCK995.jsonl',row);print(canon(row),flush=True)
 assert elapsed()<14400 and elapsed()<12000,'TIME_OR_MACHINE_CAP'
 return row
def historical(p):
 tok=iter(Path(p).read_text().split());n,a,b,v=[int(next(tok))for _ in range(4)];cap=float(next(tok));limit,enum,oldflag,oldfault=[int(next(tok))for _ in range(4)]
 domains=[[int(next(tok))for _ in range(int(next(tok)))]for k in range(4)];q=[int(next(tok))for _ in range(n)];cipher=[];crib=[]
 for _ in range(b):
  length,known=int(next(tok)),int(next(tok));cipher.append([int(next(tok))for _ in range(length)]);crib.append([int(next(tok))for _ in range(known)])
 assert list(tok)==[]
 return dict(n=n,a=a,cipher=cipher,crib=crib,domains=domains,q=q,cap=cap,limit=limit,enum=enum)
def solve(name,cipher,crib,n=83,a=27,domains=None,q=None,cap=60,limit=100000,enum=0,variant=0,seed=0,profile=0,model='CL',backend='cpp'):
 assert elapsed()+cap+90<12000,'MACHINE_RESERVE'
 domains=domains if domains is not None else ([list(range(a))for _ in range(4)]if model=='CL'else[list(range(27)),list(range(27)),[0],[0]])
 q=q if q is not None else[-1]*n
 data=[n,a,len(cipher),cap,limit,enum,variant,seed,profile]
 for d in domains:data +=[len(d),*d]
 data+=q
 for c,p in zip(cipher,crib):data +=[len(c),len(p),*c,*p]
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');assert not ip.exists()and not op.exists(),name
 ip.write_text(' '.join(map(str,data))+'\n');before=resource.getrusage(resource.RUSAGE_CHILDREN);t=time.monotonic()
 args=[str(G/('baseline'if backend=='baseline'else'engine_r2'if variant>=10 else'engine')),str(G/'A4.actions')if model!='CL'else'-']if backend in['cpp','baseline']else[sys.executable,str(ROOT/'scripts/n1x995_cp.py'),model]
 if backend=='baseline':
  # The receipt retains the uniform995packet; only995administrative fields
  # are removed at the literal992baseline's input boundary.
  baseline_data=data[:6]+data[9:]
  with op.open('w')as fo:subprocess.run(args,input=' '.join(map(str,baseline_data)),text=True,stdout=fo,check=True,timeout=cap+30)
 else:
  with ip.open()as fi,op.open('w')as fo:subprocess.run(args,stdin=fi,stdout=fo,check=True,timeout=cap+30)
 wall=time.monotonic()-t;after=resource.getrusage(resource.RUSAGE_CHILDREN)
 rows=[json.loads(s)for s in op.read_text().splitlines()];s=rows[-1];assert s['type']=='summary'
 s.update(name=name,model=model,backend=backend,variant=variant,seed=seed,cap=cap,wall_seconds=wall,cpu_seconds=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime,input_sha256=sha(ip),output_sha256=sha(op))
 append(G/'CALLS995.jsonl',s);print(name,s['status'],s['keys'],round(wall,4),s.get('nodes'),flush=True)
 return rows[:-1],s
def dev(i):
 p=historical(S981/f'inputs/ladder2_{i}_plant.in');answer=read(S981/f'answers/ladder2_{i}.json');p['domains']=[[v]for v in answer['w']];return p
def seal(name,rows):write(R/name,dict(rows=[dict(name=x['name'],sha256=x['output_sha256'])for x in rows],utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
