"""Owned step981 paths, serial puzzle experiments, conservative no-sleep clocks."""
import os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/leading_free_naming_981_20261103'; G=R/'generated'
for n in ['tmp','cache','books','inputs','answers','outputs']:(G/n).mkdir(parents=True,exist_ok=True)
for n in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[n]='1'
for n in ['TMPDIR','TMP','TEMP']:os.environ[n]=str(G/'tmp')
os.environ.update(XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1');sys.dont_write_bytecode=True
import collections,datetime,hashlib,json,math,random,re,time,subprocess,itertools,functools,resource
START=datetime.datetime.fromisoformat('2026-11-03T18:02:53+00:00')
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
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def flatten(x):return sum(x,[])
def split(x):return[list(x[o:o+n])for o,n in zip(OFF,L)]
def pattern(x):
 d={};return[d.setdefault(a,len(d))for a in x]
def validate_framing(x):
 assert list(map(len,x))==L
 for i,j,f in TREE:assert x[i][:f]==x[j][:f]and x[i][f]!=x[j][f],(i,j,f)
def used():return sum(json.loads(s)['seconds']for s in(R/'MACHINE.jsonl').read_text().splitlines())if(R/'MACHINE.jsonl').exists()else 0
def charge(name,seconds,**kw):
 total=used()+seconds
 with(R/'MACHINE.jsonl').open('a')as f:f.write(canon(dict(name=name,seconds=seconds,total_seconds=total,**kw))+'\n')
 assert total<=12000,'200 machine-minute cap'
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds()
 status=subprocess.check_output(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],text=True).strip()
 row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,machine_seconds=used(),longjob=status,**kw)
 with(R/'CLOCK.jsonl').open('a')as f:f.write(canon(row)+'\n')
 print(canon(row),flush=True);assert elapsed<14400,'4h elapsed/awake cap';return row
def price(stage,calls,cap,budget,**kw):
 assert calls*cap<=budget,(stage,calls,cap,budget)
 row=dict(stage=stage,calls=calls,cap_seconds=cap,worst_machine_seconds=calls*cap,budget_seconds=budget,**kw)
 write(R/(stage+'_PRICE.json'),row);return row
def check_new(cap=0):
 elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
 assert elapsed<10800,'No new pilot/ladder cell after3h'
 assert elapsed+cap+120<14400 and used()+cap+120<12000
