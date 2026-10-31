print('767_DECISION',flush=True)
import faulthandler;faulthandler.enable()
from common767 import *
LABELS=['FAILED_CONTROL','INCOMPLETE','NOT_BUILT','CLOSURE_UNREACHED','NO_ELIGIBLE_ARM','UNPOWERED','CLEAN_NULL_REACHES','CLEAN_SOURCE_CANDIDATE','CLEAN_SOURCE_PARTIAL','CLEAN_FLOOR_PRICE','CLEAN_NONE']
EVENTS=['joint','C5','C55','CM','CM5','NOBIN','NOBIN5']
def seal(s,base=P):save('CONTROL_LEDGER.json',s,base);save('CONTROL_SEAL.json',dict(sha256=sha(base/'CONTROL_LEDGER.json')),base)
def state(base=P):
 assert sha(base/'CONTROL_LEDGER.json')==load(base/'CONTROL_SEAL.json')['sha256'];s=load(base/'CONTROL_LEDGER.json');assert s['repairs']==load(base/'REPAIRS.json');return s
def validate(rs,stage=None):
 assert len({(r['trial'],r['id'])for r in rs})==len(rs),'duplicate rows'
 for r in rs:
  assert stage is None or r['stage']==stage,'pooled cohort'
  assert r['role_seal']==digest([r['trial'],r['id'],r['stage'],r['packet_hash']]),'arm or trial changed'
  g=R.gates(r);assert r['CM']==g['CM']and r['gates']==g['gates']and r['joint']==g['joint']
  assert r['component_sizes']==sorted(r['component_sizes'])and r['largest']==max(r['component_sizes'],default=0)
  assert r['R']==sum(r['component_sizes'])and r['J']==len(r['component_sizes'])and r['M']==r['R']-r['J']
  assert r['bins']==[sum(r['lag'][a:b])for a,b in[(0,4),(4,8),(8,16),(16,32),(32,64)]]and r['S2']==sum(r['lag'][:32])
  c5=r['joint']and r['doubles']==0 and g['gates']['S2_band']and g['gates']['bin1']and g['gates']['bin2'];assert r['C5']==c5 and r['C55']==(c5 and r['largest']<=5)and r['CM5']==(r['CM']and r['largest']<=5)
 return True
def join(rs,a,b):
 d={(r['trial'],r['id']):r for r in rs};assert len(d)==len(rs)
 ts=sorted({t for t,i in d if i==a}&{t for t,i in d if i==b})
 if b.endswith('_NULL'):assert len(ts)==sum(i==b for t,i in d),'unmatched null'
 else:assert {t for t,i in d if i==a}=={t for t,i in d if i==b},'unmatched baseline'
 pairs=[(d[t,a],d[t,b])for t in ts]
 for x,y in pairs:
  assert x['stage']==y['stage']and x['language']==y['language']
  if b.endswith('_NULL'):assert x['packet_hash']==y['parent_hash']and x['source_hash']==y['source_hash']
 return pairs
def tables(rs,cells,stage=None,verdict_only=False):
 validate(rs,stage);out=dict(groups={},comparisons={})
 for arm in sorted({r['id']for r in rs}):
  for lang in('all','en','fi'):
   v=[r for r in rs if r['id']==arm and(lang=='all'or r['language']==lang)]
   if not v:continue
   if verdict_only:
    out['groups'][arm+'/'+lang]=dict(n=len(v),scalar={'S2':D.describe([r['S2']for r in v])},events={f:dict(count=sum(r[f]for r in v),n=len(v))for f in('CM5','C55')},largest_shares={'5':dict(count=sum(r['largest']<=5 for r in v),n=len(v))},first_failure=dict(collections.Counter(r['first_failed']for r in v)))
   else:out['groups'][arm+'/'+lang]=dict(n=len(v),scalar={f:D.describe([r[f]for r in v])for f in('largest','S2','E8','R','J','M','closures_u','closures_m','share','rigid_runs','longest_run','histogram_distance',*R.FLOORS)},events={f:D.event([r[f]for r in v])for f in EVENTS},largest_shares={str(k):D.event([r['largest']<=k for r in v])for k in(5,6,8)},bins={f:[D.describe([r[f][k]for r in v])for k in range(5)]for f in('bins','event_bins','rank_bins')},floors={f:D.event([r['hits'][f]for r in v])for f in R.FLOORS},gates={f:D.event([r['gates'][f]for r in v])for f in v[0]['gates']},first_failure=dict(collections.Counter(r['first_failed']for r in v)),eye_concentration=D.event([r['closures_u']>=69 and r['closure_concentration']==1 for r in v]))
 for cell in cells:
  for other in('BASELINE__'+cell.split('__')[-1],cell+'_NULL'):
   for lang in('all','en','fi'):
    sub=[r for r in rs if lang=='all'or r['language']==lang]
    if not any(r['id']==other for r in sub):continue
    pairs=join(sub,cell,other)
    out['comparisons'][cell+':'+other+'/'+lang]=dict(events={f:D.paired([r[f]for r,s in pairs],[s[f]for r,s in pairs])for f in(('CM5','C55')if verdict_only else EVENTS)},common_S2={}if verdict_only else{str(a)+str(b):dict(n=len(z:=[(r,s)for r,s in pairs if int(r['gates']['S2_band'])==a and int(s['gates']['S2_band'])==b]),**{f:D.paired([r[f]for r,s in z],[s[f]for r,s in z])for f in('CM5','C55')})for a,b in itertools.product((0,1),repeat=2)})
 return out
def finalizer(z,cells,base=P):
 s=state(base);rep=s['repairs'];bad=not s['controls_done']or any(x['status']!='DONE'for x in s['items'].values()if x['role']=='VERDICT')or len(rep['logic'])>2 or len(rep['post_no_value'])>2 or len(rep['formatting'])>3
 stop='FAILED_CONTROL'if bad else'INCOMPLETE'if not s['complete']else'NOT_BUILT'if not s['built']else s.get('step_stop')or('UNPOWERED'if not s['powered']else None)
 out={}
 for cell in cells:
  label=stop;floor=None
  if label is None:
   c=z['comparisons'];g=z['groups'];machine=cell.split('__')[-1];vs=c[cell+':BASELINE__'+machine+'/all']['events'];null=c[cell+':'+cell+'_NULL/all']['events'];gg=g[cell+'/all'];nn=g[cell+'_NULL/all']
   if any(vs[f]['p']<.01 and null[f]['p']>=.01 and nn['events'][f]['count']>=1 for f in('CM5','C55')):label='CLEAN_NULL_REACHES'
   elif vs['CM5']['p']<.01 and null['CM5']['p']<.01:label='CLEAN_SOURCE_CANDIDATE'
   elif vs['C55']['p']<.01 and null['C55']['p']<.01:label='CLEAN_SOURCE_PARTIAL'
   elif 45<=gg['scalar']['S2']['median']<=95 and gg['largest_shares']['5']['count']/gg['n']>=.10 and sum(v for k,v in gg['first_failure'].items()if k in R.FLOORS)>gg['n']/2:
    label='CLEAN_FLOOR_PRICE';floor=max(R.FLOORS,key=lambda f:gg['first_failure'].get(f,0))
   else:label='CLEAN_NONE'
  out[cell]=dict(label=label,binding_floor=floor)
 strong=next((x for x in('CLEAN_SOURCE_CANDIDATE','CLEAN_SOURCE_PARTIAL','CLEAN_NONE')if any(q['label']==x for q in out.values())),stop or next(iter(out.values()),dict(label='NOT_RUN'))['label'])
 return dict(cells=out,strongest=strong,control_hash=sha(base/'CONTROL_LEDGER.json'),scoreboard_applied=False)
def renderer(z):return '\n'.join([z['strongest']]+[k+': '+v['label']+(' ('+v['binding_floor']+')'if v['binding_floor']else'')for k,v in z['cells'].items()])+'\n'
