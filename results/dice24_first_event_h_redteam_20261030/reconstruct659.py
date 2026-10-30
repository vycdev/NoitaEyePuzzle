"""Independent summary reconstruction from serialized rows and saved resample IDs."""
import json,math,collections
from fractions import Fraction as F
A=('DICE24','K0','DICE24_NULL','K0_NULL')
def q(xs,p):
 xs=sorted(xs)
 if not xs:return None
 x=xs[max(0,math.ceil(p*len(xs))-1)];return [x.numerator,x.denominator]
def ratio(c):
 h,r,j,s=c
 if r==0 or s==0:return {'status':'UNDEFINED_RISK','value':None}
 if h==0:return {'status':'POSITIVE_INFINITY' if j else 'UNDEFINED_ZERO_ZERO','value':None}
 f=F(j*r,s*h);return {'status':'FINITE','value':[f.numerator,f.denominator]}
def reconstruct(rows,indices,placement):
 allsets={'all':rows}
 for r in rows:
  allsets.setdefault('language/'+r['language'],[]).append(r)
  allsets.setdefault('book/'+r['language']+'/'+str(r['book']),[]).append(r)
 groups={}
 for label,rs in allsets.items():
  for arm in A:
   selected=[r for r in rs if r['arm']==arm]; valid=[r for r in selected if r.get('H') is not None]; tally=collections.Counter(r['H']['status'] for r in valid); total=[sum(r['counts'][i] for r in valid) for i in range(4)];f=[F(*r['H']['value']) for r in valid if r['H']['status']=='FINITE']
   z={'n':len(selected),'counts':total,'pooled':ratio(total),'statuses':dict(sorted(tally.items())),'missing':sum(r.get('state')=='missing' for r in selected),'FAIL':sum(r.get('state')=='FAIL' for r in selected),'finite_quantiles':[q(f,p) for p in (.025,.5,.975)]}
   if placement:z.update(at_or_above=sum(r['H']['status']=='POSITIVE_INFINITY' or (r['H']['status']=='FINITE' and 124*r['H']['value'][0]>=175*r['H']['value'][1]) for r in valid),defined=len(f)+tally['POSITIVE_INFINITY'])
   groups[label+'/'+arm]=z
 by={};
 for r in rows:by.setdefault(r['trial'],{})[r['arm']]=r
 contrasts={}
 for a,b in [('DICE24','DICE24_NULL'),('K0','K0_NULL'),('DICE24','K0')]:
  eligible={t for t,v in by.items() if a in v and b in v and v[a].get('H') is not None and v[b].get('H') is not None}; finite={t for t in eligible if by[t][a]['H']['status']==by[t][b]['H']['status']=='FINITE'}
  def label(t):return by[t][a]['H']['status']+'/'+by[t][b]['H']['status']
  ct=collections.Counter(map(label,eligible))
  def finite_diff(t):return F(*by[t][a]['H']['value'])-F(*by[t][b]['H']['value'])
  def hazard(ts):
   left=[sum(by[t][a]['counts'][i] for t in ts) for i in range(4)];right=[sum(by[t][b]['counts'][i] for t in ts) for i in range(4)]
   return [F(left[k],left[k+1])-F(right[k],right[k+1]) if left[k+1] and right[k+1] else None for k in (0,2)]
  point=hazard(sorted(eligible)); samples=[hazard([t for t in ix if t in eligible]) for ix in indices]; intervals=[]
  for k in range(2):
   v=[z[k] for z in samples if z[k] is not None];intervals.append({'undefined':len(samples)-len(v),'interval':[q(v,.025),q(v,.975)]})
  counts=[];med=[];means=[];status=[]
  for ix in indices:
   ft=[t for t in ix if t in finite];counts.append(len(ft));med.append(q([finite_diff(t) for t in ft],.5));means.append(sum((finite_diff(t) for t in ft),F())/len(ft) if ft else None);status.append(collections.Counter(label(t) for t in ix if t in eligible))
  m=[F(*x) for x in med if x is not None]
  pm=sum((finite_diff(t) for t in finite),F())/len(finite) if finite else None
  contrasts[a+'-'+b]={'finite_H_difference_mean':[pm.numerator,pm.denominator] if pm is not None else None,'finite_mean_bootstrap_interval':[q([v for v in means if v is not None],.025),q([v for v in means if v is not None],.975)],'finite_bootstrap_complete_denominators':counts,'finite_bootstrap_undefined':len(med)-len(m),'finite_bootstrap_median_interval':[q(m,.025),q(m,.975)],'status_bootstrap':{k:[q([F(c[k],len(eligible)) for c in status],.025),q([F(c[k],len(eligible)) for c in status],.975)] for k in sorted(ct)} if eligible else {},'status_pairs':dict(sorted(ct.items())),'complete_finite_n':len(finite),'finite_H_difference_median':q([finite_diff(t) for t in finite],.5),'pooled_hazard_difference':[[x.numerator,x.denominator] if x is not None else None for x in point],'bootstrap':intervals}
 return {'groups':groups,'contrasts':contrasts,'bootstrap_seed':6592026,'replicates':len(indices)}
def markdown(summary):
 lines=['# Synthetic first-event hazard census','','| Group | n | early hits/risk | late hits/risk | status masses | pooled H | finite quantiles |','|---|---:|---:|---:|---|---|---|']
 for key in sorted(summary['groups']):
  v=summary['groups'][key];c=v['counts'];lines.append('| {} | {} | {}/{} | {}/{} | {} | {} | {} |'.format(key,v['n'],*c,json.dumps(v['statuses'],sort_keys=True),v['pooled'],v['finite_quantiles']))
 return '\n'.join(lines)+'\n'
