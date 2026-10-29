"""Frozen exporter, validation, descriptive tables; no historical scorer imports."""
import collections, json, math, statistics
from fractions import Fraction
from scipy.stats import beta
from counters import packet,summary

def clean(x):
 if isinstance(x,Fraction):return {'numerator':x.numerator,'denominator':x.denominator}
 if isinstance(x,float) and not math.isfinite(x):return 'inf' if x>0 else '-inf'
 if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
 if isinstance(x,(list,tuple)):return [clean(v) for v in x]
 return x

def unclean(x):
 if x is None:return None
 if x=='inf':return math.inf
 if isinstance(x,dict):return Fraction(x['numerator'],x['denominator'])
 return x

def record(meta,messages):
 q=packet(messages);return {'identity':meta,'sufficient':q,'derived':clean(summary(q))}

def validate(records,inputs):
 assert len(records)==len(inputs), 'row count'
 seen=set()
 for r,(m,msg) in zip(records,inputs):
  ident=(m['stage'],m['trial'],m['arm']);assert ident not in seen,('duplicate',ident);seen.add(ident)
  assert r['identity']==m,('identity',ident)
  assert r==record(m,msg),('semantic',ident)
 return len(seen)

def interval(k,n):
 assert 0<=k<=n and n>0
 return [0.0 if k==0 else float(beta.ppf(.025,k,n-k+1)),1.0 if k==n else float(beta.ppf(.975,k+1,n-k))]

def tables(records):
 groups=collections.defaultdict(list)
 for r in records:
  m=r['identity']
  for language in (m['language'],'pooled'):groups[(m['stage'],m['arm'],language)].append(r)
 out=[]
 for (stage,arm,language),rs in sorted(groups.items()):
  counts=[sum(r['sufficient']['counts'][i] for r in rs) for i in range(64)];opp=[sum(r['sufficient']['opportunities'][i] for r in rs) for i in range(64)]
  bins=[]
  for lo,hi in [(0,4),(4,8),(8,16),(16,32),(32,64)]:
   c=sum(counts[lo:hi]);o=sum(opp[lo:hi]);rates=[Fraction(sum(r['sufficient']['counts'][lo:hi]),sum(r['sufficient']['opportunities'][lo:hi])) for r in rs if sum(r['sufficient']['opportunities'][lo:hi])]
   bins.append({'count':c,'opportunities':o,'pooled':clean(Fraction(c,o)) if o else None,'mean_packet_ratio':clean(sum(rates,Fraction())/len(rates)) if rates else None,'defined':len(rates)})
  margins={}
  for field in ('S2','early','E8','F_early','F_late','slope','R_early_over_R_flat','RF','Lmax','N4','N8'):
   vals=[unclean(r['derived'][field]) for r in rs];v=sorted(x for x in vals if x is not None)
   med=None if not v else v[len(v)//2] if len(v)%2 else (v[len(v)//2-1]+v[len(v)//2])/2
   margins[field]={'defined':len(v),'missing':len(vals)-len(v),'min':clean(v[0]) if v else None,'median':clean(med),'max':clean(v[-1]) if v else None,'values':clean(v)}
  hist=collections.Counter()
  for r in rs:hist.update({int(k):v for k,v in r['sufficient']['runs'].items()})
  n13=sum(r['derived']['Lmax']>=13 for r in rs)
  out.append({'stage':stage,'arm':arm,'language':language,'n':len(rs),'lag_counts':counts,'lag_opportunities':opp,'lag_rates':[clean(Fraction(c,o)) if o else None for c,o in zip(counts,opp)],'bins':bins,'marginals':margins,'run_histogram':clean(dict(sorted(hist.items()))),'event13':n13,'event13_cp95_iid_reference':interval(n13,len(rs)) if language!='pooled' else None})
 return out

def paired(records):
 groups=collections.defaultdict(dict)
 for r in records:
  m=r['identity'];groups[(m['stage'],m['trial'])][m['arm']]=r
 out=[]
 for (stage,trial),arms in sorted(groups.items()):
  if not {'TB3','K1W8','K2W8'}<=set(arms):continue
  for a in ('K1W8','K2W8'):
   a1=unclean(arms[a]['derived']['E8']);b=unclean(arms['TB3']['derived']['E8']);out.append({'stage':stage,'trial':trial,'language':arms[a]['identity']['language'],'arm':a,'TB3_minus_E8':clean(b-a1) if a1 is not None and b is not None else None,'TB3_minus_S2':arms['TB3']['derived']['S2']-arms[a]['derived']['S2'] if arms['TB3']['derived']['S2'] is not None and arms[a]['derived']['S2'] is not None else None,'TB3_minus_Lmax':arms['TB3']['derived']['Lmax']-arms[a]['derived']['Lmax']})
 return out

def export(records,path):
 with open(path,'w') as f:
  for r in records:f.write(json.dumps(r,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def load(path):
 with open(path) as f:return [json.loads(s) for s in f]
