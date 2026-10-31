print('777_FAIR_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
from common777 import *
WINDOWS=[]
for h in K768.merge([dict(i=p['i'],j=p['j'],offset=p['offset'],start=p['start'],end=p['end'])for p in B772.PASSAGES]):WINDOWS.append((h['i'],h['j'],h['offset'],h['start'],h['end']))
EXCEPT=(7,8,-2,67,102);assert EXCEPT in WINDOWS
PLANS={};CONTEXT={}
def added(s):
 return [(OFF[i]+lo-k,OFF[j]+lo+d-k)for i,j,d,lo,hi in WINDOWS if(i,j,d,lo,hi)!=EXCEPT for k in range(1,s+1)if 0<=lo-k<L[i]and 0<=lo+d-k<L[j]]
@contextlib.contextmanager
def context(s):
 oldmap,oldplans=S.MAP,S.PLANS;S.MAP=list(B772.BASE_MAP)+added(s);S.PLANS=CONTEXT.setdefault(s,{})if s else B772.BASE_PLANS
 try:yield
 finally:S.MAP,S.PLANS=oldmap,oldplans
def plan(s):
 if s not in PLANS:
  with context(s):PLANS[s]=S.plan(2)
 return PLANS[s]
def closure_report(s):
 u=R.UF()
 for a,b in list(B772.BASE_MAP)+added(s):u.union(a,b)
 sizes=sorted(len(v)for v in u.components()if len(v)>1);runs=[]
 for i,n in enumerate(L):
  start=0
  for t in range(1,n+1):
   if t==n or u.root(OFF[i]+t)!=u.root(OFF[i]+start):
    if t-start>=2:runs.append(dict(body=i,start=start,end=t,length=t-start))
    start=t
 p=plan(s)
 return dict(s=s,forced_windows=[dict(i=i,j=j,offset=d,start=lo-(s if(i,j,d,lo,hi)!=EXCEPT else 0),end=hi)for i,j,d,lo,hi in WINDOWS],except_window=EXCEPT,literal_copy_sizes=sizes,literal_copy_histogram=dict(collections.Counter(sizes)),largest_forced_copy=max(sizes,default=1),same_letter_runs=runs,site_closure_largest=max(map(len,p['groups'])),site_closure_histogram=p['class_histogram'],site_tie_bins=F.bins_from_ids(p['ids']),restriction_scope='class<=7 on forced passage/lead-in copy closure; unchanged w2 return-site closure is separately printed and retained by the explicit s0 rule',status='NOT_BUILT'if max(sizes,default=1)>7 else'PASS')
def source(t,i,s):
 with context(s):q=B.make_source(t,i,'W2')
 for a,b in added(s):assert sum(q['pt'],[])[a]==sum(q['pt'],[])[b]
 # Mandatory whole-body post-fork check, beyond the sampler local clauses.
 for a,b,f in S.TREE:
  for at in range(f+1,min(L[a],L[b])-23):
   if q['pt'][a][at:at+24]==q['pt'][b][at:at+24]:return None,dict(reason='same_clock_24',i=a,j=b,start=at)
 q.update(settling=s,fair_plan_hash=digest(plan(s)))
 return q,None
def skeleton(s):
 wins=[]
 for i,j,d,lo,hi in WINDOWS:
  start=lo+s if(i,j,d,lo,hi)==EXCEPT else lo
  if hi-start>=24:wins.append((i,j,d,start,hi))
 u=R.UF()
 for i,j,d,lo,hi in wins:
  for t in range(lo,hi):u.union(OFF[i]+t,OFF[j]+t+d)
 ss=[len(v)for v in u.components()if len(v)>1]
 return dict(R=sum(ss),J=len(ss),M=len(wins),largest=max(ss,default=1),closures_m=V772.cycles(wins),scope='guaranteed settled equality skeleton only; richness and preceding-clock filters can discard it; accidental passages can add to it')
