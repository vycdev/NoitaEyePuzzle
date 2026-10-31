print('771_DECISION_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common771 import *
LABELS=['FAILED_CONTROL','INCOMPLETE','UNPOWERED','NO_ELIGIBLE_ARM','NULL_REACHES','FULL','CLEAN_CM5','CLEAN_NONE']
EVENTS=['joint','CM','CM5','CM5F','CMm5','NOBIN','NOBIN5','NOBIN5F','RUN5','MF']
def midrank(values,target):
 values=[x for x in values if x is not None]
 return (sum(x<target for x in values)+.5*sum(x==target for x in values))/len(values)if values else None
def seal(s,base=P):save('CONTROL_LEDGER.json',s,base);save('CONTROL_SEAL.json',{'sha256':sha(base/'CONTROL_LEDGER.json')},base)
def state(base=P):
 assert sha(base/'CONTROL_LEDGER.json')==load(base/'CONTROL_SEAL.json')['sha256'];s=load(base/'CONTROL_LEDGER.json');assert s['repairs']==load(base/'REPAIRS.json');return s
def validate(rs,stage=None):
 assert len({(r['trial'],r['id'])for r in rs})==len(rs)
 for r in rs:
  assert stage is None or r['stage']==stage,'cohort pooling'
  assert r['role_seal']==digest([r['trial'],r['id'],r['stage'],r['packet_hash']]),'arm/trial swap'
  g=R.gates(r);assert r['CM']==g['CM']and r['gates']==g['gates']and r['joint']==g['joint']
  assert r['R']==sum(r['component_sizes'])and r['J']==len(r['component_sizes'])and r['M']==r['R']-r['J']
  assert r['largest']==max(r['component_sizes'],default=0)and r['n5']==r['component_sizes'].count(5)
  assert r['S2']==sum(r['lag'][:32])and r['bins']==[sum(r['lag'][a:b])for a,b in[(0,4),(4,8),(8,16),(16,32),(32,64)]]
  assert r['CM5']==(r['CM']and r['largest']<=5)and r['RUN5']==(r['largest']<=5 and r['n5']>=12)and r['CM5F']==(r['CM5']and r['RUN5'])
  assert r['passages']>0 or r['R']==r['J']==r['M']==0,'empty passage graph'
  assert all(x<=y for f in ['event_bins','rank_bins']for x,y in zip(r[f],r['bins'])),'reduced bins exceed raw'
  assert r['E8']is None if r['S2']==0 else abs(r['E8']-sum(r['bins'][:2])/r['S2'])<1e-12,'E8 normalization'
 return True
def join(rs,a,b):
 by={(r['trial'],r['id']):r for r in rs};assert len(by)==len(rs)
 aa={t for t,i in by if i==a};bb={t for t,i in by if i==b};assert bb<=aa,'unmatched reference'
 pairs=[(by[t,a],by[t,b])for t in sorted(bb)]
 for x,y in pairs:
  assert x['stage']==y['stage']and x['language']==y['language']
  if b.endswith('_NULL'):assert y['parent_hash']==x['packet_hash']and y['source_hash']==x['source_hash']
 return pairs
def tables(rs,cells,stage):
 validate(rs,stage);z={'groups':{},'comparisons':{},'row_count':len(rs),'row_hash':digest(rs)}
 for arm in sorted({r['id']for r in rs}):
  for lang in('all','en','fi'):
   v=[r for r in rs if r['id']==arm and(lang=='all'or r['language']==lang)]
   if not v:continue
   fields=['S2','E8','R','J','M','largest','n5','histogram_distance','passages','extras','closures','closures_u','closures_m','windows_m','X','noncommuting','triangle_agreements','share','rigid_runs','longest_run']
   z['groups'][arm+'/'+lang]=dict(n=len(v),scalar={f:D.describe([r[f]for r in v])for f in fields},events={f:D.event([r[f]for r in v])for f in EVENTS},S2_band=D.event([r['gates']['S2_band']for r in v]),bins={f:[D.describe([r[f][k]for r in v])for k in range(5)]for f in('bins','event_bins','rank_bins')},floors={f:D.event([r['hits'][f]for r in v])for f in R.FLOORS},gates={f:D.event([r['gates'][f]for r in v])for f in v[0]['gates']},first_failure=dict(collections.Counter(r['first_failed']for r in v)),n5_thresholds={str(k):D.event([r['n5']>=k for r in v])for k in(8,12,16)},histogram={str(k):D.describe([r['class_histogram'].get(str(k),0)for r in v])for k in sorted({int(k)for r in v for k in r['class_histogram']})},corners=[dict(trial=r['trial'],language=r['language'],histogram=r['class_histogram'],S2=r['S2'],bins=r['bins'],n5=r['n5'])for r in v if r['CM5']],eye_midrank={f:(sum(r[f]<e for r in v)+.5*sum(r[f]==e for r in v))/len(v)for f,e in dict(S2=66,R=363,J=111,M=252,largest=5,n5=18,windows_m=12,closures_m=7).items()})
   # Extended target midranks are report-only and attached only to fresh main
   # and report cells. This leaves the frozen frontier/pilot table schemas intact.
   if stage in ['main','report_overlap','report_low']:
    from eye_receipts771 import values
    eye=values();group=z['groups'][arm+'/'+lang];group['eye_midrank']={f:midrank([r[f]for r in v],eye[f])for f in fields}
    group['eye_midrank_bins']={f:[(sum(r[f][b]<eye[f][b]for r in v)+.5*sum(r[f][b]==eye[f][b]for r in v))/len(v)for b in range(5)]for f in ['bins','event_bins','rank_bins']};group['eye_midrank_histogram']={str(k):(sum(r['class_histogram'].get(str(k),0)<n for r in v)+.5*sum(r['class_histogram'].get(str(k),0)==n for r in v))/len(v)for k,n in eye['class_histogram'].items()}
    group['largest_thresholds']={str(c):D.event([r['largest']<=c for r in v])for c in [5,6,8]}
    group['CM5F_first_failure']=dict(collections.Counter(r['first_failed']if not r['CM']else'largest'if r['largest']>5 else'n5'if r['n5']<12 else'PASS'for r in v))
 for cell in cells:
  for other in('BASELINE__'+cell.split('__')[-1],cell+'_NULL'):
   for lang in('all','en','fi'):
    sub=[r for r in rs if lang=='all'or r['language']==lang]
    if not any(r['id']==other for r in sub):continue
    pp=join(sub,cell,other)
    z['comparisons'][cell+':'+other+'/'+lang]=dict(events={f:D.paired([x[f]for x,y in pp],[y[f]for x,y in pp])for f in EVENTS},common_S2={str(a)+str(b):dict(n=len(v:=[(x,y)for x,y in pp if int(x['gates']['S2_band'])==a and int(y['gates']['S2_band'])==b]),CM5=D.paired([x['CM5']for x,y in v],[y['CM5']for x,y in v]))for a,b in itertools.product((0,1),repeat=2)})
 for law in sorted({c.split('__')[0]for c in cells}):
  a,b=law+'__K0',law+'__R_6_3'
  if not all(any(r['id']==c for r in rs)for c in(a,b)):continue
  for lang in('all','en','fi'):
   pp=join([r for r in rs if lang=='all'or r['language']==lang],a,b);v=D.paired([x['CM5']for x,y in pp],[y['CM5']for x,y in pp]);v['label']='K0_LEADS'if v['wins']+v['losses']>=7 and v['p']<.01 else'R63_LEADS'if v['wins']+v['losses']>=7 and v['reverse_p']<.01 else'EVEN';z['comparisons'][a+':'+b+'/'+lang]=v
 return z
def finalizer(z,cells,base=P):
 s=state(base);rep=s['repairs'];bad=not s['controls_done']or any(v['status']!='DONE'for v in s['items'].values()if v['role']=='VERDICT')or any(len(rep[k])>n for k,n in[('logic',2),('post_no_value',2),('formatting',3)])
 out={}
 for cell in cells:
  label='FAILED_CONTROL'if bad else'INCOMPLETE'if not s['complete']else'UNPOWERED'if not s['powered']else'NO_ELIGIBLE_ARM'if cell.startswith('TILE')and not s['tile_eligible']else None
  if label is None:
   machine=cell.split('__')[-1];vs=z['comparisons'][cell+':BASELINE__'+machine+'/all']['events'];null=z['comparisons'][cell+':'+cell+'_NULL/all']['events'];nn=z['groups'][cell+'_NULL/all']['events']['CM5']['count']
   if vs['CM5']['p']<.01 and null['CM5']['p']>=.01 and nn>=1:label='NULL_REACHES'
   elif vs['CM5F']['p']<.01 and null['CM5F']['p']<.01:label='FULL'
   elif vs['CM5']['p']<.01 and null['CM5']['p']<.01:label='CLEAN_CM5'
   else:label='CLEAN_NONE'
  out[cell]=label
 return dict(cells=out,control_hash=sha(base/'CONTROL_LEDGER.json'),scoreboard_applied=False)
def renderer(v):return '\n'.join(k+': '+x for k,x in v['cells'].items())+'\n'
