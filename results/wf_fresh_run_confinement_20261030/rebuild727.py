"""Separate report reconstruction. No imports from report727 or measure727."""
import runtime727
import math,random,collections,json
import numpy as np
from scipy.special import betaincinv
FLAGS=('floor_passages','floor_extras','floor_closures','floor_noncommuting','floor_triangle_agreements','joint','corner','Q','E','p_run8','p_run13','p_confined8','p_confined13','f_run8','f_run13','f_confined8','f_confined13')
NUMBERS=('S2','E8','R','J','M');MEASURES=FLAGS+NUMBERS+('corner_S2','corner_E8','corner_R','corner_J','corner_M','H','corner_H')
def rounded(v):
 if isinstance(v,dict):return {k:rounded(x) for k,x in v.items()}
 if isinstance(v,list):return [rounded(x) for x in v]
 return round(v,10) if isinstance(v,float) else v
def interval(k,n):
 if not n:return None
 return [float(betaincinv(k,n-k+1,.025)) if k else 0.,float(betaincinv(k+1,n-k,.975)) if k<n else 1.]
def frac(x,y):return x/y if y else ('INF' if x else None)
def middle(v):
 a=sorted(v);n=len(a)
 return a[n//2] if n%2 else (a[n//2-1]+a[n//2])/2 if n else None
def countmap(values,numeric=False):
 c=collections.Counter(values);return {k:c[k] for k in sorted(c,key=int if numeric else None)}
def summarise(seq):
 total=len(seq);ok=[q for q in seq if q['status']=='ok'];n=len(ok);z={'allocated':total,'observed':n,'capped':total-n}
 for key in FLAGS:
  successes=len([q for q in ok if q[key]]);z[key]={'count':successes,'allocated':total,'observed':n,'exact95_observed':interval(successes,n),'completion_bounds':[successes/total,(successes+total-n)/total] if total else None,'exact95_allocated_completion':[interval(successes,total)[0],interval(successes+total-n,total)[1]] if total else None}
 for key in NUMBERS:
  data=[q[key] for q in ok if q[key] is not None];z[key]={'median':middle(data),'mean':sum(data)/len(data) if data else None,'undefined':n-len(data)}
 for key in ('hits','opportunities','first','risk'):z[key]=[sum(q[key][j] for q in ok) for j in range(64)]
 f=z['first'];r=z['risk'];early=frac(sum(f[0:4]),sum(r[0:4]));late=frac(sum(f[4:8]),sum(r[4:8]));z['H']=frac(late,early) if isinstance(early,(float,int)) and isinstance(late,(float,int)) else None
 z['occupancy']=[frac(sum(z['hits'][i:j]),sum(z['opportunities'][i:j])) for i,j in ((0,4),(4,8),(8,16),(16,32),(32,64))];z['passage_lengths']=countmap([str(x) for q in ok for x in q['passage_lengths']],True)
 for horizon in ('primary','full_body'):
  d={k:countmap([str(q[horizon][k]) for q in ok],True) for k in ('dominant_max','rest_max','n_ge8','n_ge13')};d['dominant_rest']=countmap([str(q[horizon]['dominant_max'])+'/'+str(q[horizon]['rest_max']) for q in ok])
  for k in (8,13):d['pair_ids_ge'+str(k)]=countmap([str(p[0])+'/'+str(p[1]) for q in ok for p in q[horizon]['pairs_ge'+str(k)]])
  d['run_classifications']=countmap([run['classification'] for q in ok for run in q['equal_runs']]);z[horizon]=d
 return z
def rebuild(rows,A,B=2000):
 # Reconstruct identities by index, independently of primary join code.
 positions={};expected=[]
 for trial in A['main']:
  for arm in ('WF11','WF11_NULL','K0','K0_NULL') if trial in set(A['null_subset']) else ('WF11','K0'):expected.append((trial,arm))
 assert len(rows)==len(expected)
 for n,q in enumerate(rows):
  assert (q['trial'],q['id'])==expected[n];assert q['language']==('en' if q['trial']%9<3 else 'fi');assert (q['trial'],q['id']) not in positions;positions[q['trial'],q['id']]=q
 blocks=[{arm:positions[t,arm] for arm in ('WF11','WF11_NULL','K0','K0_NULL') if (t,arm) in positions} for t in A['main']];summary={}
 for arm in ('WF11','K0','WF11_NULL','K0_NULL'):
  for language in ('all','en','fi'):
   seq=[q for q in rows if q['id']==arm and (language=='all' or q['language']==language)]
   summary[arm+'/'+language+'/all']=summarise(seq);summary[arm+'/'+language+'/own_corner']=summarise([q for q in seq if q['status']=='ok' and q['corner']])
 strata={}
 for n,b in enumerate(blocks):
  first=b['WF11'];metadata=first['book']
  if isinstance(metadata,dict):identity=metadata.get('id',metadata.get('path'))
  else:identity=metadata
  assert identity is not None
  stable={'language':first['language'],'id':identity};key=(first['language'],json.dumps(stable,sort_keys=True,separators=(',',':')),'WF11_NULL' in b);strata.setdefault(key,[]).append(n)
 if len(blocks)>=32:assert len(strata)==(9 if len(A['null_subset'])==len(A['main']) else 18),'independent knownbook stratacount'
 generator=random.Random(A.get('bootstrap_seed',727050000));multiplicity=np.empty((B+1,len(blocks)),float);multiplicity[0,:]=1
 for iteration in range(B):
  samples=[]
  for members in strata.values():
   samples.extend(members[generator.randrange(len(members))] for index in range(len(members)))
  multiplicity[iteration+1,:]=np.bincount(samples,minlength=len(blocks))
 contrasts={}
 for l,r,label in (('WF11','K0','WF11-K0'),('WF11','WF11_NULL','WF11-own_null'),('K0','K0_NULL','K0-own_null')):
  for language in ('all','en','fi'):
   eligible=[r in b and (language=='all' or b[l]['language']==language) for b in blocks];N=sum(eligible);valid=sum(ok and b[l]['status']=='ok' and b[r]['status']=='ok' for ok,b in zip(eligible,blocks));z={'allocated_pairs':N,'observed_pairs':valid,'failed_pairs':N-valid,'metrics':{}}
   # Independent batched sufficient-statistic construction over all measures.
   armresults=[]
   for arm in (l,r):
    matrix=np.zeros((len(blocks),len(MEASURES)*4))
    for n,(ok,b) in enumerate(zip(eligible,blocks)):
     if not ok:continue
     q=b[arm]
     for j,field in enumerate(MEASURES):
      v=matrix[n,j*4:j*4+4]
      if field in FLAGS:
       v[0]=q[field] if q['status']=='ok' else 0;v[1]=1;continue
      if b[l]['status']!='ok' or b[r]['status']!='ok':continue
      corner=field.startswith('corner_');name=field.replace('corner_','')
      if corner and not q['corner']:continue
      if name=='H':v[:]=[sum(q['first'][4:8]),sum(q['risk'][4:8]),sum(q['first'][:4]),sum(q['risk'][:4])]
      elif q[name] is not None:v[:2]=[q[name],1]
    totals=(multiplicity@matrix).reshape((B+1,len(MEASURES),4));calculated=np.full((B+1,len(MEASURES)),np.nan)
    for j,name in enumerate(MEASURES):
     a,b,c,d=totals[:,j,:].T
     if name.endswith('H'):np.divide(a*d,b*c,out=calculated[:,j],where=b*c!=0)
     else:np.divide(a,b,out=calculated[:,j],where=b!=0)
    armresults.append(calculated)
   diff=armresults[0]-armresults[1]
   for j,name in enumerate(MEASURES):
    point=float(diff[0,j]) if math.isfinite(diff[0,j]) else None;dist=sorted(float(x) for x in diff[1:,j] if math.isfinite(x));ci=[dist[max(0,math.ceil(p*len(dist))-1)] if dist else None for p in (.025,.975)];m={'point':point,'bootstrap95':ci,'undefined_draws':B-len(dist),'draws':B}
    if name in FLAGS:
     ml=sum(ok and b[l]['status']!='ok' for ok,b in zip(eligible,blocks));mr=sum(ok and b[r]['status']!='ok' for ok,b in zip(eligible,blocks));m['completion_bounds']=[point-mr/N,point+ml/N] if N else None
    z['metrics'][name]=m
   contrasts[label+'/'+language]=z
 return rounded({'summaries':summary,'contrasts':contrasts,'bootstrap_seed':A.get('bootstrap_seed',727050000),'draws':B,'strata':[{'language':k[0],'book':json.loads(k[1]),'null_available':k[2],'blocks':len(v)} for k,v in strata.items()],'endpoint':'nearest-rank ceil(p*n)-1'})
def markdown(obj):
 header='|Arm|Language|Scope|Observed/allocated|Joint|Corner|Q|E|Run13(1..64)|Confined13(1..64)|Run13(full)|Confined13(full)|S2 median|E8 median|R/J/M medians|H pooled|\n|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|\n'
 def show(v):
  if v is None:return 'undefined'
  if isinstance(v,str):return v
  return '%.6f'%v
 for arm in ('WF11','K0','WF11_NULL','K0_NULL'):
  for lang in ('all','en','fi'):
   for scope in ('all','own_corner'):
    s=obj['summaries'][arm+'/'+lang+'/'+scope];line=[arm,lang,scope,'%d/%d'%(s['observed'],s['allocated'])]
    for key in ('joint','corner','Q','E','p_run13','p_confined13','f_run13','f_confined13'):line.append(str(s[key]['count']))
    line.extend([show(s['S2']['median']),show(s['E8']['median']),'/'.join(show(s[key]['median']) for key in ('R','J','M')),show(s['H'])]);header+='|'+'|'.join(line)+'|\n'
 return header
