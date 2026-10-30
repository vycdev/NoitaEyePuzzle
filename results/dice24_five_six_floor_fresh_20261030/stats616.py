import math,random,collections
from scipy.stats import binom,beta
ARMS=('DICE24','K0','DICE24_NULL','K0_NULL')
def pval(a,b):
 plus=sum(x and not y for x,y in zip(a,b));minus=sum(y and not x for x,y in zip(a,b));return {'plus':plus,'minus':minus,'p':float(binom.sf(plus-1,plus+minus,.5)) if plus+minus else 1.}
def ids(rows,expected=None):
 d={(r['trial'],r['id']):r for r in rows}
 if len(d)!=len(rows):raise ValueError('duplicate identity')
 if expected is not None and set(d)!=set(expected):raise ValueError('missing or unexpected identity')
 return d
def cp(n,k):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def tables(rows,B=10000):
 d=ids(rows);ts=sorted(set(t for t,a in d));ids(rows,[(t,a) for t in ts for a in ARMS]);valid=[t for t in ts if not any(d[t,a].get('FAIL') for a in ARMS)]
 groups={}
 for a in ARMS:
  for lang in ('en','fi','pooled'):
   v=[d[t,a] for t in ts if (lang=='pooled' or d[t,a]['language']==lang) and not d[t,a].get('FAIL')];k=f'{a}/{lang}';groups[k]={'n':len(v),'FAIL':sum(bool(d[t,a].get('FAIL')) for t in ts if lang=='pooled' or d[t,a]['language']==lang)}
   for f in ('J5','J6','C5','C6','gain'):
    s=sum(x[f] for x in v);groups[k][f]={'count':s,'interval':cp(len(v),s) if v else None}
   groups[k]['floors']={f:sum(x['floors'][f] for x in v) for f in ('passages','extras','closures','noncommuting','triangle_agreements','max_offsets')};groups[k]['offset_histogram']=dict(collections.Counter(str(x['max_offsets']) for x in v));groups[k]['support_histogram']=dict(collections.Counter(str(x['triangle_agreements']) for x in v));groups[k]['closure_UNKNOWN']=sum(x['closure_status']=='UNKNOWN' for x in v);groups[k]['undefined_E8']=sum(x['E8'] is None for x in v);groups[k]['undefined_occupancy']=sum(None in x['occupancy'][:2] for x in v)
   groups[k]['S2']=[x['S2'] for x in v];groups[k]['E8']=[x['E8'] for x in v];groups[k]['occupancy']=[x['occupancy'] for x in v];groups[k]['opportunities']=[x['opportunities'] for x in v]
 def primary(arm1,arm2,field):
  observed=[]; possible={(0,0)}
  for t in ts:
   a=d[t,arm1];b=d[t,arm2];aa=[False,True] if a.get('FAIL') else [a[field]];bb=[False,True] if b.get('FAIL') else [b[field]]
   if len(aa)==len(bb)==1:observed.append((aa[0],bb[0]))
   poss={(int(x and not y),int(y and not x)) for x in aa for y in bb};possible={(u+x,v+y) for u,v in possible for x,y in poss}
  z=pval([x for x,y in observed],[y for x,y in observed]); ps=[float(binom.sf(u-1,u+v,.5)) if u+v else 1. for u,v in possible]; diffs=[(u-v)/len(ts) for u,v in possible] if ts else [0]
  z.update(complete_pairs=len(observed),missing_pairs=len(ts)-len(observed),p_bounds=[min(ps,default=1.),max(ps,default=1.)],difference_bounds=[min(diffs),max(diffs)])
  return z
 p1=primary('DICE24','K0','gain');p2=primary('DICE24','DICE24_NULL','C5');ps=[p1['p'],p2['p']];order=sorted(range(2),key=lambda i:ps[i]);adj=[0.,0.];adj[order[0]]=min(1.,2*ps[order[0]]);adj[order[1]]=min(1.,max(adj[order[0]],ps[order[1]]));p1['adjusted']=adj[0];p2['adjusted']=adj[1]
 # Holm is coordinatewise monotone; simultaneous endpoint extremes bound adjusted p-values.
 def holm(p):
  order=sorted(range(2),key=lambda i:p[i]);z=[0.,0.];z[order[0]]=min(1.,2*p[order[0]]);z[order[1]]=min(1.,max(z[order[0]],p[order[1]]));return z
 lo=holm([p1['p_bounds'][0],p2['p_bounds'][0]]);hi=holm([p1['p_bounds'][1],p2['p_bounds'][1]])
 for i,z in enumerate((p1,p2)):z['adjusted_bounds']=[lo[i],hi[i]]

 effects={};rng=random.Random(616199999)
 for lang in ('en','fi','pooled'):
  sub=[t for t in valid if lang=='pooled' or d[t,'DICE24']['language']==lang]; strata=[[t for t in sub if d[t,'DICE24']['language']==l] for l in ('en','fi')];
  for label,fn in [('J5',lambda t:int(d[t,'DICE24']['J5'])-int(d[t,'K0']['J5'])),('J6',lambda t:int(d[t,'DICE24']['J6'])-int(d[t,'K0']['J6'])),('change',lambda t:int(d[t,'DICE24']['gain'])-int(d[t,'K0']['gain'])),('C5_original_null',lambda t:int(d[t,'DICE24']['C5'])-int(d[t,'DICE24_NULL']['C5'])),('C6_original_null',lambda t:int(d[t,'DICE24']['C6'])-int(d[t,'DICE24_NULL']['C6']))]:
   if not sub:effects[f'{lang}/{label}']=None;continue
   vals=sorted(sum(fn(rng.choice(s)) for s in strata for _ in s)/len(sub) for _ in range(B));effects[f'{lang}/{label}']={'mean':sum(fn(t) for t in sub)/len(sub),'interval':[vals[int(.025*B)],vals[int(.975*B)]]}
 return {'groups':groups,'primary':[p1,p2],'paired_effects':effects,'complete_blocks':len(valid),'total_blocks':len(ts)}
