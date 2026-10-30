#!/usr/bin/env python3
"""Independent aggregate and paired-bootstrap consumer of saved red-team rows."""
import collections,random,json,sys
import numpy as np
from census import D,T
B=list(T)+['J5','J6','C5','C6']; M=['S2','E8','selected_fraction','agreement_nat','agreement_indep','coverage16','coverage24','coverage32']+['bin'+str(i) for i in range(1,6)]; PAIRS=[(90,95),(95,98),(98,100),(90,100)]
def val(r,k):
 if k in T:return r['hits'][k]
 if k.startswith('coverage'):return r['coverage'][k[8:]]['rate']
 if k.startswith('bin'):return r['bins'][int(k[3:])-1]['rate']
 return r[k]
def summary(rows):
 out={'n':len(rows)}
 for k in B:
  v=[val(r,k) for r in rows];out[k]={s:sum(x is y for x in v) for s,y in [('pass',True),('fail',False),('unknown',None)]}
 for k in M:
  v=[val(r,k) for r in rows];v2=[x for x in v if x is not None];out[k]={'mean':sum(v2)/len(v2) if v2 else None,'undefined':len(v)-len(v2)}
 out['occupancy']=[]
 for i in range(5):
  n=sum(r['bins'][i]['opportunities'] for r in rows);h=sum(r['bins'][i]['count'] for r in rows);out['occupancy'].append(dict(count=h,opportunities=n,rate=h/n if n else None,undefined=sum(r['bins'][i]['rate'] is None for r in rows)))
 out['triangle_conflicts']=[r['trial'] for r in rows if r['graph']['triangle_failures']];out['closure_status']=dict(collections.Counter(r['graph']['closure_status'] for r in rows));return out
def build(rows,required=64,control='PASS',runtime='PASS',validation='PASS'):
 ids=sorted({r['trial'] for r in rows});idx={(r['trial'],r['dose']):r for r in rows}
 if len(idx)!=len(rows):raise ValueError('duplicate trial/dose')
 status='FAILED_CONTROL' if control!='PASS' or validation!='PASS' else 'UNPOWERED_RUNTIME' if runtime!='PASS' else 'MISSING_MAIN' if len(ids)!=required or set(idx)!={(t,q) for t in ids for q in D} else 'COMPLETE_DESCRIPTIVE'
 out=dict(verdict=status,n=len(ids),expected=required,doses=list(D),curves={},contrasts={},gaining_J5={},reversals={},bootstrap={'draws':2000,'seed':653100001,'unit':'whole block retaining all four doses; within language and modulo-nine book strata; percentile 95%; paired undefined values omitted and counted','descriptive':True})
 for group in ('all','en','fi'):
  selected=[t for t in ids if group=='all' or next(r['language'] for r in rows if r['trial']==t)==group];out['curves'][group]={str(q):summary([r for r in rows if r['dose']==q and r['trial'] in selected]) for q in D};out['contrasts'][group]={}
  weights=None
  if selected and all((t,q) in idx for t in selected for q in D):
   strata=collections.defaultdict(list)
   for t in selected:strata[idx[t,90]['language'],t%9].append(t)
   rng=random.Random(653100001);pos={t:i for i,t in enumerate(selected)};weights=np.zeros((2000,len(selected)))
   for draw in range(2000):
    for members in strata.values():
     for _ in members:weights[draw,pos[rng.choice(members)]]+=1
  for a,b in PAIRS:
   common=[t for t in selected if (t,a) in idx and (t,b) in idx];item={}
   for k in B+M:
    known=[t for t in common if val(idx[t,a],k) is not None and val(idx[t,b],k) is not None];unknown=[t for t in common if t not in known];delta=[float(val(idx[t,b],k))-float(val(idx[t,a],k)) for t in known];ci=None
    if delta and weights is not None:
     w=weights[:,[selected.index(t) for t in known]];den=w.sum(axis=1);num=(w*np.asarray(delta)[None,:]).sum(axis=1);ci=[float(x) for x in np.quantile(num[den>0]/den[den>0],[.025,.975],method='linear')]
    x=dict(n=len(known),unknown_ids=unknown,mean_change=sum(delta)/len(delta) if delta else None,ci95=ci)
    if k in B:
     for label,old,new in [('gained_ids',False,True),('lost_ids',True,False),('stable_pass_ids',True,True),('stable_fail_ids',False,False)]:x[label]=[t for t in known if val(idx[t,a],k) is old and val(idx[t,b],k) is new]
    item[k]=x
   out['contrasts'][group][f'{a}-{b}']=item
 for a,b in PAIRS:
  key=f'{a}-{b}';out['gaining_J5'][key]=[]
  for t in out['contrasts']['all'][key]['J5']['gained_ids']:
   x,y=idx[t,a],idx[t,b]
   def margins(r):return {k:r['graph'][k]-v for k,v in T.items()}|{'triangle_conflicts':r['graph']['triangle_failures'],'closure_status':r['graph']['closure_status']}
   out['gaining_J5'][key].append(dict(trial=t,language=x['language'],book_index=t%9,all_changing_floor_predicates={k:[x['hits'][k],y['hits'][k]] for k in T if x['hits'][k]!=y['hits'][k]},before_margins=margins(x),after_margins=margins(y)))
  out['reversals'][key]={k:out['contrasts']['all'][key][k]['lost_ids'] for k in B}
 out['books']={str(i):{str(q):summary([r for r in rows if r['trial']%9==i and r['dose']==q]) for q in D} for i in range(9)}
 return out
def markdown(t):
 a=['# Independent step 675 paired census',f"Status: {t['verdict']}",'','| group | dose | n | J5 | J6 | C5 | C6 |','|---|---:|---:|---:|---:|---:|---:|']
 for group,curves in t['curves'].items():
  for q,v in curves.items():a.append('| '+group+' | '+q+' | '+str(v['n'])+' | '+' | '.join(str(v[k]['pass']) for k in ('J5','J6','C5','C6'))+' |')
 a+=['','| contrast | J5 gain / loss / unknown | paired change and 95% interval |','|---|---|---|']
 for k,v in t['contrasts']['all'].items():
  x=v['J5'];a.append(f"| {k} | {len(x['gained_ids'])} / {len(x['lost_ids'])} / {len(x['unknown_ids'])} | {x['mean_change']} {x['ci95']} |")
 return '\n'.join(a)+'\n'
