import json, math, hashlib, collections, statistics
from fractions import Fraction
from scipy.stats import beta
from counters import packet,summary

def clean(x):
 if isinstance(x,Fraction):return {'numerator':x.numerator,'denominator':x.denominator}
 if isinstance(x,float) and not math.isfinite(x):return 'inf' if x>0 else '-inf'
 if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
 if isinstance(x,list):return [clean(v) for v in x]
 return x

def record(meta,messages):
 q=packet(messages);return {'identity':meta,'sufficient':q,'derived':clean(summary(q))}

def validate(records, inputs):
 assert len(records)==len(inputs)
 seen=set()
 for r,(m,msg) in zip(records,inputs):
  ident=(m['stage'],m['trial'],m['arm']);assert ident not in seen;seen.add(ident)
  assert r['identity']==m
  # Recompute the complete semantic content against the input, not just the file hash.
  assert r==record(m,msg), ident
 return len(seen)

def number(x):
 if x is None:return None
 if x=='inf':return math.inf
 if isinstance(x,dict):return x['numerator']/x['denominator']
 return x

def interval(k,n):
 assert 0<=k<=n and n>0
 return [0.0 if k==0 else float(beta.ppf(.025,k,n-k+1)),1.0 if k==n else float(beta.ppf(.975,k+1,n-k))]

def tables(records):
 groups=collections.defaultdict(list)
 for r in records:
  m=r['identity'];groups[(m['stage'],m['arm'],m['language'])].append(r)
 out=[]
 for (stage,arm,language),rs in sorted(groups.items()):
  counts=[sum(r['sufficient']['counts'][i] for r in rs) for i in range(64)];opp=[sum(r['sufficient']['opportunities'][i] for r in rs) for i in range(64)]
  binranges=[(0,4),(4,8),(8,16),(16,32),(32,64)]
  bins=[]
  for lo,hi in binranges:
   c=sum(counts[lo:hi]);o=sum(opp[lo:hi]);rates=[sum(r['sufficient']['counts'][lo:hi])/sum(r['sufficient']['opportunities'][lo:hi]) for r in rs if sum(r['sufficient']['opportunities'][lo:hi])]
   bins.append({'count':c,'opportunities':o,'pooled':clean(Fraction(c,o)) if o else None,'mean_packet_ratio':statistics.mean(rates) if rates else None,'defined':len(rates)})
  margins={}
  for field in ('S2','early','E8','F_early','F_late','slope','R_early_over_R_flat','RF','Lmax','N4','N8'):
   vals=[number(r['derived'][field]) for r in rs]; v=sorted(x for x in vals if x is not None)
   margins[field]={'defined':len(v),'missing':len(vals)-len(v),'min':clean(v[0]) if v else None,'median':clean(statistics.median(v)) if v else None,'max':clean(v[-1]) if v else None}
  hist=collections.Counter()
  for r in rs:hist.update({int(k):v for k,v in r['sufficient']['runs'].items()})
  n13=sum(r['derived']['Lmax']>=13 for r in rs)
  out.append({'stage':stage,'arm':arm,'language':language,'n':len(rs),'lag_counts':counts,'lag_opportunities':opp,'bins':bins,'marginals':margins,'run_histogram':dict(sorted(hist.items())),'event13':n13,'event13_cp95_iid_reference':interval(n13,len(rs))})
 return out
