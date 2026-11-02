"""Independent map geometry and literal tie observer, no production graph import."""
from ref_common892 import *
def card(r,conf=True,rj=True,passage_floor=False):
 return bool(r['M']>=12 and r['largest']<=5 and len(r['bodies_in_no_class'])>=2 and (not conf or r['confinement']==1) and (not rj or 327<=r['R']<=399 and 100<=r['J']<=122) and (not passage_floor or r['passages']>=18))
def shape(windows):
 adj=collections.defaultdict(set);merged=[]
 for group in sorted({tuple(x[:3]) for x in windows}):
  intervals=sorted(x[3:] for x in windows if tuple(x[:3])==group)
  for s,t in intervals:
   if merged and merged[-1][:3]==group and s<merged[-1][4]:merged[-1]=(*group,merged[-1][3],max(t,merged[-1][4]))
   else:merged.append((*group,s,t))
 for a,b,d,s,t in windows:
  for x in range(s,t):
   p,q=OFF[a]+x,OFF[b]+x+d;adj[p].add(q);adj[q].add(p)
 seen=set();components=[]
 for p in sorted(adj):
  if p in seen:continue
  seen.add(p);todo=[p];component=[]
  while todo:
   q=todo.pop();component.append(q)
   for z in adj[q]-seen:seen.add(z);todo.append(z)
  components.append(component)
 bodies=lambda cc:{next(i for i in range(8,-1,-1) if x>=OFF[i]) for x in cc}
 used=set().union(*(bodies(cc) for cc in components)) if components else set()
 r=dict(R=sum(map(len,components)),J=len(components),M=len(merged),largest=max(map(len,components),default=0),confinement=sum(any(bodies(cc)<=set(g) for g in GROUPS) for cc in components)/len(components) if components else None,bodies_in_no_class=sorted(set(range(9))-used),passages=len(windows))
 return r
def tie_bins(pt,lag_error=0):
 out=[0]*5
 for i,j,f in TREE:
  for t in range(f+1,min(L[i],L[j],f+65)):
   lag=t-f+lag_error
   if pt[i][t]==pt[j][t] and 1<=lag<=64:out[0 if lag<=4 else 1 if lag<=8 else 2 if lag<=16 else 3 if lag<=32 else 4]+=1
 return out
def tie_bins_independent(pt):
 lags=[0]*64
 for a in range(8):
  for b in range(a+1,9):
   f=FORK[a,b]
   for d in range(1,65):
    if f+d<min(len(pt[a]),len(pt[b])):lags[d-1]+=int(pt[a][f+d]==pt[b][f+d])
 return [sum(lags[:4]),sum(lags[4:8]),sum(lags[8:16]),sum(lags[16:32]),sum(lags[32:])]
def decorate(r,pt=None):
 r.update(MAPW=card(r),NO_CONF=card(r,False),NO_RJ=card(r,True,False),CORE=card(r,False,False))
 if pt is not None:r['tie_bins']=tie_bins(pt)
 return r
