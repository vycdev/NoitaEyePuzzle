"""Separate depth and table consumer using explicit leave-one-out sorting."""
import bisect,collections,json,math,pathlib
from depth673 import H
from report673 import SCOPES,ARMS

def depth2(target,ref):
 n=len(ref)
 if n<2:return {'n_reference':n,'undefined':True}
 def convert(x):return math.inf if x=='INF' else x
 cols={f:sorted(convert(r[f]) for r in ref if r[f] is not None) for f in H}
 def limits(f,remove=None,exclude=False):
  a=cols[f];N=len(a)-(exclude and remove is not None)
  if not N:return (None,None)
  ix=bisect.bisect_left(a,convert(remove)) if exclude and remove is not None else len(a)
  def at(p):
   k=max(0,math.ceil(p*N)-1);return a[k+(ix<=k)]
  return at(.025),at(.975)
 def outside(x,b):return x is None or b[0] is not None and (convert(x)<b[0] or convert(x)>b[1])
 bands={f:limits(f) for f in H};bad=[f for f in H if outside(target[f],bands[f])];counts=[]
 for r in ref:counts.append(sum(outside(r[f],limits(f,r[f],True)) for f in H))
 c=len(bad);p=(sum(x>c for x in counts)+.5*sum(x==c for x in counts))/n
 ser=lambda x:'INF' if x==math.inf else x
 return {'n_reference':n,'count':c,'p':p,'outliers':bad,'bands':{f:[ser(x) for x in bands[f]] for f in H},'reference_count_distribution':dict(sorted(collections.Counter(map(str,counts)).items())),'rank_resolution':.5/n}
def placement2(target,rows):
 return {s:{a:depth2(target,[r for r in rows if r['id']==a and r['group_corner'] and (s=='all' or r['language']==s)]) for a in ARMS} for s in SCOPES}
def rebuild(rows,indices):
 import numpy as np
 floor=('passages','extras','closures','noncommuting','triangle_agreements')
 def q(v,p):
  a=sorted(math.inf if x=='INF' else x for x in v if x is not None)
  if not a:return None
  x=a[max(0,math.ceil(p*len(a))-1)];return 'INF' if x==math.inf else x
 def describe(vals):return {'n':len(vals),'missing':sum(x is None for x in vals),'infinite':sum(x=='INF' for x in vals),'q025':q(vals,.025),'median':q(vals,.5),'q975':q(vals,.975)}
 scopes={}
 for s in SCOPES:
  scopes[s]={}
  for a in ARMS:
   r=[x for x in rows if x['id']==a and (s=='all' or x['language']==s)];c=[x for x in r if x['group_corner']]
   scopes[s][a]={'n':len(r),'books':dict(sorted(collections.Counter(str(x['book']['id']) for x in r).items())),'floor_hits':{f:sum(x['hits'][f] for x in r) for f in floor},'joint':sum(x['joint'] for x in r),'corners':len(c),'doubles':sum(x['doubles'] for x in r),'conflicts':sum(x['triangle_failures']>0 for x in r),'UNKNOWN':sum(x['closure_status']=='UNKNOWN' for x in r),'features':{f:{'overall':describe([x[f] for x in r]),'corners':describe([x[f] for x in c])} for f in (*H,'S2')}}
 groups=collections.defaultdict(dict)
 for r in rows:groups[r['trial']][r['id']]=r
 strata=collections.defaultdict(list)
 for t in sorted(groups):
  r=groups[t]['R_8_0'];strata[r['language'],r['book']['id']].append(t)
 paired={}
 for s in SCOPES:
  paired[s]={}
  for f in ('joint','group_corner'):
   strata_s=[(k,ts) for k,ts in sorted(strata.items()) if s=='all' or k[0]==s];n=sum(len(ts) for _,ts in strata_s)
   if not n:paired[s][f]=None;continue
   total=np.zeros(2000,dtype=int);obs=0
   for (l,b),ts in strata_s:
    dif=np.array([int(groups[t]['R_8_0'][f])-int(groups[t]['K0'][f]) for t in ts]);obs+=int(sum(dif));total+=dif[np.array(indices[f'{l}:{b}'])].sum(axis=1)
   paired[s][f]={'n':n,'difference':obs/n,'bootstrap95':[float(x) for x in np.quantile(total/n,[.025,.975])],'resamples':2000,'method':'paired blocks within fixed language/book strata; conditional on these nine books'}
 return {'scopes':scopes,'paired':paired}
def render(z):
 lines=['|Scope|Arm|n|Five floor hits P/X/C/NC/T|J5|C5|Doubles|Conflicts|UNKNOWN|','|---|---|---:|---|---:|---:|---:|---:|---:|']
 for s in SCOPES:
  for a in ARMS:
   x=z['scopes'][s][a];lines.append(f"|{s}|{a}|{x['n']}|"+'/'.join(str(x['floor_hits'][f]) for f in ('passages','extras','closures','noncommuting','triangle_agreements'))+f"|{x['joint']}|{x['corners']}|{x['doubles']}|{x['conflicts']}|{x['UNKNOWN']}|")
 lines+=['','|Scope|Arm|Feature|All q2.5/median/q97.5|Corner q2.5/median/q97.5|Missing all/corner|INF all/corner|','|---|---|---|---|---|---|---|']
 for s in SCOPES:
  for a in ARMS:
   for f,v in z['scopes'][s][a]['features'].items():
    x=v['overall'];y=v['corners'];lines.append('|'+ '|'.join([s,a,f,'/'.join(str(x[k]) for k in ('q025','median','q975')),'/'.join(str(y[k]) for k in ('q025','median','q975')),f"{x['missing']}/{y['missing']}",f"{x['infinite']}/{y['infinite']}"])+'|')
 lines+=['','|Scope|Contrast|Paired difference|Bootstrap 95%|','|---|---|---:|---|']
 for s in SCOPES:
  for f,x in z['paired'][s].items():lines.append('|'+ '|'.join(map(str,[s,f,x['difference'] if x else None,x['bootstrap95'] if x else None]))+'|')
 return '\n'.join(lines)+'\n'
