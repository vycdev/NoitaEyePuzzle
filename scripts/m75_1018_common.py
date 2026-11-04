"""Marathon75: task-owned puzzle data and serial conservative budgets."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/marathon75_1018_20261104';G=R/'generated'
for name in ['tmp','cache','inputs','outputs','tables','answers','books']:
    (G/name).mkdir(parents=True,exist_ok=True)
for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:
    os.environ[name]='1'
for name in ['TMPDIR','TMP','TEMP']:os.environ[name]=str(G/'tmp')
os.environ.update(PYTHONDONTWRITEBYTECODE='1',XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
import json,hashlib,datetime,time,subprocess,random,itertools,functools,math,re,collections,unicodedata,shutil
START=datetime.datetime.fromisoformat('2026-11-04T15:32:28+00:00')
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i])for i in range(9)]
OPEN=[24,24,24,5,9,5,20,20,20]
ABC={27:'abcdefghijklmnopqrstuvwxyz ',30:'abcdefghijklmnopqrstuvwxyzäöå '};ALPH=ABC
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in(4,6,7,8)and j in(4,6,7,8)else 5)for i in range(9)for j in range(i+1,9)]
TOPO=([0,1,2,3,4,5,6,7,8],2,[([0,1,2],24,[0,1,2]),([3,4,5,6,7,8],5,[3,5,([4,6,7,8],9,[4,([6,7,8],20,[6,7,8])])])])
GROUPS=[([0,1,2],[28,31,34]),([0,1,2],[64,67,70]),([3,4,5,6,7],[28,31,34,37,40]),([3,8],[65,73]),([5,8],[78,39])]
PAIRS=[(b,s,bs[j],ss[j],34)for bs,ss in GROUPS for i,(b,s)in enumerate(zip(bs,ss))for j in range(i+1,len(bs))]
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def append(p,x):
    with Path(p).open('a')as f:f.write(canon(x)+'\n')
def elapsed():return(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
def overlap():
    p=R/'MACHINE_OVERLAP1018.jsonl'
    return sum(json.loads(s)['overlap_seconds']for s in p.read_text().splitlines())if p.exists()else 0
def machine():return elapsed()+120+overlap()
def clock(stage,**kw):
    row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=elapsed(),conservative_machine_seconds=machine(),workers=kw.pop('workers',1),**kw)
    append(R/'CLOCK1018.jsonl',row);print(canon(row),flush=True);return row
def check(cap=0,deadline=12000):
    assert elapsed()+cap+120<deadline,'Stage/research budget reached; 20 minutes reserved inside220 machine minutes'
    assert machine()+cap<12000,'200 conservative machine minute research ceiling'
def pattern(x):
    d={};return[d.setdefault(a,len(d))for a in x]
def flatten(x):return sum(x,[])
def split(x):return[list(x[o:o+n])for o,n in zip(OFF,L)]
def validate_framing(x):
    assert list(map(len,x))==L
    for i,j,f in TREE:assert x[i][:f]==x[j][:f]and x[i][f]!=x[j][f],(i,j,f)
