"""Frozen row consumers. Finalizer always reads sealed state and repairs."""
from common764 import *
LABELS=['FAILED_CONTROL','INCOMPLETE','INSTRUMENT_WEAK','NO_ELIGIBLE_ARM','KILLED','NULL_REACHES','UNPOWERED_COHORT','CANDIDATE','PARTIAL','SURFACE_ONLY','NONE']
FLOORS=R.FLOORS
SCALARS=['S2','E8','R','J','M','Omega','Lc','b','within','d2_over_d1',*FLOORS]
def event(v):
 n=len(v);k=int(sum(v));return dict(count=k,n=n,exact95=interval(k,n))
def pair(x,y):
 assert len(x)==len(y);c=[0]*4
 for a,b in zip(x,y):c[2*bool(a)+bool(b)]+=1
 w,l=c[2],c[1];return dict(n=len(x),cells_00_01_10_11=c,wins=w,losses=l,p=float(binom.sf(w-1,w+l,.5))if w+l else 1.,reverse_p=float(binom.sf(l-1,w+l,.5))if w+l else 1.)
def sign(x):
 w=sum(v>0 for v in x);l=sum(v<0 for v in x);return dict(wins=w,losses=l,ties=sum(v==0 for v in x),p=float(binom.sf(w-1,w+l,.5))if w+l else 1.)
def join(rs,a,b,stage=None):
 by={(r['trial'],r['id']):r for r in rs};assert len(by)==len(rs),'duplicate join';ts=sorted({t for t,m in by if m==a}&{t for t,m in by if m==b})
 if b.endswith('_NULL'):assert len(ts)==sum(m==b for t,m in by),'unmatched null blocks'
 aa=[by[t,a]for t in ts];bb=[by[t,b]for t in ts]
 for x,y in zip(aa,bb):
  assert x['stage']==y['stage'] and x['language']==y['language'],'stage/language join';assert x['source_hash']==y['source_hash'],'source join'
  if stage:assert x['stage']==stage,'pilot pooled into main'
  if b.endswith('_NULL'):assert y['parent_hash']==x['packet_hash'],'unmatched parent packet hash'
 return aa,bb

def validate(rs,stage=None,expected=None):
 seen=set()
 for r in rs:
  k=r['trial'],r['id'];assert k not in seen,'duplicate row';seen.add(k)
  assert r['trial']>=764000000 and r['language']in ('en','fi')
  assert r['role_seal']==digest([r['trial'],r['id'],r['stage'],r['packet_hash']]),'arm swapped'
  assert stage is None or r['stage']==stage,'pilot pooled into main'
  assert r['gates']==R.gates(r)['gates'] and r['CM']==all(r['gates'].values()) and r['joint']==all(r['hits'].values())
  assert r['S2']==sum(r['lag'][:32]) and r['bins']==[sum(r['lag'][a:b])for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
  assert r['E8']==(sum(r['lag'][:8])/r['S2']if r['S2']else None)
  assert r['M']==r['R']-r['J']
  if 'surface'in r:assert abs(surfmetrics(r['surface'])['Lc']-r['Lc'])<1e-12,'wrong E or lag/mask'
 if expected is not None:assert seen==set(map(tuple,expected)),'allocation row counts'
 return dict(status='PASS',rows=len(rs))

def tables(rs):
 validate(rs);eye=load(P/'EYE_DESCRIPTIVE.json');groups={};comp={}
 for arm in sorted({r['id']for r in rs}):
  for lang in ('all','en','fi'):
   v=[r for r in rs if r['id']==arm and(lang=='all'or r['language']==lang)];cm=[r for r in v if r['CM']];z=dict(n=len(v),scalar={f:desc([r[f]for r in v if r.get(f)is not None])for f in SCALARS},bins=[desc([r['bins'][k]for r in v])for k in range(5)],event_bins=[desc([r['event_bins'][k]for r in v])for k in range(5)],events={f:event([r[f]for r in v])for f in ('joint','CM','CM_E','NOBIN')},floors={f:event([r['hits'][f]for r in v])for f in FLOORS},gates={f:event([r['gates'][f]for r in v])for f in v[0]['gates']},first_failure=dict(collections.Counter(r['first_failed']for r in v)),within_CM={f:dict(**desc([r[f]for r in cm]),T=t,inside=None if not cm else desc([r[f]for r in cm])['central95'][0]<=t<=desc([r[f]for r in cm])['central95'][1])for f,t in [('R',363),('J',111),('M',252)]},overshoot_against_T={f:dict(above=sum(r[f]>t for r in cm),equal=sum(r[f]==t for r in cm),below=sum(r[f]<t for r in cm))for f,t in [('R',363),('J',111),('M',252)]})
   z['Eye_midrank']={f:mid([r[f]for r in v if r.get(f)is not None],t)for f,t in [('S2',66),('E8',.227),('R',363),('J',111),('M',252),('Omega',60/132),('Lc',eye['Lc']),('b',eye['b']),('within',132),('d2_over_d1',eye['d2_over_d1'])]}
   z['Omega_two_sided_placement']=min(1.,2*min(z['Eye_midrank']['Omega'],1-z['Eye_midrank']['Omega']))if z['Eye_midrank']['Omega']is not None else None
   if 'surface'in v[0]:
    z['r_lag']=[dict(**desc([r['r_lag'][k]for r in v]),Eye_midrank=mid([r['r_lag'][k]for r in v],eye['r_lag'][k]))for k in range(5)]
    z['primaries']={}
    for p in V.PR:
     z['primaries'][p]={}
     for norm in ('E','Eu'):
      vals=[r['surface']['M']['primary'][p]['C']-r['surface']['M']['primary'][p]['Op']*(r['surface']['p2']if norm=='E'else r['u'])for r in v];et=eye['primaries'][p]['C']-eye['primaries'][p][norm]
      z['primaries'][p][norm]=dict(**desc(vals),Eye_midrank=mid(vals,et))
    z['composite']=dict(**desc([r['composite']for r in v]),Eye_midrank=mid([r['composite']for r in v],eye['frozen_composite']))
    z['exact_mask_report_only']=event([r['mask_exact']for r in v])
   groups[arm+'/'+lang]=z
 for arm in sorted({r['id']for r in rs if not r['control']and r['id']not in ('K0','R_6_3')}):
  for other in ('K0','R_6_3',arm+'_NULL'):
   for lang in ('all','en','fi'):
    sub=[r for r in rs if lang=='all'or r['language']==lang];aa,bb=join(sub,arm,other)
    if not aa:continue
    cells={}
    for a,b in itertools.product((False,True),repeat=2):
     pairs=[(x,y)for x,y in zip(aa,bb)if x['gates']['S2_band']==a and y['gates']['S2_band']==b];cells[str(int(a))+str(int(b))]=dict(n=len(pairs),CM=pair([x['CM']for x,y in pairs],[y['CM']for x,y in pairs]))
    comp[arm+':'+other+'/'+lang]=dict(events={f:pair([r[f]for r in aa],[r[f]for r in bb])for f in ('CM','CM_E','NOBIN','joint')},common_S2_band_2x2=cells,paired_J_difference=desc([x['J']-y['J']for x,y in zip(aa,bb)]))
 return dict(groups=groups,comparisons=comp,rows=len(rs),intervals='Exact95 Clopper-Pearson for rates; central95 nearest-rank and exact distribution-free median95 order statistics. Zero is a bound, not a rate estimate.')
def render(tabs,labels=None):
 lines=['Labels: '+canon(labels or {}),'','|Cell|n|S2|E8|five raw bins|J|five floors|joint|CM exact95|','|---|---:|---|---|---|---|---|---:|---|']
 for k,z in tabs['groups'].items():
  if not k.endswith('/all'):continue
  def f(q):return str(q['median'])+' '+str(q['median_exact95'])
  lines.append('|'+ '|'.join([k,str(z['n']),f(z['scalar']['S2']),f(z['scalar']['E8']),';'.join(f(q)for q in z['bins']),f(z['scalar']['J']),str([z['floors'][q]['count']for q in FLOORS]),str(z['events']['joint']['count']),str(z['events']['CM']['count'])+'/'+str(z['n'])+' '+str(z['events']['CM']['exact95'])])+'|')
 return '\n'.join(lines)+'\n'
def save_tables(prefix,tabs,base=P):save(prefix+'_TABLES.json',tabs,base);(base/(prefix+'_TABLES.md')).write_text(render(tabs))

def seal(ledger,base=P):
 ledger['repairs']=load(P/'REPAIRS.json');save('CONTROL_LEDGER.json',ledger,base);save('CONTROL_STATE_SEAL.json',dict(ledger_sha256=sha(base/'CONTROL_LEDGER.json'),repair_sha256=digest(ledger['repairs'])),base)
def state(base=P):
 x=load(base/'CONTROL_LEDGER.json');ss=load(base/'CONTROL_STATE_SEAL.json');assert ss['ledger_sha256']==sha(base/'CONTROL_LEDGER.json') and ss['repair_sha256']==digest(x['repairs']),'unsealed state'
 if base==P:assert x['repairs']==load(P/'REPAIRS.json'),'fixture repair default forbidden'
 return x

def decision(s,d):
 r=s['repairs'];ok=s['controls_pass']and len(r['postblock_no_value'])<=2 and len(r['wrong_value_logic'])<=2 and len(r['formatting'])<=3
 if not ok:return 'FAILED_CONTROL'
 if not s['complete']:return 'INCOMPLETE'
 if not s['instrument_pass']:return 'INSTRUMENT_WEAK'
 if not s['menu']:return 'NO_ELIGIBLE_ARM'
 if d['killed']:return 'KILLED'
 if d['null_count']>=1 and d['vs_null']>=.01:return 'NULL_REACHES'
 if not s['powered']:return 'UNPOWERED_COHORT'
 above=all(d[k]<.01 for k in ('vs_K0','vs_R_6_3','vs_null'))
 if above and d['T_inside']and abs(d['E8']-.227)<=.10 and not d['Omega_out']:return 'CANDIDATE'
 if above:return 'PARTIAL'
 if 45<=d['S2']<=95 and d['surface_inside']and d['surface_baselines_out']and not(d['vs_K0']<.01 and d['vs_R_6_3']<.01):return 'SURFACE_ONLY'
 return 'NONE'

def catalog_guard(s,path=P/'CATALOG.json'):
 assert sha(path)==s['catalog_sha256'],'family assigned after main'

def finalizer(rs,arms,base=P,stage='main'):
 s=state(base);assert all(q['status']=='DONE'for q in s['items'].values()if q['role']=='VERDICT'),'unfinished verdict checklist'
 if base==P and s.get('catalog_sha256'):catalog_guard(s)
 valid=validate(rs,stage=stage)if rs else dict(status='NOT_APPLICABLE_EMPTY_MENU',rows=0);tab=tables(rs)if rs else dict(groups={},comparisons={},rows=0);out={};eye=load(P/'EYE_DESCRIPTIVE.json')['Lc']
 for arm in arms or ['NO_ARM']:
  if arm=='NO_ARM':d=dict(killed=False,null_count=0,vs_null=1.,vs_K0=1.,vs_R_6_3=1.,T_inside=False,E8=0,S2=0,Omega_out=False,surface_inside=False,surface_baselines_out=False)
  else:
   g=tab['groups'][arm+'/all'];d=dict(killed=arm in s['killed'],null_count=tab['groups'].get(arm+'_NULL/all',{}).get('events',{}).get('CM',{}).get('count',0),T_inside=all(z['inside']is True for z in g['within_CM'].values()),E8=g['scalar']['E8']['median'],S2=g['scalar']['S2']['median'],Omega_out=g['Omega_two_sided_placement']<=.02,surface_inside=g['scalar']['Lc']['central95'][0]<=eye<=g['scalar']['Lc']['central95'][1],surface_baselines_out=all(not(tab['groups'][a+'/all']['scalar']['Lc']['central95'][0]<=eye<=tab['groups'][a+'/all']['scalar']['Lc']['central95'][1])for a in ('K0','R_6_3')))
   for key,other in [('vs_K0','K0'),('vs_R_6_3','R_6_3'),('vs_null',arm+'_NULL')]:d[key]=tab['comparisons'].get(arm+':'+other+'/all',{}).get('events',{}).get('CM',{}).get('p',1.)
  out[arm]=dict(label=decision(s,d),primitives=d)
 return dict(cells=out,state=s,validation=valid,table_sha256=digest(tab))

def kills(rs,arms,demoted=()):
 out={}
 for arm in arms:
  aa,bb=join(rs,arm,'K0');assert aa
  m=lambda v:statistics.median(v);aJ5=sum(r['joint']for r in aa);bJ5=sum(r['joint']for r in bb);pp=pair([r['joint']for r in bb],[r['joint']for r in aa]);omega=[r['Omega']for r in aa if r['Omega']is not None];rank=mid(omega,60/132);placement=2*min(rank,1-rank)
  raw=dict(NO_DOUBLE_KILL=any(r['doubles']for r in aa),BAND_KILL=not(45<=m(r['S2']for r in aa)<=95),MAP_KILL=m(r['J']-s['J']for r,s in zip(aa,bb))< -10,FLOOR_KILL=aJ5<bJ5/2 and pp['p']<.01,GAP_KILL=placement<=.02)
  out[arm]=dict(raw=raw,binding={k:v for k,v in raw.items()if k not in demoted},killed=any(v for k,v in raw.items()if k not in demoted),demoted=list(demoted),S2=m(r['S2']for r in aa),J_paired_gap=m(r['J']-s['J']for r,s in zip(aa,bb)),J5=[aJ5,bJ5],FLOOR_KILL_p=pp['p'],Omega_placement=placement,one_point_boundary=dict(S2_lower_distance=m(r['S2']for r in aa)-45,S2_upper_distance=95-m(r['S2']for r in aa),J_gap_limit_distance=m(r['J']-s['J']for r,s in zip(aa,bb))+10))
 return out
