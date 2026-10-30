"""Primary independent matrix/parser/exact decomposition/report/bootstrap consumer."""
from base697 import *
from fractions import Fraction as Q
from collections import Counter
import random
import numpy as np

def decomposition(matrix,exact=False):
 n=len(matrix);m=len(matrix[0]) if n else 0
 if not n or not m:return None
 assert all(len(r)==m and None not in r for r in matrix)
 if exact:
  v=[[Q(x) for x in row] for row in matrix];g=sum((x for row in v for x in row),Q())/(n*m)
  rowmean=[sum(row,Q())/m for row in v];colmean=[sum((v[i][j] for i in range(n)),Q())/n for j in range(m)]
  terms=[sum(((x-g)**2 for row in v for x in row),Q())/(n*m),sum(((x-g)**2 for x in rowmean),Q())/n,sum(((x-g)**2 for x in colmean),Q())/m,sum(((v[i][j]-rowmean[i]-colmean[j]+g)**2 for i in range(n) for j in range(m)),Q())/(n*m)]
  assert terms[0]==sum(terms[1:]) and all(x>=0 for x in terms)
  z={'mean':float(g),**dict(zip(COMPONENTS,map(float,terms))),'fractions':{c:float(x/terms[0]) if terms[0] else None for c,x in zip(COMPONENTS[1:],terms[1:])},'exact':dict(zip(COMPONENTS,map(str,terms))),'exact_additive_identity':True,'row_averages':list(map(float,rowmean)),'column_averages':list(map(float,colmean)),'variation_row_averages':float(terms[1]),'variation_column_averages':float(terms[2])}
 else:
  a=np.array(matrix,dtype=float)
  if np.equal(a,a[0,0]).all():
   return {'mean':float(a[0,0]),**{c:0. for c in COMPONENTS},'fractions':{c:None for c in COMPONENTS[1:]}}
  g=a.mean();r=a.mean(1);c=a.mean(0);terms=[np.mean((a-g)**2),np.mean((r-g)**2),np.mean((c-g)**2),np.mean((a-r[:,None]-c[None,:]+g)**2)]
  assert math.isclose(terms[0],sum(terms[1:]),abs_tol=2e-9,rel_tol=2e-10)
  z={'mean':float(g),**dict(zip(COMPONENTS,map(float,terms))),'fractions':{c:float(x/terms[0]) if terms[0] else None for c,x in zip(COMPONENTS[1:],terms[1:])}}
 return z

def parse(records,n=4,m=32):
 lookup={}
 for r in records:
  l,i,j,a=r['language'],r['row'],r['column'],r['arm'];k=(l,i,j,a)
  assert l in LANGS and a in ARMS and type(i)==int and type(j)==int and 0<=i<n and 0<=j<m and k not in lookup
  if 'lag_counts' in r:
   h=r['lag_counts'];assert r['E8_numerator']==sum(h[:8]) and r['E8_denominator']==r['S2']==sum(h[:32])
   if 'opportunities' in r:assert r['bin_opportunities']==[sum(r['opportunities'][x:y]) for x,y in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
  lookup[k]=r
 assert len(lookup)==2*n*m*2,'incomplete serialized allocation'
 result={}
 for l in LANGS:
  result[l]={}
  for metric in METRICS:
   out={}
   for a in ARMS:
    mat=[]
    for i in range(n):
     line=[]
     for j in range(m):
      r=lookup[l,i,j,a]
      line.append(Q(r['E8_numerator'],r['E8_denominator']) if r['E8_denominator'] else None) if metric=='E8' else line.append(r[metric])
     mat.append(line)
    out[a]=mat
   out[VIEWS[2]]=[[None if out[ARMS[0]][i][j] is None or out[ARMS[1]][i][j] is None else out[ARMS[1]][i][j]-out[ARMS[0]][i][j] for j in range(m)] for i in range(n)]
   result[l][metric]=out
 return result

def rectangles(matrix):
 n=len(matrix);m=len(matrix[0]) if n else 0
 return {'complete_columns':{'rows':list(range(n)),'columns':[j for j in range(m) if all(row[j] is not None for row in matrix)],'dimensions':[n,sum(all(row[j] is not None for row in matrix) for j in range(m))]},'complete_rows':{'rows':[i for i in range(n) if all(x is not None for x in matrix[i])],'columns':list(range(m)),'dimensions':[sum(all(x is not None for x in row) for row in matrix),m]}}
def extract(a,r):return [[a[i][j] for j in r['columns']] for i in r['rows']]
def deletion(a):
 if not a or not a[0]:return None
 return {'leave_one_source':[decomposition([row for k,row in enumerate(a) if k!=i]) for i in range(len(a))],'leave_one_key':[decomposition([[v for k,v in enumerate(row) if k!=j] for row in a]) for j in range(len(a[0]))]}
def describe(a):
 n=len(a);m=len(a[0]);mask=[[v is None for v in row] for row in a];missing=sum(sum(row) for row in mask);complete=missing==0
 def avg(v):
  kept=[float(x) for x in v if x is not None];return {'n':len(kept),'missing':len(v)-len(kept),'mean':math.fsum(kept)/len(kept) if kept else None}
 r=rectangles(a)
 for spec in r.values():
  b=extract(a,spec);spec.update(decomposition=decomposition(b,True),sensitivity=None if complete else deletion(b))
 return {'dimensions':[n,m],'missingness':mask,'missing':missing,'values':[[float(x) if x is not None else None for x in row] for row in a],'per_source':[avg(row) for row in a],'per_key':[avg([row[j] for row in a]) for j in range(m)],'complete':complete,'full':decomposition(a,True) if complete else None,'sensitivity':deletion(a) if complete else None,'rectangles':r}
def summary(records,n=4,m=32):
 matrices=parse(records,n,m);s={l:{metric:{v:describe(matrices[l][metric][v]) for v in VIEWS} for metric in METRICS} for l in LANGS}
 mix={};delta={}
 for metric in METRICS:
  mix[metric]={};delta[metric]={}
  for v in VIEWS:
   a=s['en'][metric][v]['full'];b=s['fi'][metric][v]['full'];mix[metric][v]=(a['mean']+b['mean'])/2 if a and b else None;delta[metric][v]=b['mean']-a['mean'] if a and b else None
 return {'status':'COMPLETE','strata':s,'pooled_mean_50_50':mix,'language_mean_contrast_fi_minus_en':delta}
def indices(n=4,m=32):
 out={}
 for l,seed in zip(LANGS,[679040001,679040002]):
  rng=random.Random(seed);out[l]=[{'rows':[rng.randrange(n) for _ in range(n)],'columns':[rng.randrange(m) for _ in range(m)]} for _ in range(2000)]
 return out

def bootstrap(matrices,draws):
 out={}
 for l in LANGS:
  out[l]={}
  for metric in METRICS:
   out[l][metric]={}
   for v in VIEWS:
    a=matrices[l][metric][v];outcomes=[]
    for ix in draws[l]:
     b=[[a[i][j] for j in ix['columns']] for i in ix['rows']];sel=rectangles(b);one={}
     for label,spec in sel.items():one[label]={'dimensions':spec['dimensions'],'decomposition':decomposition(extract(b,spec))}
     outcomes.append(one)
    out[l][metric][v]=outcomes
 return out

def intervals(raw):
 ans={}
 for l in LANGS:
  ans[l]={}
  for metric in METRICS:
   ans[l][metric]={}
   for v in VIEWS:
    ans[l][metric][v]={}
    for label in ['complete_columns','complete_rows']:
     draws=[x[label] for x in raw[l][metric][v]];est={}
     for f in ['mean',*COMPONENTS,*['fraction_'+c for c in COMPONENTS[1:]]]:
      vals=[]
      for x in draws:
       d=x['decomposition'];val=None if d is None else d['fractions'][f[9:]] if f.startswith('fraction_') else d[f]
       if val is not None:vals.append(val)
      vals.sort();est[f]={'defined':len(vals),'undefined':len(draws)-len(vals),'percentile95':[vals[max(0,math.ceil(len(vals)*p)-1)] if vals else None for p in [.025,.975]]}
     ans[l][metric][v][label]={'draws':len(draws),'dimensions_counts':dict(sorted(Counter('x'.join(map(str,x['dimensions'])) for x in draws).items())),'estimates':est}
 return ans

def table(z):
 if z['status']!='COMPLETE':return 'Status: '+z['status']+'\nReason: '+z.get('reason','')+'\n'
 header='|Language|Metric|Arm/contrast|Mean|Total|Source / key / interaction|Fractions S / K / I|Missing|\n|---|---|---|---:|---:|---|---|---:|\n';lines=[]
 def fmt(x):return 'undefined' if x is None else format(x,'.9g')
 for l in LANGS:
  for metric in METRICS:
   for v in VIEWS:
    z0=z['strata'][l][metric][v];d=z0['full'];items=[l,metric,v,fmt(d['mean']) if d else 'incomplete',fmt(d['total']) if d else 'undefined',' / '.join(fmt(d[c]) for c in COMPONENTS[1:]) if d else 'see rectangles',' / '.join(fmt(d['fractions'][c]) for c in COMPONENTS[1:]) if d else 'see rectangles',str(z0['missing'])];lines.append('|'+ '|'.join(items)+'|\n')
 return header+''.join(lines)
def report(records,destination,draws=None,n=4,m=32,boot=True,write_raw=True):
 destination=pathlib.Path(destination);z=summary(records,n,m);save(destination/'SUMMARY.json',z);(destination/'TABLES.md').write_text(table(load(destination/'SUMMARY.json')))
 raw=None
 if boot:
  draws=indices(n,m) if draws is None else draws;raw=bootstrap(parse(records,n,m),draws);save(destination/'BOOTSTRAP.json',intervals(raw))
  if write_raw:save(destination/'raw.json',raw)
 return z,raw
