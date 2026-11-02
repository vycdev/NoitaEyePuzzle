print('869_STAGE1_ENTRY',flush=True)
import sys,faulthandler;faulthandler.enable()
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common869 import *
from codec869 import *
from kernel869 import *
from source869 import generate,books,BOOKPATH
from decoder869 import decode
from fractions import Fraction

def run():
 clock('stage1_before');start=time.monotonic();lib=C.CDLL(str(G/'native869.dylib'))
 lib.brute869.argtypes=[C.c_int]*5+[C.POINTER(C.c_int)]*2;lib.brute869.restype=C.c_ulonglong
 tests=[];err=0.
 for N in [11,19,23]:
  for A in [2,3]:
   rng=random.Random(seed('exhaustive',N,A));bank=list(range(0,2*A,2));X=set(bank);actions=[]
   for a in range(A):
    p=list(range(N))
    for sup in [bank,list(set(range(N))-X)]:
     v=rng.sample(sup,len(sup))
     for j in range(min(3,len(v)//2)):x,y=v[2*j:2*j+2];p[x],p[y]=p[y],p[x]
    actions.append([(v+1)%N for v in p])
   for d in ([0,1,3,5]if A==2 else [3]):
    for r in [0,1,2]:
     k=dict(actions=actions,read=bank,d=d,r=r);ps=probability(k)
     for gap in range(2,13 if A==2 else 7):
      hits=lib.brute869(N,A,d,r,gap,(C.c_int*A)(*bank),(C.c_int*(N*A))(*sum(actions,[])))
      exact=Fraction(hits,A**(gap+d+1));e=abs(float(exact)-ps[gap-1]);err=max(err,e);assert e<1e-13,(N,A,d,r,gap,exact,ps[gap-1]);tests.append(dict(N=N,A=A,d=d,r=r,gap=gap,tuples=A**(gap+d+1),hits=hits,probability=float(exact),absolute_error=e))
 write(D/'KERNEL_EXHAUSTIVE.json',dict(status='PASS',tests=tests,max_absolute_error=err,tests_n=len(tests)))
 checkpoint('stage1_exhaustive_complete',tests=len(tests),max_absolute_error=err)
 # Fixed sample of eight keys, four per language; sixty-four held-out SB3L packets.
 keys={};pred={};natural=[];iid=[];stationary=[];predstation=[];delta=[];draws=[]
 for i in range(64):
  s=generate(869100000+i,i);assert not s['reject_no24'];A=s['A'];j=(i//2)%4;tag=(A,j)
  if tag not in keys:keys[tag]=make_key(seed('fixed-key',A,j),A);pred[tag]=probability(keys[tag])[1:]*np.asarray(OPP)
  k=keys[tag];ct=[encode(p,k)for p in s['pt']];assert[decode(c,k)for c in ct]==s['pt']
  ng=np.array([sum(b[t]==b[t+g]for b in ct for t in range(len(b)-g))for g in range(2,13)])
  rng=random.Random(seed('iid-source',i));pt=[[rng.randrange(A)for _ in range(n)]for n in L];ci=[encode(p,k)for p in pt]
  ig=np.array([sum(b[t]==b[t+g]for b in ci for t in range(len(b)-g))for g in range(2,13)])
  ns=np.array([sum(b[t]==b[t+g]for b in ct for t in range(k['d'],len(b)-g))for g in range(2,13)])
  natural.append(ng);iid.append(ig);stationary.append(ns);predstation.append(pred[tag]*np.array([v-9*k['d']for v in OPP])/OPP);delta.append(ng-ig);draws.append(dict(trial=s['trial'],book=s['book'],language=s['language'],fixed_key=j,natural=ng.tolist(),iid=ig.tolist(),stationary_natural=ns.tolist(),iid_stationary_prediction=predstation[-1].tolist()))
  if i%16==15:clock('stage1_source_progress',n=i+1)
 old=read(ROOT/'results/marathon50_20261102/REFERENCE_I_ARC.json')['mean_gaps'];N=np.asarray(natural);I=np.asarray(iid);P=np.mean(list(pred.values()),axis=0)
 out=dict(n=64,keys=len(keys),draws=draws,mean_natural=N.mean(axis=0).tolist(),mean_iid=I.mean(axis=0).tolist(),mean_iid_kernel=P.tolist(),natural_minus_iid=(N-I).mean(axis=0).tolist(),paired_standard_error=((N-I).std(axis=0,ddof=1)/8).tolist(),historical787=old,natural_minus_historical=(N.mean(axis=0)-old).tolist(),stationary_source_minus_kernel=(np.mean(stationary,axis=0)-np.mean(predstation,axis=0)).tolist(),scope='Source correlations are measured once on fresh SB3L with books rotated, eight fixed keys. Kernel is stationary; first d initial clocks are separately identified. Historical means are natural-source observations, not iid identities.',books=dict(path=str(BOOKPATH),sha256=sha(BOOKPATH)))
 write(D/'SOURCE_EFFECT.json',out);checkpoint('stage1_complete',seconds=time.monotonic()-start,status='PASS',kernel='exact finite-state recurrence, floating evaluation')
if __name__=='__main__':run()
