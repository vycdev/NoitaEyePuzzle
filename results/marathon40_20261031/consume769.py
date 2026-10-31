"""Production row validator, joins, table reducer and ordered sealed-state finalizer."""
from base769 import *
LABELS=read(D/'PROTOCOL.json')['labels'];REFS=['K0_W1','K0_F1','R_6_3_W2','TWIN41_W2'];BUILT=read(D/'PROTOCOL.json')['built']
def validate(rs,stage=None,expected=None):
 seen=set()
 for r in rs:
  k=r['trial'],r['id'];assert k not in seen,'duplicate row';seen.add(k);assert r['id'].removesuffix('_NULL')in BUILT+REFS
  assert stage is None or r['stage']==stage,'pilot pooled into main'
  assert r['role_seal']==digest([r['trial'],r['id'],r['stage'],r['packet_hash']]),'arm swapped within block'
  arm=r['id'].removesuffix('_NULL');dial=arm.split('_')[-1]if arm in REFS else'W2';w=1 if dial in['W1','F1']else 2;mode='F4'if dial=='F1'else'unfenced'
  assert(r['w'],r['mode'],r['plan_hash'])==(w,mode,B.plan_hash(w,mode)),'reference dial changed'
  ss=r['component_sizes'];assert ss==sorted(ss)and all(x>1 for x in ss),'singleton contamination'
  assert(r['R'],r['J'],r['M'])==(sum(ss),len(ss),sum(ss)-len(ss));assert r['class_histogram']=={str(k):v for k,v in collections.Counter(ss).items()}
  assert r['bins']==[sum(r['lag'][a:b])for a,b in[(0,4),(4,8),(8,16),(16,32),(32,64)]]and r['S2']==sum(r['lag'][:32])
  assert r['E8']==(sum(r['lag'][:8])/r['S2']if r['S2']else None)
  z=augment(r)
  for f in['largest','n5',*EVENTS,'gates','hits','first_failed']:assert canon(r[f])==canon(z[f]),('wrong counter/gate',f)
 if expected is not None:assert dict(collections.Counter(r['id']for r in rs))==expected,'row allocation counts'
 return dict(rows=len(rs),status='PASS')

def join(rs,a,b,strict=False):
 by={(r['trial'],r['id']):r for r in rs};assert len(by)==len(rs),'duplicate join';ta={t for t,x in by if x==a};tb={t for t,x in by if x==b};ts=sorted(ta&tb)
 if b==a+'_NULL':assert tb<=ta,'unmatched null trial'
 if strict:assert ta==tb,'unmatched blocks'
 aa=[by[t,a]for t in ts];bb=[by[t,b]for t in ts]
 for x,y in zip(aa,bb):
  assert x['index']==y['index']and x['stage']==y['stage']and x['language']==y['language']and x['book']==y['book'],'pair identity mismatch'
  if(x['w'],x['mode'])==(y['w'],y['mode']):assert x['source_hash']==y['source_hash'],'wrong source'
  if b==a+'_NULL':assert y['parent_hash']==x['packet_hash'],'unmatched null parent'
 return aa,bb

def mid(v,t):return(sum(x<t for x in v)+.5*sum(x==t for x in v))/len(v)if v else None

def tables(rs,stage=None):
 validate(rs,stage);groups={};pairs={};scalars=['S2','E8','R','J','M','largest','n5','histogram_distance','Omega',*FLOORS]
 for arm in sorted({r['id']for r in rs}):
  for lang in['all','en','fi']:
   v=[r for r in rs if r['id']==arm and(lang=='all'or r['language']==lang)]
   if not v:continue
   z=summary(v);z['scalar']={f:describe([r[f]for r in v if r.get(f)is not None])for f in scalars};z['floors']={f:event([r['hits'][f]for r in v])for f in FLOORS};z['event_bins']=[describe([r['event_bins'][k]for r in v])for k in range(5)];z['rank_bins']=[describe([r['rank_bins'][k]for r in v])for k in range(5)];z['histogram']={str(k):describe([r['class_histogram'].get(str(k),0)for r in v])for k in sorted({int(k)for r in v for k in r['class_histogram']})};z['closure_status']=dict(collections.Counter(r['closure_status']for r in v));cm=[r for r in v if r['CM5']]
   z['within_CM5']={f:dict(**describe([r[f]for r in cm]),T=t,inside=None if not cm else min(r[f]for r in cm)<=t<=max(r[f]for r in cm))for f,t in[('R',363),('J',111),('M',252)]}
   for f,t in[('R',363),('J',111),('M',252)]:
    d=z['within_CM5'][f];d['inside']=d['central95'][0]<=t<=d['central95'][1]if cm else False
   targets={'S2':66,'E8':.227,'R':363,'J':111,'M':252,'largest':5,'n5':18,'histogram_distance':0,'Omega':60/132,'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
   z['Eye_midrank']={f:mid([r[f]for r in v if r.get(f)is not None],t)for f,t in targets.items()};rank=z['Eye_midrank']['Omega'];z['Omega_placement']=2*min(rank,1-rank)if rank is not None else 0.;z['overshoot_against_T']={f:dict(above=sum(r[f]>t for r in cm),equal=sum(r[f]==t for r in cm),below=sum(r[f]<t for r in cm))for f,t in[('R',363),('J',111),('M',252)]};groups[arm+'/'+lang]=z
 arm_pairs=[(a,b)for a in BUILT for b in REFS[:3]+[a+'_NULL']]+[('K0_W1','R_6_3_W2'),('K0_F1','R_6_3_W2'),('TWIN41_W2','R_6_3_W2')]
 for a,b in arm_pairs:
  for lang in['all','en','fi']:
   sub=[r for r in rs if lang=='all'or r['language']==lang];aa,bb=join(sub,a,b)
   if not aa:continue
   cc={}
   for x,y in itertools.product([False,True],repeat=2):
    vv=[(p,q)for p,q in zip(aa,bb)if p['gates']['S2_band']==x and q['gates']['S2_band']==y];cc[str(int(x))+str(int(y))]=dict(n=len(vv),CM5=paired([p['CM5']for p,q in vv],[q['CM5']for p,q in vv]))
   pairs[a+':'+b+'/'+lang]=dict(events={f:paired([p[f]for p in aa],[q[f]for q in bb])for f in EVENTS},common_S2_band_2x2=cc,paired_J_gap=describe([p['J']-q['J']for p,q in zip(aa,bb)]))
 return dict(rows=len(rs),groups=groups,comparisons=pairs,intervals='Exact95 Clopper-Pearson for event probabilities; exact distribution-free order-statistic median95; central95 is distribution placement. Zero is an upper bound. Language rows qualify pooled labels, not gates.')

def decision(s,d):
 if not s['controls_done']or s['failed_control']or s['logic_repairs']>2 or s['no_value_repairs']>2 or s['formatting_repairs']>3:return'FAILED_CONTROL'
 if not s['complete']:return'INCOMPLETE'
 if not s['instrument']:return'INSTRUMENT_WEAK'
 if not s['eligible']:return'NO_ELIGIBLE_ARM'
 if d['killed']:return'KILLED'
 if d['null_CM5']>=1 and d['CM5_p'][-1]>=.01:return'NULL_REACHES'
 if not s['powered']:return'UNPOWERED_COHORT'
 aboveF=all(p<.01 for p in d['CM5F_p']);above=all(p<.01 for p in d['CM5_p'])
 if aboveF and d['T_inside']and abs(d['E8']-.227)<=.10 and not d['Omega_out']:return'CANDIDATE'
 if above:return'PARTIAL'
 if 45<=d['S2']<=95 and d['bin1']<=6 and d['RUN5_p']<.01 and not above:return'RUN_ONLY'
 return'NONE'

def finalizer(rs,arms,stage=None):
 s=state();validate(rs,stage)
 if s.get('catalog_sha256'):assert sha(D/'CATALOG.json')==s['catalog_sha256'],'family assigned after main'
 z=tables(rs,stage)if rs else dict(groups={},comparisons={},rows=0);out={}
 for a in arms or['NO_ARM']:
  if a=='NO_ARM':d=dict(killed=False,null_CM5=0,CM5_p=[1]*4,CM5F_p=[1]*4,T_inside=False,E8=0.,S2=0,bin1=0,Omega_out=True,RUN5_p=1.)
  else:
   g=z['groups'][a+'/all'];cmp=z['comparisons'];d=dict(killed=a in s.get('killed',[]),null_CM5=z['groups'].get(a+'_NULL/all',{}).get('events',{}).get('CM5',{}).get('count',0),T_inside=all(x['inside']for x in g['within_CM5'].values()),E8=g['scalar']['E8']['median'],S2=g['scalar']['S2']['median'],bin1=g['raw_bins'][0]['median'],Omega_out=g['Omega_placement']<=.02,RUN5_p=cmp.get(a+':R_6_3_W2/all',{}).get('events',{}).get('RUN5',{}).get('p_R',1.))
   for f in['CM5','CM5F']:d[f+'_p']=[cmp.get(a+':'+b+'/all',{}).get('events',{}).get(f,{}).get('p_R',1.)for b in REFS[:3]+[a+'_NULL']]
  out[a]=dict(label=decision(s,d),primitives=d)
 twin=z['comparisons'].get('TWIN41_W2:R_6_3_W2/all');tl='NOT_RUN'if twin is None else'TWIN_REPLICATES'if twin['events']['CM']['p_R']<.01 else'TWIN_NOT_SHOWN'
 return dict(cells=out,twin_label=tl,table_sha256=digest(z),sealed_ledger_sha256=sha(D/'CONTROL_LEDGER.json'))

def render(z,verdict):
 lines=['Verdict: '+canon(verdict),'','|Cell|n|S2 median [exact95]|bin1 median [exact95]|J median [exact95]|RUN5 [rate95]|joint|FS5|CM5 [rate95]|CM5F [rate95]|','|---|---:|---|---|---|---|---:|---:|---|---|']
 for key,g in sorted(z['groups'].items()):
  if not key.endswith('/all'):continue
  fmt=lambda d:str(d['median'])+' '+str(d['median95']);ev=lambda f:str(g['events'][f]['count'])+' '+str(g['events'][f]['exact95']);lines.append('|'+ '|'.join([key,str(g['n']),fmt(g['scalar']['S2']),fmt(g['raw_bins'][0]),fmt(g['scalar']['J']),ev('RUN5'),str(g['events']['joint']['count']),str(g['events']['FS5']['count']),ev('CM5'),ev('CM5F')])+'|')
 return'\n'.join(lines)+'\n'

def kills(rs,arms,demoted=()):
 out={}
 for a in arms:
  aa,bb=join(rs,a,'R_6_3_W2',strict=True);m=lambda v:statistics.median(v);aj=sum(r['joint']for r in aa);bj=sum(r['joint']for r in bb);p=paired([r['joint']for r in bb],[r['joint']for r in aa]);omega=[r['Omega']for r in aa if r['Omega']is not None];rank=mid(omega,60/132);placement=2*min(rank,1-rank)if rank is not None else 0;delta=m(r['J']-q['J']for r,q in zip(aa,bb));s2=m(r['S2']for r in aa)
  raw=dict(NO_DOUBLE_KILL=any(r['doubles']for r in aa),BAND_KILL=not 45<=s2<=95,MAP_KILL=delta< -10,FLOOR_KILL=aj<bj/2 and p['p_R']<.01,GAP_KILL=placement<=.02);out[a]=dict(raw=raw,binding={k:v for k,v in raw.items()if k not in demoted},killed=any(v for k,v in raw.items()if k not in demoted),joint_counts=[aj,bj],FLOOR_KILL_p=p['p_R'],S2=s2,paired_J_gap=delta,Omega_placement=placement,margin=dict(S2_lower=s2-45,S2_upper=95-s2,MAP=delta+10,joint_half=aj-bj/2))
 return out
