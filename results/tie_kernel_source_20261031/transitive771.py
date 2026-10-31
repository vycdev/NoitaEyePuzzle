print('771_TRANSITIVE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from kernel771 import *
def make(h,period,phase):
 fs=[2,5,9,20,24];pt=[[None]*n for n in L]
 for t in range(max(L)):
  groups=[{i}for i,n in enumerate(L)if t<n]
  def merge_where(test):
   nonlocal groups
   changed=True
   while changed:
    changed=False
    for a in range(len(groups)):
     for b in range(a+1,len(groups)):
      if test(groups[a],groups[b]):groups[a]|=groups[b];groups.pop(b);changed=True;break
     if changed:break
  merge_where(lambda a,b:any(t<S.FORK[min(i,j),max(i,j)]for i in a for j in b))
  if(t+phase)%period:
   merge_where(lambda a,b:all(t>S.FORK[min(i,j),max(i,j)]+h[fs.index(S.FORK[min(i,j),max(i,j)])]for i in a for j in b))
  for z,g in enumerate(groups):
   for i in g:pt[i][t]=1000*t+z
 for i,j,f in S.TREE:
  assert pt[i][:f]==pt[j][:f]and pt[i][f]!=pt[j][f]
  run=0
  for t in range(f+1,min(L[i],L[j])):
   run=run+1 if pt[i][t]==pt[j][t]else 0;assert run<24
 return pt
def run():
 clock('capacity_transitive_before');start=time.monotonic();lib=C.CDLL(str(G/'transitive771.dylib'));lib.transitive771.argtypes=[C.c_void_p]*3+[C.c_int]+[C.c_void_p]*3;data=load(P/'KERNEL_TABLES.json')['groups'];out={}
 save('CAPACITY_TRANSITIVE_FREEZE.json',dict(role='LATE_DESCRIPTIVE',source_dials_unchanged=True,range='h independently0..6 at the five public forks2,5,9,20,24; separator period24, everyphase0..23; lexicographic first maximal late expectation',patterns_per_machine=7**5*24,purpose='Complete the requested arithmetic feasible-pattern capacity stage; not a cipher cohort, source frontier, new machine or new key law.'))
 for m in ['K0','R_6_3','TWIN41']:
  key='763/'+m+'/ALL'if m!='TWIN41'else'766/TWIN41/W2';rates=data[key]['pooled'];r=np.array([rates['tied'][d]['rate']if rates['tied'][d]['rate']is not None else 1/83 for d in BKT]);u=np.array([rates['unequal'][d]['rate']if rates['unequal'][d]['rate']is not None else 1/83 for d in BKT]);v=np.zeros(36);spec=np.zeros(21,np.int32);counts=np.zeros(3,np.int64)
  lib.transitive771(r.ctypes.data,u.ctypes.data,R.ints(sum([list(x)for x in S.TREE],[])),6,v.ctypes.data,spec.ctypes.data,counts.ctypes.data);res=[]
  for z in range(3):
   if spec[7*z]<0:res.append(None);continue
   h=spec[7*z:7*z+5].tolist();period,phase=map(int,spec[7*z+5:7*z+7]);pt=make(h,period,phase);p=prediction(pt,rates);assert max(abs(p['bins'][b]-v[12*z+b])for b in range(4))<1e-8
   res.append(dict(h_by_fork=dict(zip([2,5,9,20,24],h)),period=period,phase=phase,bins=p['bins'][:4],variance=p['variance'][:4],ties=int(v[12*z+8]),differing_letters=int(v[12*z+9]),pattern_hash=digest(pt),independent_python_recount=True))
  out[m]=dict(tested=int(counts[0]),eligible=int(counts[1]),target_band=int(counts[2]),best_bin4=res[0],fewest_ties_target_band=res[1],fewest_differences_target_band=res[2]);clock('capacity_transitive_progress',machine=m,elapsed=time.monotonic()-start)
 c=load(P/'CAPACITY.json');c['transitive_extension']=out
 for m in ['K0','R_6_3']:
  p=out[m]['best_bin4'];previous=c['machines'][m]['best_transitive']
  if p and p['bins'][3]>previous['bins'][3]:c['machines'][m]['best_transitive']=p
 def reach(m):return c['machines'][m]['best_transitive']['bins'][3]>=32
 def far(m):
  p=c['machines'][m]['best_transitive'];sd=max(math.sqrt(p['variance'][3]),c['machines'][m]['empirical_holdout_SD']);return p['bins'][3]+2*sd<32
 c['label']='CAP_BOTH'if reach('K0')and reach('R_6_3')else'CAP_SPLIT'if reach('K0')and far('R_6_3')or reach('R_6_3')and far('K0')else'CAP_NEITHER';c['late_descriptive_extension']=True;c['point_reach']={m:reach(m)for m in ['K0','R_6_3']};c['hidden_text']={m:('The arithmetic admits sufficient late ties only by keeping cumulative differences low; it does not require quotations.'if reach(m)else'This feasible-pattern menu misses the late target; the DP relaxation and kernel uncertainty prevent a source exclusion.')for m in ['K0','R_6_3']};save('CAPACITY.json',c);save('CAPACITY_TRANSITIVE.json',dict(status='LATE_DESCRIPTIVE',label=c['label'],machines=out,seconds=time.monotonic()-start,scope='Finite exhaustive public-tree partition family; independent-pair upper bound remains separate; zero verdict weight.'));clock('capacity_transitive_checkpoint',seconds=time.monotonic()-start)
