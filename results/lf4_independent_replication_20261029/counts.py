"""Two independent exact post-first-mismatch counters, synthetic arrays only."""
from itertools import combinations
from collections import Counter
from fractions import Fraction
import math

def measure(S):
 hits=[0]*64; opp=[0]*64; runs=Counter(); templates=eligible=0
 for a,b in combinations(S,2):
  end=min(len(a),len(b)); d=next((t for t in range(end) if a[t]!=b[t]),end)
  if not 0<d<end:continue
  word=[]
  for lag in range(1,min(64,end-d-1)+1):
   v=int(a[d+lag]==b[d+lag]); hits[lag-1]+=v;opp[lag-1]+=1;word.append(v)
  start=0
  for i in range(len(word)+1):
   if i==len(word) or not word[i]:
    if i>start:runs[i-start]+=1
    start=i+1
  if d==24 and end>=49:
   eligible+=1
   templates+=int([int(a[t]==b[t]) for t in range(24,49)]==[0]*4+[1]*4+[0]*4+[1]*13)
 total=sum(hits[:32]); early=sum(hits[:8]); denominator=sum(hits)
 c=[sum(hits[x:y]) for x,y in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
 o=[sum(opp[x:y]) for x,y in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
 marg=[None]*4
 if total and all(o[:4]):
  xs=[2.5,6.5,12.5,24.5]; ys=[math.log((v+.5)/w) for v,w in zip(c[:4],o[:4])]; W=sum(o[:4]);xm=sum(x*w for x,w in zip(xs,o))/W;ym=sum(y*w for y,w in zip(ys,o))/W
  slope=sum(w*(x-xm)*(y-ym) for x,y,w in zip(xs,ys,o))/sum(w*(x-xm)**2 for x,w in zip(xs,o))
  plateau=sum(c[1:4])/sum(o[1:4]);near=sum(c[1:3])/sum(o[1:3]);flat=(c[3]/o[3])/near if near else None;er=(c[0]/o[0])/plateau if plateau else None
  ratio=er/flat if er is not None and flat else ("+inf" if er and flat==0 else None)
  marg=[c[0]/total,c[3]/total,slope,ratio]
 return {'lag_counts':hits,'opportunities':opp,'S2':total,'E8':[early,total] if total else None,'marginals155':marg,'run_histogram':dict(sorted(runs.items())),'Lmax':max(runs,default=0),'N4':sum(n for k,n in runs.items() if k>=4),'N8':sum(n for k,n in runs.items() if k>=8),'RF':sum(k*n for k,n in runs.items() if k>=2)/denominator if denominator else None,'run13':sum(n for k,n in runs.items() if k>=13),'templates':templates,'eligibility':eligible}

def recount(S):
 H=[0]*64;O=[0]*64; runs=Counter(); elig=tem=0
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j];end=min(len(a),len(b));d=0
   while d<end and a[d]==b[d]:d+=1
   if d==0 or d==end:continue
   active=0
   for k in range(1,65):
    if d+k<end:
     O[k-1]+=1
     if a[d+k]==b[d+k]:H[k-1]+=1;active+=1;continue
    if active:runs[active]+=1;active=0
   if active:runs[active]+=1
   if d==24 and end>=49:
    elig+=1
    tem+=int(all((a[t]==b[t])==(t<24 or 28<=t<32 or 36<=t<49) for t in range(49)))
 return H,O,dict(sorted(runs.items())),elig,tem

def check(S):
 x=measure(S);h,o,r,e,t=recount(S)
 assert (x['lag_counts'],x['opportunities'],x['run_histogram'],x['eligibility'],x['templates'])==(h,o,r,e,t)
 return x

def test():
 def pair(bits):return [[0]+[1]*len(bits),[0]+[2 if x==0 else 1 for x in bits]]
 z=check(pair([0]*64));assert z['E8'] is None and z['RF'] is None
 bits=[0]*64;bits[0]=bits[4]=1;z=check(pair([0]+bits));assert z['marginals155'][3]=='+inf'
 for lag in (1,8,32,64):
  bits=[0]*64;bits[lag-1]=1;z=check(pair([0]+bits));assert z['lag_counts'][lag-1]==1
 for run in (13,17):
  z=check(pair([0]+[1]*run));assert z['run_histogram']=={run:1}
 a=[0]*49;b=[0]*24+[1]*4+[0]*4+[1]*4+[0]*13
 z=check([a,b]);assert z['templates']==1 and z['eligibility']==1 and z['Lmax']==13
 z=check([a,b[:48]]);assert z['eligibility']==0
 return {'lag_boundary_cases':[1,8,32,64], 'run_lengths':[13,17], 'template':True,'d24_eligibility':True,'missing_denominators':True}
if __name__=='__main__':
 import json;print(json.dumps(test()))
