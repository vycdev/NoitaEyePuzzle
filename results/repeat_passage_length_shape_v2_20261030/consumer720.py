"""Frozen per-packet length consumer. Inputs are already-authenticated passage records."""
from collections import Counter, defaultdict
from fractions import Fraction
import math, random
ARMS=('K0','R_6_3','R_8_0','R_6_2','R_4_3')
TARGET={'Q':Fraction(13,18),'B':Fraction(8,18),'rawB':Fraction(8),'at28':Fraction(8),'share28':Fraction(8,18)}
def histogram(records):
 h=Counter()
 for w in records:
  assert w['i']<w['j'] and w['end']>w['start'] and w['end']-w['start']==w['other_end']-w['other_start']
  h[len(range(w['start'],w['end']))]+=1
 return h
def values(h):
 h={int(k):v for k,v in h.items()}; p=sum(h.values()); q=sum(v for k,v in h.items() if k<=28); b=max(h.values(),default=0); a=h.get(28,0)
 return {'P':p,'Q':Fraction(q,p) if p else None,'B':Fraction(b,p) if p else None,'rawB':b,'at28':a,'share28':Fraction(a,p) if p else None}
def rank(items,target):
 v=sorted(x for x in items if x is not None); n=len(v);lo=sum(x<target for x in v);eq=sum(x==target for x in v)
 if not n:return dict(n=0,undefined=len(items),below=0,equal=0,above=0,mid=None,band=None,inside=None,resolution=None)
 band=[v[math.ceil(n*.025)-1],v[math.ceil(n*.975)-1]]
 return dict(n=n,undefined=len(items)-n,below=lo,equal=eq,above=n-lo-eq,mid=float(Fraction(2*lo+eq,2*n)),band=list(map(float,band)),inside=band[0]<=target<=band[1],resolution=1/n)
def checked(rows):
 blocks=defaultdict(dict)
 for r in rows:
  assert r['arm'] in ARMS and r['language'] in ('en','fi') and r['arm'] not in blocks[r['trial']]
  blocks[r['trial']][r['arm']]=r
 for d in blocks.values():
  assert set(d) in (set(ARMS),set(ARMS[:2])); assert len({(r['language'],str(r['book'])) for r in d.values()})==1
 return blocks
def select(rows,scope,arm,corner):
 return [r for r in rows if r['arm']==arm and (scope=='all' or r['language']==scope) and (not corner or r['corner'])]
def summary(rows):
 checked(rows);out={}
 for scope in ('all','en','fi'):
  for arm in ARMS:
   allrows=select(rows,scope,arm,False); chosen=select(rows,scope,arm,True); group={}
   for name,target in TARGET.items():group[name]=rank([values(r['hist'])[name] for r in chosen],target)
   def distributions(subset):
    result={}
    for name in ('P',*TARGET):
     v=[values(r['hist'])[name] for r in subset];defined=sorted(x for x in v if x is not None)
     result[name]={'undefined':len(v)-len(defined),'counts':dict(sorted(Counter(str(x) for x in defined).items())),'quantiles':[float(defined[math.ceil(len(defined)*p)-1]) for p in (.025,.25,.5,.75,.975)] if defined else None}
    return result
   overall=distributions(allrows); corner_distribution=distributions(chosen)
   books={}
   for book in sorted({str(r['book']) for r in allrows}):
    v=[r for r in chosen if str(r['book'])==book];books[book]={'corners':len(v),'medians':{name:(lambda z:float(z[math.ceil(len(z)*.5)-1]) if z else None)(sorted(x for x in (values(r['hist'])[name] for r in v) if x is not None)) for name in ('Q','B')}}
   out[scope+'/'+arm]={'allocation':len(allrows),'corners':len(chosen),'rank':group,'overall':overall,'corner_distribution':corner_distribution,'books':books}
 return out
def strata_for(rows):
 blocks=checked(rows);strata=defaultdict(list)
 for t,arms in blocks.items():
  r=arms['K0'];strata[(r['language'],str(r['book']),tuple(sorted(arms)))].append(t)
 return blocks,dict(sorted(strata.items()))
def bootstrap(rows,n=2000,seed=7201030):
 import numpy as np
 blocks,strata=strata_for(rows);rng=np.random.default_rng(seed); names=[(scope,arm,k) for scope in ('all','en','fi') for arm in ARMS for k in ('Q','B')]; totals=np.zeros((n,len(names),3),dtype=np.int32)
 for (lang,book,available),ids in strata.items():
  mat=np.zeros((len(ids),len(names),3),dtype=np.int8)
  for i,t in enumerate(ids):
   for j,(scope,arm,k) in enumerate(names):
    if arm in blocks[t] and (scope=='all' or scope==lang):
     r=blocks[t][arm]; v=values(r['hist'])[k]
     if r['corner'] and v is not None:mat[i,j]=[1,int(v<TARGET[k]),int(v==TARGET[k])]
  for rep in range(n):
   idx=rng.integers(0,len(ids),size=len(ids));totals[rep]+=mat[idx].sum(axis=0)
 out={}
 for j,key in enumerate(names):
  x=totals[:,j];valid=x[:,0]>0;v=sorted((x[valid,1]+x[valid,2]/2)/x[valid,0]);m=len(v)
  out['/'.join(key)]={'defined':m,'undefined':n-m,'interval':[float(v[math.ceil(m*p)-1]) for p in (.025,.975)] if m else None}
 return out
def markdown(s,b):
 lines=['| Scope/arm | Allocation | Corners | Q below/equal/above; mid | B below/equal/above; mid |','|---|---:|---:|---|---|']
 for key in (scope+'/'+arm for scope in ('all','en','fi') for arm in ARMS):
  row=s[key]
  def f(name):
   r=row['rank'][name];return f"{r['below']}/{r['equal']}/{r['above']}; {r['mid']}"
  lines.append(f"| {key} | {row['allocation']} | {row['corners']} | {f('Q')} | {f('B')} |")
 return '\n'.join(lines)+'\n'
