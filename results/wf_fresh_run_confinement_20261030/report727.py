"""Primary report consumer; whole-block stratified bootstrap, no factory reducers."""
import runtime727
import collections,statistics,math,random,json
import numpy as np
from scipy.stats import beta
BOOLEANS=tuple('floor_'+k for k in ('passages','extras','closures','noncommuting','triangle_agreements'))+('joint','corner','Q','E','p_run8','p_run13','p_confined8','p_confined13','f_run8','f_run13','f_confined8','f_confined13')
CONT=('S2','E8','R','J','M');FIELDS=BOOLEANS+CONT+tuple('corner_'+k for k in CONT)+('H','corner_H')
ARMS=('WF11','K0','WF11_NULL','K0_NULL');LANGS=('all','en','fi');BINS=((0,4),(4,8),(8,16),(16,32),(32,64))
def cp(k,n):return None if n==0 else [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def quotient(a,b):return a/b if b else ('INF' if a else None)
def quantile(xs,p):
 v=sorted(xs);return v[max(0,math.ceil(p*len(v))-1)] if v else None
def canonical(x):
 if isinstance(x,float):return round(x,10)
 if isinstance(x,dict):return {k:canonical(v) for k,v in x.items()}
 if isinstance(x,list):return [canonical(v) for v in x]
 return x
def validate(rows,A):
 subset=set(A['null_subset']);expected=[(t,a) for t in A['main'] for a in (('WF11','WF11_NULL','K0','K0_NULL') if t in subset else ('WF11','K0'))]
 assert [(r['trial'],r['id']) for r in rows]==expected,'role/trial/allocation order'
 assert len(expected)==len(set(expected))
 for r in rows:
  assert r['language']==('en' if r['trial']%9<3 else 'fi')
  if r['status']=='ok':assert r['M']==r['R']-r['J'] and (not r['E'] or r['Q'] and r['corner']) and (not r['corner'] or r['joint'])
 by={}
 for r in rows:by.setdefault(r['trial'],{})[r['id']]=r
 for t,g in by.items():assert all(q['book']==g['WF11']['book'] and q['language']==g['WF11']['language'] for q in g.values())
 return list(by.values())
def book_identity(row):
 b=row['book'];value=b['id'] if isinstance(b,dict) and 'id' in b else b['path'] if isinstance(b,dict) else b
 return {'id':value,'language':row['language']}
def aggregate(pool):
 n=len(pool);good=[r for r in pool if r['status']=='ok'];m=len(good);out=dict(allocated=n,observed=m,capped=n-m)
 for name in BOOLEANS:
  k=sum(r[name] for r in good);out[name]=dict(count=k,allocated=n,observed=m,exact95_observed=cp(k,m),completion_bounds=[k/n,(k+n-m)/n] if n else None,exact95_allocated_completion=[cp(k,n)[0],cp(k+n-m,n)[1]] if n else None)
 for name in CONT:
  v=[r[name] for r in good if r[name] is not None];out[name]=dict(median=statistics.median(v) if v else None,mean=sum(v)/len(v) if v else None,undefined=m-len(v))
 for name in ('hits','opportunities','first','risk'):out[name]=[sum(r[name][i] for r in good) for i in range(64)]
 early=quotient(sum(out['first'][:4]),sum(out['risk'][:4]));late=quotient(sum(out['first'][4:8]),sum(out['risk'][4:8]));out['H']=quotient(late,early) if isinstance(early,(int,float)) and isinstance(late,(int,float)) else None
 out['occupancy']=[quotient(sum(out['hits'][a:b]),sum(out['opportunities'][a:b])) for a,b in BINS]
 out['passage_lengths']=dict(sorted(collections.Counter(str(x) for r in good for x in r['passage_lengths']).items(),key=lambda x:int(x[0])))
 for name in ('primary','full_body'):
  z={}
  for field in ('dominant_max','rest_max','n_ge8','n_ge13'):z[field]=dict(sorted(collections.Counter(str(r[name][field]) for r in good).items(),key=lambda x:int(x[0])))
  z['dominant_rest']=dict(sorted(collections.Counter(str(r[name]['dominant_max'])+'/'+str(r[name]['rest_max']) for r in good).items()))
  for threshold in (8,13):
   z['pair_ids_ge'+str(threshold)]=dict(sorted(collections.Counter(str(i)+'/'+str(j) for r in good for i,j in r[name]['pairs_ge'+str(threshold)]).items()))
  z['run_classifications']=dict(sorted(collections.Counter(x['classification'] for r in good for x in r['equal_runs']).items()))
  out[name]=z
 return out
def components(r,field):
 # Four sufficient statistics permit pooled H and ordinary ratios through one path.
 if r is None or r['status']!='ok':return [0.,0.,0.,0.]
 corner=field.startswith('corner_');name=field[7:] if corner else field
 if corner and not r['corner']:return [0.,0.,0.,0.]
 if name=='H':return [sum(r['first'][4:8]),sum(r['risk'][4:8]),sum(r['first'][:4]),sum(r['risk'][:4])]
 v=r.get(name);return [float(v),1.,0.,0.] if v is not None else [0.,0.,0.,0.]
def values(totals,field):
 if field in ('H','corner_H'):
  a,b,c,d=totals.T;return np.divide(a*d,b*c,out=np.full(len(a),np.nan),where=(b*c)!=0)
 return np.divide(totals[:,0],totals[:,1],out=np.full(len(totals),np.nan),where=totals[:,1]!=0)
def reports(rows,A,draws=2000):
 groups=validate(rows,A);summary={}
 for arm in ARMS:
  for lang in LANGS:
   selected=[r for r in rows if r['id']==arm and (lang=='all' or r['language']==lang)]
   for scope in ('all','own_corner'):summary['/'.join((arm,lang,scope))]=aggregate(selected if scope=='all' else [r for r in selected if r['status']=='ok' and r['corner']])
 # Explicit insertion order frozen by source allocation, role names ignored in grouping.
 strata=collections.defaultdict(list)
 for i,g in enumerate(groups):
  book=json.dumps(book_identity(g['WF11']),sort_keys=True,separators=(',',':'));strata[(g['WF11']['language'],book,'WF11_NULL' in g)].append(i)
 if len(groups)>=32:assert len(strata)==(9 if len(A['null_subset'])==len(A['main']) else 18),'bookidentity/availability stratacount'
 rng=random.Random(A.get('bootstrap_seed',727050000));weights=np.zeros((draws+1,len(groups)),dtype=np.float64);weights[0]=1
 for b in range(1,draws+1):
  for members in strata.values():
   for _ in members:weights[b,members[rng.randrange(len(members))]]+=1
 contrasts={}
 for left,right,label in (('WF11','K0','WF11-K0'),('WF11','WF11_NULL','WF11-own_null'),('K0','K0_NULL','K0-own_null')):
  for lang in LANGS:
   selected=[right in g and (lang=='all' or g[left]['language']==lang) for g in groups];allocated=sum(selected);observed=sum(sel and g[left]['status']=='ok' and g[right]['status']=='ok' for sel,g in zip(selected,groups));entry=dict(allocated_pairs=allocated,observed_pairs=observed,failed_pairs=allocated-observed,metrics={})
   for field in FIELDS:
    # Ordinary contrasts use paired observed values; boolean allocated denominators retain failed/capped rows as zero, with sharp bounds.
    arrays=[]
    for arm in (left,right):
     data=[]
     for sel,g in zip(selected,groups):
      if not sel:data.append([0.]*4);continue
      if field in BOOLEANS:
       r=g[arm];data.append([float(r[field]) if r['status']=='ok' else 0.,1.,0.,0.])
      else:
       if g[left]['status']!='ok' or g[right]['status']!='ok':data.append([0.]*4)
       else:data.append(components(g[arm],field))
     arrays.append(values(weights@np.asarray(data),field))
    ds=arrays[0]-arrays[1];finite=np.isfinite(ds[1:]);v=ds[1:][finite].tolist();point=float(ds[0]) if np.isfinite(ds[0]) else None
    result=dict(point=point,bootstrap95=[quantile(v,.025),quantile(v,.975)],undefined_draws=int(draws-sum(finite)),draws=draws)
    if field in BOOLEANS:
     missleft=sum(sel and g[left]['status']!='ok' for sel,g in zip(selected,groups));missright=sum(sel and g[right]['status']!='ok' for sel,g in zip(selected,groups));result['completion_bounds']=[point-missright/allocated,point+missleft/allocated] if allocated else None
    entry['metrics'][field]=result
   contrasts[label+'/'+lang]=entry
 return canonical(dict(summaries=summary,contrasts=contrasts,bootstrap_seed=A.get('bootstrap_seed',727050000),draws=draws,strata=[dict(language=k[0],book=json.loads(k[1]),null_available=k[2],blocks=len(v)) for k,v in strata.items()],endpoint='nearest-rank ceil(p*n)-1'))
def render(z):
 lines=['|Arm|Language|Scope|Observed/allocated|Joint|Corner|Q|E|Run13(1..64)|Confined13(1..64)|Run13(full)|Confined13(full)|S2 median|E8 median|R/J/M medians|H pooled|','|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|']
 def fmt(x):return 'undefined' if x is None else str(x) if isinstance(x,str) else f'{x:.6f}'
 for arm in ARMS:
  for lang in LANGS:
   for scope in ('all','own_corner'):
    r=z['summaries']['/'.join((arm,lang,scope))];fields=[arm,lang,scope,str(r['observed'])+'/'+str(r['allocated'])]+[str(r[k]['count']) for k in ('joint','corner','Q','E','p_run13','p_confined13','f_run13','f_confined13')]+[fmt(r['S2']['median']),fmt(r['E8']['median']),'/'.join(fmt(r[k]['median']) for k in ('R','J','M')),fmt(r['H'])];lines.append('|'+ '|'.join(fields)+'|')
 return '\n'.join(lines)+'\n'
