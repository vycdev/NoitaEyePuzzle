#!/usr/bin/env python3
"""Independent consumer of compact measurements; no producer reducers."""
import collections, json, math, pathlib
from scipy.stats import beta
D=pathlib.Path(__file__).resolve().parent
ORDER=('K0','R_6_3','R_8_0','R_6_2','R_4_3')
def interval(k,n,alpha=.05):return [float(beta.ppf(alpha/2,k,n-k+1)) if k else 0.,float(beta.ppf(1-alpha/2,k+1,n-k)) if k<n else 1.]
def q(v,p):
 a=sorted(x for x in v if x is not None)
 return a[max(0,min(len(a)-1,math.ceil(p*len(a))-1))] if a else None
def qs(v):return {name:q(v,p) for name,p in (('min',0),('q025',.025),('q25',.25),('median',.5),('q75',.75),('q975',.975),('max',1))}
def summarize(rows):
 result={}
 for scope in ('all','en','fi'):
  result[scope]={}
  for arm in ORDER:
   v=[r for r in rows if r['id']==arm and (scope=='all' or r['language']==scope)]
   if not v:continue
   n=len(v);corn=[r for r in v if r['group_corner']]
   x={'n':n,'books':dict(collections.Counter(str(r['book']['id']) for r in v)),'doubles':sum(r['doubles'] for r in v),'groups_with_doubles':sum(r['doubles']>0 for r in v),'features':{f:{'overall':qs([r[f] for r in v]),'corners':qs([r[f] for r in corn])} for f in ('J','R','M','S2','E8')},'pooled_passage_lengths':dict(sum((collections.Counter(r['passage_histogram']) for r in v),collections.Counter())),'pooled_component_sizes':dict(sum((collections.Counter(r['component_histogram']) for r in v),collections.Counter()))}
   for field in ('joint','group_corner','E','point','R_alone','J_alone','M_alone','run13'):
    k=sum(bool(r[field]) for r in v);x[field]={'count':k,'n':n,'exact95':interval(k,n),'zero_is':'Upper confidence bound; no population zero claim' if k==0 else None}
   ncorner=len(corn);k=sum(r['J_alone'] for r in corn);x['J_at_or_above_within_corners']={'count':k,'n':ncorner,'exact95':interval(k,ncorner) if ncorner else None}
   result[scope][arm]=x
 return result
def table(z):
 lines=['|Scope|Arm|n|Joints|Corners (95%)|E (95%)|Point alone|R/J/M alone|J high within corners|S2 median|E8 median|13-runs|Doubles|','|---|---|---:|---:|---|---|---:|---|---|---:|---:|---:|---:|']
 def fmt(x):return str(x['count'])+' ['+', '.join(f'{a:.8g}' for a in x['exact95'])+']'
 for s in ('all','en','fi'):
  for a in ORDER:
   if a not in z[s]:continue
   r=z[s][a];vals=[s,a,r['n'],r['joint']['count'],fmt(r['group_corner']),fmt(r['E']),r['point']['count'],'/'.join(str(r[f+'_alone']['count']) for f in ('R','J','M')),str(r['J_at_or_above_within_corners']['count'])+'/'+str(r['group_corner']['count']),r['features']['S2']['overall']['median'],r['features']['E8']['overall']['median'],r['run13']['count'],r['doubles']];lines.append('|'+'|'.join(map(str,vals))+'|')
 return '\n'.join(lines)+'\n'
def quantiles(z):
 lines=['|Scope|Arm|Feature|Overall min /2.5% /median /97.5% /max|Within corners min /2.5% /median /97.5% /max|','|---|---|---|---|---|']
 for s in ('all','en','fi'):
  for a in ORDER:
   if a not in z[s]:continue
   for f,v in z[s][a]['features'].items():lines.append('|'+'|'.join([s,a,f,*[' / '.join(str(v[part][p]) for p in ('min','q025','median','q975','max')) for part in ('overall','corners')]])+'|')
 return '\n'.join(lines)+'\n'
def verdicts(rows,status=None):
 from scipy.stats import binom
 index={(r['id'],r['trial']):r for r in rows};assert len(index)==len(rows)
 def match(left,right,field,keys):
  combos=collections.Counter((bool(left[t][field]),bool(right[t][field])) for t in keys)
  w=combos[True,False];l=combos[False,True];m=w+l
  return {'wins':w,'losses':l,'both':combos[True,True],'neither':combos[False,False],'zero_discordance':not m,'ties':len(keys)-m,'n':len(keys),'p':float(binom.sf(w-1,m,.5)) if m else 1.}
 result={}
 for scope in ('all','en','fi'):
  parts={a:{t:r for (a0,t),r in index.items() if a0==a and (scope=='all' or r['language']==scope)} for a in ORDER}
  K=parts['K0'];R=parts['R_6_3'];assert K and K.keys()==R.keys()
  main=match(K,R,'E',sorted(K));kn=len(K);ke=sum(r['E'] for r in K.values());rn=sum(r['E'] for r in R.values());arms=[]
  for arm in ('R_6_3','R_6_2','R_4_3'):
   x=parts[arm];ts=sorted(K.keys()&x.keys())
   if not ts:continue
   e=sum(x[t]['E'] for t in ts);test=match(x,K,'group_corner',ts)
   arms.append({'arm':arm,'n':len(ts),'E':e,'K0_full_E':ke,'K0_full_n':kn,'corner_test':test,'qualifies':e>=4 and e*kn>=ke*len(ts) and test['p']<.01})
  eligible=[a['arm'] for a in arms if a['qualifies']];below=main['p']<.01
  v=status if status in ('FAILED_CONTROL','UNPOWERED','DEFINITION_ARTEFACT') else ('REPAIRED' if eligible else 'TENSION_HOLDS') if below else ('NO_TENSION' if rn>=4 else 'INCONCLUSIVE')
  kl,kh=interval(ke,kn,.025);rl,rh=interval(rn,len(R),.025)
  estimate=ke/kn/(rn/len(R)) if rn else ('INF' if ke else None)
  result[scope]={'verdict':v,'repair_arm':eligible[0] if v=='REPAIRED' else None,'paired':main,'arms':arms,'ratio':{'estimate':estimate,'interval':[kl/rh if rh else 'INF',kh/rl if rl else 'INF']}}
 return result
