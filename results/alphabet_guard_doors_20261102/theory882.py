from study882 import *
from laws882 import ints

from kernel882 import at,expected_counts,bank_counts
import numpy as np
from scipy.stats import norm
LIB2=C.CDLL(str(G/'search882.dylib'));LIB2.brute882.argtypes=[C.c_int]*6+[C.c_void_p]*3+[C.c_int,C.c_void_p];LIB2.finite882.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_void_p]
SETTINGS=[(0,3),(1,3),(2,3),(1,1),(2,2)]
def brute(k,t,g,guard):
 z=(C.c_double*4)();LIB2.brute882(len(k['S']),len(k['read']),k['d'],k['window'],t,g,ints(k['read']),ints(sum(k['actions'],[])),ints(k['S']),guard,z);return list(z)
def run():
 checkpoint('theory_before');tic=time.monotonic();tiny=[];rng=random.Random(882030000);err=0.;fail=[];guardchanges=[]
 for N,A in [(5,2),(7,2),(7,3)]:
  for route in ['W','K']:
   for i in range(8):
    rd=[0,2]if N==5 else [0,2,4][:A];S=[(p+1)%N for p in range(N)];acts=[]
    for a in range(A):
     while True:
      U=list(range(N));rng.shuffle(U)
      if (not any(U[p]in rd for p in rd))if route=='W'else(not any(U[p]==rd[a]for p in rd)):break
     acts.append(U)
    for d,w in SETTINGS:
     k=dict(S=S,read=rd,actions=acts,d=d,window=w)
     for t in sorted(set([0,d,max(d,w)+1])):
      for g in [1,2,3]:
       q=brute(k,t,g,0);ex=at(k,t,g);e=abs(ex-q[0]);err=max(err,e);assert e<1e-12,(k,t,g,ex,q)
       direct=brute(k,t,g,1);stationary=bank_counts(k,3)[g-1]
       if w>d and t>max(d,w):assert abs(ex-stationary)<1e-12
       if route=='K'and abs(direct[0]-ex)>1e-8:guardchanges.append(dict(N=N,A=A,d=d,w=w,t=t,g=g,raw=ex,guarded=direct[0],selected_at_next=direct[1],raw_duplicate_at_next=q[2]))
       tiny.append(dict(N=N,A=A,route=route,d=d,w=w,t=t,g=g,error=e,raw=ex,guarded=direct[0]))
     # Finite 9x8-body bound, every startup counted by exact DP.
     c=expected_counts(k,3,[8]*9);rhs=9*5*(4*A-N)/A**2
     if route=='W'and w>d and 2*c[1]+c[2]<rhs-1e-10:fail.append(dict(scope='tiny finite',N=N,A=A,d=d,w=w,lhs=2*c[1]+c[2],rhs=rhs))
 binary=[]
 for x in itertools.product([0,1],repeat=4):
  pair=sum(x[i]*x[j]for i in range(4)for j in range(i+1,4));assert pair>=sum(x)-1;binary.append(dict(x=x,pairs=pair,rhs=sum(x)-1))
 write(G/'tiny_theory.json',tiny);write(D/'TINY_THEORY.json',dict(checks=len(tiny),max_error=err,finite_failures=fail,guard_changes=len(guardchanges),examples=guardchanges[:12],bonferroni_truth_table=binary))
 checkpoint('theory_tiny_complete',checks=len(tiny),seconds=time.monotonic()-tic)
 jobs=[dict(trial=882031000+i,index=i,A=27 if i%2==0 else 30)for i in range(64)];bb=keybatch(jobs,G/'theory_bases');rows=[];kernelerrors=[];gen=np.random.default_rng(882032000)
 for base in bb:
  for route in ['W','K']:
   tk=tape(base,1,route);assert not tk.get('not_built')
   for d,w in SETTINGS:
    k=configure(tk,d,w);ex=expected_counts(k,3);bc=bank_counts(k,3);rhs=1000*(4*base['A']-83)/base['A']**2;lhs=float(2*ex[1]+ex[2]);guard=[];obs=[];sel=[]
    for rep in range(64):
     pt=gen.integers(0,base['A'],1027).tolist();ct=[];gg=ss=0
     for o,n in zip(OFF,L):
      z,g,s=encode(k,pt[o:o+n]);ct.append(z);gg+=g;ss+=s
     if rep==0:
      for o,b in zip(OFF,ct):assert decode(b,k)[0]==pt[o:o+len(b)]
     obs.append(RC.recount_gaps(ct)[:2]);guard.append(gg);sel.append(ss)
    if route=='W'and w>d and lhs<rhs-1e-10:fail.append(dict(scope='full',trial=base['trial'],A=base['A'],d=d,w=w,lhs=lhs,rhs=rhs))
    if d==0:
     z=(C.c_double*4)();LIB2.finite882(ints(k['read']),base['A'],ints(sum(k['actions'],[])),4,z);e=max(abs(np.array(z)[:3]-ex));assert e<1e-11;kernelerrors.append(e)
    rows.append(dict(trial=base['trial'],A=base['A'],route=route,d=d,w=w,expected=ex.tolist(),bank_stationary=bc.tolist(),lhs=lhs,rhs=rhs,observed_mean=np.mean(obs,axis=0).tolist(),observed_se=(np.std(obs,axis=0,ddof=1)/8).tolist(),guards=np.mean(guard),selected_guards=np.mean(sel),raw_bank_G1=ex[0]))
  print('THEORY',base['trial'],round(time.monotonic()-tic,1),flush=True)
  assert time.monotonic()-tic<1800
 write(G/'full_theory.json',rows)
 groups={}
 for A in [27,30]:
  for route in ['W','K']:
   for d,w in SETTINGS:
    v=[r for r in rows if(r['A'],r['route'],r['d'],r['w'])==(A,route,d,w)];groups[f'A{A}_{route}_G{d}{w}']=dict(keys=len(v),expected=np.mean([r['expected']for r in v],axis=0).tolist(),observed=np.mean([r['observed_mean']for r in v],axis=0).tolist(),guards=float(np.mean([r['guards']for r in v])),selected_guards=float(np.mean([r['selected_guards']for r in v])),raw_bank_G1=float(np.mean([r['raw_bank_G1']for r in v])),minimum_bound_slack=min(r['lhs']-r['rhs']for r in v))
 label='BOUND_FAILS'if fail else'BOUND_EXTENDS';write(D/'THEORY.json',dict(label=label,failures=fail,groups=groups,kernel_max_error=max(kernelerrors),selected_guards_equal_G1=False,guard_kernel='Guard redirects collision read to spare. The raw bank-return chain and selected guards differ because redirection changes the previous emitted face and later return events. Bonferroni is valid for unredirected bank chain; it is not an equality between raw G1 and selected guards.',scope='Bound label tests W w>d; exact finite unredirected iid expectations plus real encoder comparisons. K guard changes measured separately.'))
 checkpoint('theory_complete',label=label,seconds=time.monotonic()-tic)
if __name__=='__main__':run()
