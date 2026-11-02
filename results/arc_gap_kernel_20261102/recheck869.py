print('869_RECHECK_ENTRY',flush=True)
import sys,faulthandler;faulthandler.enable()
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common869 import *
from codec869 import *
from kernel869 import *
from source869 import generate
from decoder869 import decode
from metrics869 import measure
from recount869 import check
from fractions import Fraction
clock('stage5_recheck_before');lib=C.CDLL(str(G/'native869.dylib'));lib.brute869.argtypes=[C.c_int]*5+[C.POINTER(C.c_int)]*2;lib.brute869.restype=C.c_ulonglong;tests=[]
for N in [11,19,23]:
 for A in [2,3]:
  rng=random.Random(seed('exhaustive-v2',N,A));bank=list(range(0,2*A,2));X=set(bank);actions=[]
  for a in range(A):
   p=list(range(N))
   for sup in [bank,list(set(range(N))-X)]:
    v=rng.sample(sup,len(sup))
    for j in range(min(3,len(v)//2)):x,y=v[2*j:2*j+2];p[x],p[y]=p[y],p[x]
   actions.append([(v+1)%N for v in p])
  for d in ([0,1,3,5]if A==2 else [3]):
   for r in [0,1,2]:
    ps=probability(dict(actions=actions,read=bank,d=d,r=r))
    for gap in range(2,13 if A==2 else 7):
     hits=lib.brute869(N,A,d,r,gap,(C.c_int*A)(*bank),(C.c_int*(N*A))(*sum(actions,[])));exact=Fraction(hits,A**(gap+d+1));error=abs(float(exact)-ps[gap-1]);assert error<1e-13;tests.append(dict(N=N,A=A,d=d,r=r,gap=gap,tuples=A**(gap+d+1),hits=hits,probability=float(exact),absolute_error=error))
write(D/'KERNEL_FRESH_RECHECK.json',dict(status='PASS',tests=tests,tests_n=len(tests),max_absolute_error=max(t['absolute_error']for t in tests),seed_namespace='exhaustive-v2',scope='Fresh independent control keys after the inverse-action fix; exhaustive local iid words, separately written direct composition.'))
# Recount existing source-effect packets, not a new cohort or new source measurement.
rows=[];recounted=[];corners=[]
for i in range(64):
 s=generate(869100000+i,i);assert not s['reject_no24'];A=s['A'];j=(i//2)%4;k=make_key(seed('fixed-key',A,j),A);S=[encode(p,k)for p in s['pt']];assert[decode(c,k)for c in S]==s['pt'];r,H=measure(S);old=read(D/'SOURCE_EFFECT.json')['draws'][i];assert r['gap_counts']==old['natural'];rr=dict(index=i,language=s['language'],book=s['book'],**r);rows.append(rr)
 if i<16 or r['CMm5']:check(S,r,H);recounted.append(i)
 if r['CMm5']:corners.append(i)
(G/'source_calibration_rows.json').write_text(canon(rows)+'\n')
def pct(rs,f,target):
 v=[r[f]for r in rs];mid=(sum(x<target for x in v)+.5*sum(x==target for x in v))/len(v)if v else None;return dict(n=len(v),target=target,midrank=mid,two_sided_placement=2*min(mid,1-mid)if v else None,central95=np.quantile(v,[.025,.975]).tolist()if v else None)
z={}
for label,rs in [('all',rows),('CMm5',[r for r in rows if r['CMm5']])]:z[label]={f:pct(rs,f,t)for f,t in [('closures',69),('R',363)]}
write(D/'RECOUNT.json',dict(status='PASS',kernel_fresh_tests=len(tests),source_packets=64,recounted_indices=recounted,balanced_required_indices=list(range(16)),fresh_corner_indices=corners,uncapped_closures=all(r['closures_exact']and r['closures_m_exact']for r in rows),calibration_placements=z,scope='64 existing stage1 SB3L source packets, eight fixed keys. These diagnostic placements are not the skipped 2048-trial I_ARC/I_BANK cohort, and do not establish population misses. All16 balanced blocks plus every observed CMm5 corner are independently recounted.'))
checkpoint('stage5_recheck_complete',kernel_tests=len(tests),source_recounts=len(recounted),corners=len(corners))
