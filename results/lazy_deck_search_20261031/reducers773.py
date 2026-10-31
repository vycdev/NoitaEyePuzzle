"""Deterministic descriptive/decision reducers, frozen before cohort."""
import statistics,math
def quantile(v,q):
 v=sorted(v);return v[max(0,math.ceil(q*len(v))-1)]
def summarize(rows):
 out={}
 for key in ['D','DL','nodes']:
  v=[r[key] for r in rows];out[key]=dict(median=statistics.median(v),q95=quantile(v,.95),q99=quantile(v,.99),q999=quantile(v,.999),mean=statistics.mean(v),minimum=min(v),maximum=max(v))
 out.update(n=len(rows),capped=sum(r['capped'] for r in rows),exact=sum(r['exact'] for r in rows));return out
def rstar(rows):
 doses=sorted({r['dose'] for r in rows if isinstance(r['dose'],int) and r['kind']=='mixed'})
 return max([0]+[d for d in doses if sum(r['DL']['median']>r['random_q99'] for r in rows if r['dose']==d and r['kind']=='mixed')>=6])
