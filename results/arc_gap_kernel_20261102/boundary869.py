print('869_BOUNDARY_ENTRY',flush=True)
import sys,faulthandler;faulthandler.enable()
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common869 import *
from codec869 import *
from kernel869 import *
from fractions import Fraction
clock('stage2_boundary_before');lib=C.CDLL(str(G/'native869_finite.dylib'));PI=C.POINTER(C.c_int);PD=C.POINTER(C.c_double);lib.brute_start869.argtypes=[C.c_int]*6+[PI,PI];lib.brute_start869.restype=C.c_ulonglong;lib.finite234869.argtypes=[PI,C.c_int,PI,PD];tests=[]
for N in [11,19,23]:
 for A in [2,3]:
  rng=random.Random(seed('boundary-fresh',N,A));bank=list(range(0,2*A,2));X=set(bank);actions=[]
  for a in range(A):
   p=list(range(N))
   for sup in [bank,list(set(range(N))-X)]:
    v=rng.sample(sup,len(sup))
    for j in range(min(3,len(v)//2)):x,y=v[2*j:2*j+2];p[x],p[y]=p[y],p[x]
   actions.append([(v+1)%N for v in p])
  for d in ([1,2,3,5]if A==2 else[3]):
   for r in [0,1,2]:
    k=dict(read=bank,actions=actions,S=[(p+1)%N for p in range(N)],d=d,r=r)
    for t in range(d):
     ps=start_probability(k,t)
     for g in range(2,13 if A==2 else 7):
      hits=lib.brute_start869(N,A,d,r,g,t,(C.c_int*A)(*bank),(C.c_int*(N*A))(*sum(actions,[])));p=Fraction(hits,A**(t+g+1));error=abs(float(p)-ps[g-1]);assert error<1e-13,(N,A,d,r,t,g,p,ps[g-1]);tests.append(dict(N=N,A=A,d=d,r=r,t=t,g=g,tuples=A**(t+g+1),error=error))
full=[];bounds=[]
for i in range(32):
 A=27 if i%2==0 else 30;k=make_key(seed('finite-mass-validation',i),A);v=(C.c_double*3)();lib.finite234869((C.c_int*A)(*k['read']),A,(C.c_int*(83*A))(*sum(k['actions'],[])),v);ps=expected_counts(k,4)[1:];error=float(np.max(np.abs(np.array(v)-ps)));assert error<1e-11;full.append(error)
 for d in [3,4,6,8]:
  k['d']=d;p=expected_counts(k,3);lo=1000*(4*A-83)/(A*A);slack=2*p[1]+p[2]-lo;assert slack>=-1e-10;bounds.append(slack)
old=read(D/'SOURCE_EFFECT.json');pp=[]
for A in [27,30]:
 for j in range(4):pp.append(expected_counts(make_key(seed('fixed-key',A,j),A))[1:])
write(D/'SOURCE_FINITE_CORRECTION.json',dict(source_draws_changed=0,mean_exact_full_reset_counts=np.mean(pp,axis=0).tolist(),old_stationary_count_proxy=old['mean_iid_kernel'],mean_SB3L=old['mean_natural'],SB3L_minus_full_reset_kernel=(np.array(old['mean_natural'])-np.mean(pp,axis=0)).tolist(),scope='Same eight fixed keys and same64 source draws. Only expected-count arithmetic is corrected for startup; no second source experiment.'))
write(D/'BOUNDARY_CONTROLS.json',dict(status='PASS',exhaustive_tests=len(tests),max_error=max(t['error']for t in tests),tests=tests,native_fullsize_checks=32,native_max_error=max(full),finite_bound_checks=len(bounds),minimum_slack=min(bounds),proof='At each four-clock window in the nonhomogeneous uniform card-location chain, h2(t)+h2(t+1)+h3(t)>=4A-N. Every initial S and later mean inverse-action transition is doubly stochastic and maps X outside X. Sum over L-3 windows in each body; the two endpoint h2 terms are nonnegative. For FIFO d>=3 the reader-independence identity holds at gaps2/3 even during empty-FIFO startup. Thus 2 E[G2]+E[G3]>=sum_b(L_b-3)(4A-N)/A^2=1000(4A-83)/A^2.',finite_lower_combination={str(A):1000*(4*A-83)/(A*A)for A in[27,30]},target_upper_combination=31,scope='Exact finite-reset-message iid bound; any FIFO d>=3, arbitrary lawful bank/support/reader rotation. Does not cover correlated SB3L or d0..2.'))
checkpoint('stage2_boundary_complete',tests=len(tests),fullsize=32)
