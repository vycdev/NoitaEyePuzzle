"""Frozen CM5 row adapter, joins, finalizer, renderer and validation."""
from base766 import *
EVENTS=['joint','CM','CM5','CM6','CM8','NOBIN','NOBIN5','floor_S2','small5','small6','small8']
def augment(r):
 z=dict(r);z['largest']=max(z['component_sizes'],default=0)
 for k in[5,6,8]:z['small'+str(k)]=z['largest']<=k;z['CM'+str(k)]=z['CM']and z['largest']<=k
 z['NOBIN5']=z['NOBIN']and z['small5'];z['floor_S2']=z['joint']and z['gates']['S2_band'];return z

def validate(rs,stage=None):
 seen=set()
 for r in rs:
  a=r['id'].removesuffix('_NULL');assert a in SPECS;_,w,mode=SPECS[a];assert(r['w'],r['mode'])==(w,mode)
  assert r['plan_hash']==plan_hash(w,mode);k=r['trial'],r['id'];assert k not in seen;seen.add(k)
  assert stage is None or r['stage']==stage,'pilot pooled into main'
  assert r['role_seal']==digest([r['trial'],r['id'],r['stage'],r['packet_hash']])
  sizes=r['component_sizes'];assert all(x>1 for x in sizes)and sorted(sizes)==sizes
  assert(r['R'],r['J'],r['M'])==(sum(sizes),len(sizes),sum(sizes)-len(sizes))
  assert{str(k):v for k,v in collections.Counter(sizes).items()}==r['class_histogram']
  assert r['bins']==[sum(r['lag'][a:b])for a,b in[(0,4),(4,8),(8,16),(16,32),(32,64)]]
  assert r['S2']==sum(r['lag'][:32]);assert r['E8']==(sum(r['lag'][:8])/r['S2']if r['S2']else None)
  g=R.gates(r);assert all(canon(r[k])==canon(v)for k,v in g.items())
  if 'largest'in r:
   fresh=augment(r);assert all(r[f]==fresh[f]for f in['largest','CM5','CM6','CM8','NOBIN5','small5','small6','small8','floor_S2'])
 return True

def join(rs,a,b,strict_n=False):
 by={(r['trial'],r['id']):r for r in rs};assert len(by)==len(rs)
 aa={t for t,i in by if i==a};bb={t for t,i in by if i==b};ts=sorted(aa&bb)
 if b==a+'_NULL':assert bb<=aa,'unmatched null trial'
 if strict_n:assert aa==bb
 av=[by[t,a]for t in ts];bv=[by[t,b]for t in ts]
 for x,y in zip(av,bv):
  assert x['trial']==y['trial']and x['index']==y['index']and x['stage']==y['stage']and x['language']==y['language']and x['book']==y['book'],'wrong-trial pairing'
  if SPECS[x['id'].removesuffix('_NULL')][1:]==SPECS[y['id'].removesuffix('_NULL')][1:]:assert x['source_hash']==y['source_hash'],'wrong source'
  if b==a+'_NULL':assert y['parent_hash']==x['packet_hash'],'unmatched null parent'
 return av,bv

def pair_table(av,bv):
 e={f:paired([x[f]for x in av],[y[f]for y in bv])for f in['CM','CM5','NOBIN','NOBIN5','small5']};cells={}
 for a,b in itertools.product([False,True],repeat=2):
  pp=[(x,y)for x,y in zip(av,bv)if x['gates']['S2_band']==a and y['gates']['S2_band']==b];cells[str(int(a))+str(int(b))]=dict(n=len(pp),CM5=paired([x['CM5']for x,y in pp],[y['CM5']for x,y in pp]))
 return dict(events=e,common_S2_band=cells)

def decision_summary(rs):
 by=collections.defaultdict(list)
 for r in rs:by[r['id']].append(r)
 out=dict(groups={a:dict(n=len(v),CM5=sum(r['CM5']for r in v))for a,v in by.items()},pairs={})
 for a,b in[('R_6_3_W2',k)for k in['K0_W2','K0_W1','K0_F1','R_6_3_W2_NULL']]+[(k,k+'_NULL')for k in['K0_W1','K0_F1']]:
  av,bv=join(rs,a,b,strict_n=b in['K0_W2','K0_W1','K0_F1']);out['pairs'][a+':'+b]=paired([r['CM5']for r in av],[r['CM5']for r in bv])
 return out

def validate_summary(z):
 g=z['groups'];assert all(a in g for a in PRIMARY+['R_6_3_W2_NULL','K0_W1_NULL','K0_F1_NULL'])
 for a in PRIMARY:assert g[a]['n']==g['R_6_3_W2']['n']
 for a,p in z['pairs'].items():
  x,y=a.split(':');assert p['n']<=min(g[x]['n'],g[y]['n']);assert p['n10']+p['cells_00_01_10_11'][3]<=g[x]['CM5'];assert p['n01']+p['cells_00_01_10_11'][3]<=g[y]['CM5']
 return True

def best(z):return max(['K0_F1','K0_W1'],key=lambda a:z['groups'][a]['CM5'])
def finalizer(z):
 s=state()
 if not s['controls_done']or s['failed_control']or s['logic_repairs']>2 or s['no_value_repairs']>2 or s['formatting_repairs']>3:return'FAILED_CONTROL'
 if not s['complete']:return'INCOMPLETE'
 if not s['powered']:return'UNPOWERED'
 validate_summary(z);b=best(z);p=z['pairs']['R_6_3_W2:'+b];nk=z['pairs'][b+':'+b+'_NULL']['p_R'];nr=z['pairs']['R_6_3_W2:R_6_3_W2_NULL']['p_R']
 if p['p_K']<.01 and nk<.0033:return'CLEAN_K0_LEADS'
 above=all(z['pairs']['R_6_3_W2:'+k]['p_R']<.01 for k in['K0_W2','K0_W1','K0_F1'])
 if above and nr<.01:return'CLEAN_CONTEXT'
 if above and nr>=.01 and any(z['groups'][a]['CM5']for a in['R_6_3_W2_NULL','K0_W1_NULL','K0_F1_NULL']):return'CLEAN_NULL_REACHES'
 lo,hi=p['discordant_share_exact95']
 if p['p_R']>=.01 and .20<=lo and hi<=.80 and nk<.0033:return'CLEAN_EVEN'
 return'CLEAN_UNRESOLVED'

def tables(rs,stage=None):
 validate(rs,stage);rs=[augment(r)for r in rs];out=dict(groups={},comparisons={},decision=decision_summary(rs))
 for a in sorted({r['id']for r in rs}):
  for lang in['all','en','fi']:
   v=[r for r in rs if r['id']==a and(lang=='all'or r['language']==lang)]
   if not v:continue
   fs=[r for r in v if r['floor_S2']]
   out['groups'][a+'/'+lang]=dict(n=len(v),scalar={f:describe([r[f]for r in v])for f in['largest','S2','E8','R','J','M',*FLOORS]},bins=[describe([r['bins'][k]for r in v])for k in range(5)],event_bins=[describe([r['event_bins'][k]for r in v])for k in range(5)],events={f:event([r[f]for r in v])for f in EVENTS},floors={f:event([r['hits'][f]for r in v])for f in FLOORS},gates={f:event([r['gates'][f]for r in v])for f in v[0]['gates']},first_failure=dict(collections.Counter(r['first_failed']for r in v)),first_failure_CM5=dict(collections.Counter(r['first_failed']if not r['CM']else'largest_le5'if not r['small5']else'PASS'for r in v)),floor_S2_small5=event([r['small5']for r in fs]),eye5_midrank=(sum(r['largest']<5 for r in v)+.5*sum(r['largest']==5 for r in v))/len(v),eye5_midrank_floor_S2=(sum(r['largest']<5 for r in fs)+.5*sum(r['largest']==5 for r in fs))/len(fs)if fs else None)
 pairs=[('R_6_3_W2',k)for k in['K0_W2','K0_W1','K0_F1','R_6_3_W2_NULL','R_6_3_W1','R_6_3_F1','TWIN41_W2']]+[(k,k+'_NULL')for k in['K0_W1','K0_F1']]+[('R_6_3_W2_NULL',k+'_NULL')for k in['K0_W1','K0_F1']]+[('K0_W1','K0_F1')]
 for a,b in pairs:
  for lang in['all','en','fi']:
   sub=[r for r in rs if lang=='all'or r['language']==lang];av,bv=join(sub,a,b)
   if av:out['comparisons'][a+':'+b+'/'+lang]=pair_table(av,bv)
 rshare=out['groups']['R_6_3_W2/all']['events']['small5'];out['log2_small5_ratio_K_over_R']={a:math.log2((out['groups'][a+'/all']['events']['small5']['count']/out['groups'][a+'/all']['n'])/(rshare['count']/rshare['n']))if rshare['count']and out['groups'][a+'/all']['events']['small5']['count']else None for a in['K0_W1','K0_F1','K0_W2']}
 return out

def renderer(z,label):
 lines=['Label: '+label,'','|Cell|n|Largest median; central95|≤5; rate exact95|CM; rate exact95|CM5; rate exact95|NOBIN5|','|---|---:|---|---|---|---|---:|']
 for a in sorted({k.split('/')[0]for k in z['groups']}):
  g=z['groups'][a+'/all'];e=g['events'];d=g['scalar']['largest'];fmt=lambda f:str(e[f]['count'])+' '+str(e[f]['exact95']);lines.append('|'+a+'|'+str(g['n'])+'|'+str(d['median'])+'; '+str(d['central95'])+'|'+fmt('small5')+'|'+fmt('CM')+'|'+fmt('CM5')+'|'+str(e['NOBIN5']['count'])+'|')
 return'\n'.join(lines)+'\n'
