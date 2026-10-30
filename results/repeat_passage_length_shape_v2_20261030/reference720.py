"""Independent straightforward reference for summary, bootstrap and rendering."""
from collections import Counter,defaultdict
from fractions import Fraction
import math
ARMS=('K0','R_6_3','R_8_0','R_6_2','R_4_3')
T={'Q':Fraction(13,18),'B':Fraction(8,18),'rawB':Fraction(8),'at28':Fraction(8),'share28':Fraction(8,18)}
def extract(h):
 pairs=[(int(k),int(v)) for k,v in h.items()];n=sum(v for _,v in pairs);q=sum(v for k,v in pairs if k<=28); b=max((v for _,v in pairs),default=0); a=sum(v for k,v in pairs if k==28)
 return {'P':n,'Q':Fraction(q,n) if n else None,'B':Fraction(b,n) if n else None,'rawB':b,'at28':a,'share28':Fraction(a,n) if n else None}
def pct(a,p):return sorted(a)[math.ceil(p*len(a))-1]
def ref_rank(v,target):
 clean=[x for x in v if x is not None];n=len(clean);a=sum(x<target for x in clean);b=sum(x==target for x in clean)
 if not n:return dict(n=0,undefined=len(v),below=0,equal=0,above=0,mid=None,band=None,inside=None,resolution=None)
 low,high=pct(clean,.025),pct(clean,.975)
 return dict(n=n,undefined=len(v)-n,below=a,equal=b,above=n-a-b,mid=float(Fraction(a*2+b,2*n)),band=[float(low),float(high)],inside=low<=target<=high,resolution=1/n)
def reference(rows):
 output={}
 for scope in ('all','en','fi'):
  for arm in ARMS:
   chosen=[r for r in rows if r['arm']==arm and (scope=='all' or scope==r['language'])];corn=[r for r in chosen if r['corner']]
   def dist(sub):
    out={}
    for key in ('P',*T):
     allv=[extract(r['hist'])[key] for r in sub];valid=[x for x in allv if x is not None]
     out[key]={'undefined':len(allv)-len(valid),'counts':dict(sorted(Counter(str(x) for x in valid).items())),'quantiles':[float(pct(valid,p)) for p in (.025,.25,.5,.75,.975)] if valid else None}
    return out
   books={}
   for book in sorted(set(str(r['book']) for r in chosen)):
    sub=[r for r in corn if str(r['book'])==book];med={}
    for k in ('Q','B'):
     v=[extract(r['hist'])[k] for r in sub];v=[x for x in v if x is not None];med[k]=float(pct(v,.5)) if v else None
    books[book]={'corners':len(sub),'medians':med}
   output[scope+'/'+arm]={'allocation':len(chosen),'corners':len(corn),'rank':{k:ref_rank([extract(r['hist'])[k] for r in corn],v) for k,v in T.items()},'overall':dist(chosen),'corner_distribution':dist(corn),'books':books}
 return output
def reference_boot(rows,n=2000,seed=7201030):
 import numpy as np
 by=defaultdict(dict)
 for r in rows:by[r['trial']][r['arm']]=r
 strata=defaultdict(list)
 for t,d in by.items():
  r=d['K0'];strata[(r['language'],str(r['book']),tuple(sorted(d)))].append(t)
 keys=[(scope,arm,k) for scope in ('all','en','fi') for arm in ARMS for k in ('Q','B')];counts={k:[[0,0,0] for _ in range(n)] for k in keys};rng=np.random.default_rng(seed)
 for (lang,book,roles),ids in sorted(strata.items()):
  # Use frequency-vector dot products, independent of the consumer's sampled-row sums.
  columns={}
  for scope,arm,k in keys:
   col=[]
   for t in ids:
    r=by[t].get(arm);v=extract(r['hist'])[k] if r else None
    included=bool(r and r['corner'] and v is not None and (scope=='all' or scope==lang))
    col.append((int(included),int(included and v<T[k]),int(included and v==T[k])))
   columns[(scope,arm,k)]=np.asarray(col,dtype=np.int32)
  for rep in range(n):
   indices=rng.integers(0,len(ids),size=len(ids));weights=np.bincount(indices,minlength=len(ids))
   for key,col in columns.items():
    add=weights @ col;c=counts[key][rep]
    for j in range(3):c[j]+=int(add[j])
 out={}
 for key,cs in counts.items():
  v=sorted((a+b/2)/n0 for n0,a,b in cs if n0);m=len(v)
  out['/'.join(key)]={'defined':m,'undefined':n-m,'interval':[float(pct(v,p)) for p in (.025,.975)] if m else None}
 return out
def reference_markdown(s):
 lines=['| Scope/arm | Allocation | Corners | Q below/equal/above; mid | B below/equal/above; mid |','|---|---:|---:|---|---|']
 for key in (scope+'/'+arm for scope in ('all','en','fi') for arm in ARMS):
  row=s[key]
  q=row['rank']['Q'];b=row['rank']['B'];lines.append('| {} | {} | {} | {}/{}/{}; {} | {}/{}/{}; {} |'.format(key,row['allocation'],row['corners'],q['below'],q['equal'],q['above'],q['mid'],b['below'],b['equal'],b['above'],b['mid']))
 return '\n'.join(lines)+'\n'
