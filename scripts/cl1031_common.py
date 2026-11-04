import sys;sys.dont_write_bytecode=True
"""Step 1031 task-owned puzzle IO and physical checks; serial numerical calls."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/cl_ladder_1031_20261104';G=R/'generated'
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import json,hashlib,datetime,time,subprocess,random,itertools,re,math,types
START=datetime.datetime.fromisoformat('2026-11-04T22:02:18+00:00')
L1=Path('/Users/vycdev/code/NoitaEyePuzzle');L3=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')
OLD=ROOT/'results/cl_language_1027_20261104';OG=OLD/'generated'
H981=ROOT/'results/leading_free_naming_981_20261103/generated';H992=L1/'results/cl_fn_redteam_992_20261104/generated'
H13=L3/'results/language_naming_1013_20261104';H19=L3/'results/hybrid_naming_1019_20261104'
SHAPE=[24,24,24,5,9,5,20,20,20];ALPH='abcdefghijklmnopqrstuvwxyz '
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):return dict(path=str(p),sha256=sha(p),bytes=Path(p).stat().st_size)
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();x=dict(stage=stage,utc=now.isoformat(),machine_minutes=2*elapsed/60,awake_minutes=elapsed/60,**kw)
 with (R/'CLOCK1031.jsonl').open('a')as f:f.write(json.dumps(x)+'\n')
 print(json.dumps(x),flush=True);assert 2*elapsed<(240 if stage.startswith('closeout') else 220)*60;return x
# Load only pure definitions from the independent physical implementation.
code=(ROOT/'scripts/clrt992_common.py').read_text();ns={};exec(code[code.index('def physical_actions('):],dict(itertools=itertools),ns)
physical_actions=ns['physical_actions'];ns['encrypt'].__globals__.update(ns);ns['decode'].__globals__.update(ns)
encrypt=ns['encrypt'];decode=ns['decode']
def historical(p):
 t=iter(Path(p).read_text().split());n,a,b,base=[int(next(t))for _ in range(4)];cap=float(next(t));limit,mode,fault,skip=[int(next(t))for _ in range(4)]
 dom=[[int(next(t))for _ in range(int(next(t)))]for _ in range(4)];q=[int(next(t))for _ in range(n)];ct=[];cr=[]
 for _ in range(b):
  length,known=int(next(t)),int(next(t));ct.append([int(next(t))for _ in range(length)]);cr.append([int(next(t))for _ in range(known)])
 assert not list(t);return dict(n=n,a=a,base=base,cap=cap,limit=limit,mode=mode,fault=fault,skip=skip,dom=dom,q=q,ct=ct,cr=cr)
def encode(p):
 d=[p['n'],p['a'],len(p['ct']),p['base'],p['cap'],p['limit'],p['mode'],p.get('fault',0),p.get('skip',-1)]
 for v in p['dom']:d += [len(v),*v]
 d+=p['q']
 for c,r in zip(p['ct'],p['cr']):d += [len(c),len(r),*c,*r]
 return ' '.join(map(str,d))+'\n'
def solve(name,p,arm=1,model=True,engine='engine',trace=False):
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');ip.write_text(encode(p))
 args=[str(H981/'engine')if engine=='original'else str(G/engine)]
 if engine=='engine':args += [str(arm),str(H13/f'generated/models/A{p["a"]}_order5.bin')if model else '-']
 if trace:args+=['trace']
 began=time.monotonic()
 with ip.open()as fi,op.open('w')as fo:subprocess.run(args,stdin=fi,stdout=fo,check=True,timeout=p['cap']+30)
 rows=[json.loads(v)for v in op.read_text().splitlines()];s=rows[-1];s.update(name=name,arm=arm,input=pin(ip),output=pin(op),wall_seconds=time.monotonic()-began)
 with (G/'CALLS1031.jsonl').open('a')as f:f.write(json.dumps(s)+'\n')
 return rows[:-1],s
def keyset(rows):return {(tuple(x['w']),tuple(x['q']),tuple(map(tuple,x['text'])))for x in rows}
def default(ct,cr,cap=300):return dict(n=83,a=27,base=27,cap=cap,limit=1,mode=0,fault=0,skip=-1,dom=[list(range(27))for _ in range(4)],q=[-1]*83,ct=ct,cr=cr)
