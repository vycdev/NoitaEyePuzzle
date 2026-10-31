print('771_COMMON_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,os,json,hashlib,datetime,time,collections,itertools,statistics,math,copy,subprocess,select,ctypes as C
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[1];G=P/'generated';OLD=ROOT/'results/near_copy_source_20261031'
START=datetime.datetime.fromisoformat('2026-10-31T10:23:40+00:00');END=START.timestamp()+14400;STOP=END-1500
sys.path[:0]=[str(P),str(OLD)]
import common767 as O
# Scientific modules imported unchanged; only task-owned storage and environment adapters.
O.P=P;O.G=G;O.START=START;O.END=END;O.STOP=STOP
R,S,W,D=O.R,O.S,O.W,O.D
R.G=G;S.G=G;W.G=G
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='771000000')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
from audit767 import source_check,independent_plain
import numpy as np
from scipy.stats import beta,binom,spearmanr
L,OPEN,OFF=R.L,R.OPEN,R.OFF
canon,digest,load,stream=R.canon,R.digest,R.read,R.rows
sha=O.sha;clock=O.clock;trial=O.trial
def save(n,x,base=P):return O.save(n,x,base)
native=O.native;measured_old=O.measured;merged=O.merged;closures=O.closures;closures_slow=O.closures_slow;literal=O.literal;bfs=O.bfs;plainstats=O.plainstats
def merged(hh):
 # Task771 definition: positive overlap of end-exclusive intervals. Merely
 # touching windows are distinct. The unchanged767 contiguous-union helper is
 # retained in O for historical frontier/pilot descriptors and their receipts.
 by=collections.defaultdict(list)
 for h in hh:by[h['i'],h['j'],h['other_start']-h['start']].append((h['start'],h['start']+h['length']))
 out=[]
 for(i,j,d),vv in sorted(by.items()):
  unions=[]
  for a,b in sorted(vv):
   if unions and a<unions[-1][1]:unions[-1]=(unions[-1][0],max(unions[-1][1],b))
   else:unions.append((a,b))
  out.extend(dict(i=i,j=j,start=a,other_start=a+d,length=b-a,offset=d)for a,b in unions)
 return out
def measured(q):
 r=measured_old(q);r['n5']=r['component_sizes'].count(5);r['RUN5']=r['largest']<=5 and r['n5']>=12
 r['CM5F']=r['CM5']and r['RUN5'];r['NOBIN5F']=r['NOBIN5']and r['RUN5']
 _,hs,n=R.detect(q['S']);mm=merged(O.hslist(hs,n));r['windows_m']=len(mm);r['closures_m']=closures(mm)['total'];r['X']=r['passages']-r['windows_m']
 r['MF']=r['windows_m']>=12 and r['closures_m']>=7 and r['noncommuting']>=119 and r['triangle_agreements']>=25 and r['triangle_failures']==0
 r['CMm5']=r['MF']and all(v for k,v in r['gates'].items()if k not in R.FLOORS)and r['largest']<=5
 return r
class Node(O.Node):
 def __init__(self,worker=None):self.worker=worker or P/'worker771.cjs'
 def spawn(self):
  env=os.environ.copy()
  if self.worker==OLD/'worker767.cjs':env['EDIT_NAMESPACE']='759000000'
  self.log=(G/'node.log').open('a');self.p=subprocess.Popen(['node','--single-threaded','--v8-pool-size=1',str(self.worker)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,text=True,bufsize=1,env=env);self.started=time.monotonic();self.ready=False
def checkpoint(n,**kw):save('STAGE'+str(n)+'_CHECKPOINT.json',dict(clock=clock('stage'+str(n)+'_checkpoint'),**kw))
def repair(kind,message,**kw):
 r=load(P/'REPAIRS.json');r[kind].append(dict(message=message,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),**kw));save('REPAIRS.json',r)
def kernel_bucket(d):return str(d)if d<=8 else'9-12'if d<=12 else'13-16'if d<=16 else'17-24'if d<=24 else'25+'
def observations(q):
 pt,ct=q['pt'],q['S']
 for i,j,f in S.TREE:
  d=0;branch='same'if O.BLOCK[i]==O.BLOCK[j]else'cross'
  for t in range(f,min(L[i],L[j])):
   lag=t-f
   if 1<=lag<=64:
    b=0 if lag<=4 else 1 if lag<=8 else 2 if lag<=16 else 3 if lag<=32 else 4
    yield kernel_bucket(d),b,branch,pt[i][t]==pt[j][t],ct[i][t]==ct[j][t],i,j,t,d
   d+=pt[i][t]!=pt[j][t]
