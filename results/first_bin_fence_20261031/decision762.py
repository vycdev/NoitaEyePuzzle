"""Frozen first-match rule, real serialized-row adapter and report renderer."""
from base762 import *
ARMS=['K0_F4_w2','R_6_3_F4_w2','K0_F4_w2_NULL','R_6_3_F4_w2_NULL','K0_F4_w1','K0_F4_w3','R_6_3_F4_w3','K0_LOW_F4_w2','K0_LOW_w2']
PAIRS=[('R_6_3_F4_w2','K0_F4_w2'),('K0_F4_w2','K0_F4_w2_NULL'),('R_6_3_F4_w2','R_6_3_F4_w2_NULL'),('R_6_3_F4_w2_NULL','K0_F4_w2_NULL')]
def validate(rs,stage=None):
 seen=set()
 for r in rs:
  a=r['id'][:-5] if r['control'] else r['id'];assert a in ARMS
  assert r['w']==int(a[-1]) and r['mode']==('F4' if '_F4_' in a else 'unfenced'),'dial changed after main'
  assert r['plan_hash']==state()['plan_hashes'][r['mode']+'/'+str(r['w'])]
  k=r['trial'],r['id'];assert k not in seen;seen.add(k)
  assert r['role_seal']==digest([r['trial'],r['id'],r['stage'],r['packet_hash']])
  assert stage is None or r['stage']==stage
  g=R.gates(r)
  assert all(canon(r[f])==canon(g[f]) for f in g)
  assert r['bins']==[sum(r['lag'][a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
  assert r['S2']==sum(r['lag'][:32]) and r['E8']==(sum(r['lag'][:8])/r['S2'] if r['S2'] else None)
  assert r['joint_bin12']==(r['bins'][0]<=6 and r['bins'][1]>=8)
 return True
def join(rs,a,b):
 by={(r['trial'],r['id']):r for r in rs};assert len(by)==len(rs)
 ta={t for t,i in by if i==a};tb={t for t,i in by if i==b};ts=sorted(ta&tb)
 if b.endswith('_NULL'):assert tb<=ta,'unmatched null'
 elif a.endswith('_NULL'):pass
 else:assert ta==tb,'unmatched primary'
 av=[by[t,a] for t in ts];bv=[by[t,b] for t in ts]
 for x,y in zip(av,bv):
  assert x['stage']==y['stage'] and x['language']==y['language'] and x['source_hash']==y['source_hash'],'wrong-trial pairing'
  if b==a+'_NULL':assert y['parent_hash']==x['packet_hash'],'unmatched parent'
 return av,bv
EVENTS=['joint','joint_bin12','CM','CM_E','NOBIN','CM_E8']
def tables(rs):
 validate(rs);out=dict(groups={},comparisons={})
 for arm in sorted({r['id'] for r in rs}):
  for lang in ['all','en','fi']:
   v=[r for r in rs if r['id']==arm and (lang=='all' or r['language']==lang)]
   if not v:continue
   out['groups'][arm+'/'+lang]=dict(n=len(v),scalar={f:describe([r[f] for r in v]) for f in ['S2','E8','R','J','M',*FLOORS]},bins=[describe([r['bins'][k] for r in v]) for k in range(5)],event_bins=[describe([r['event_bins'][k] for r in v]) for k in range(5)],events={f:event([r[f] for r in v]) for f in EVENTS},floors={f:event([r['hits'][f] for r in v]) for f in FLOORS},gates={f:event([r['gates'][f] for r in v]) for f in v[0]['gates']},first_failed=dict(collections.Counter(r['first_failed'] for r in v)),class_histogram={str(k):describe([r['class_histogram'].get(str(k),0) for r in v]) for k in sorted({1}|{int(k) for r in v for k in r['class_histogram']})})
 for a,b in PAIRS:
  for lang in ['all','en','fi']:
   av,bv=join([r for r in rs if lang=='all' or r['language']==lang],a,b)
   if not av:continue
   cells={}
   for x,y in itertools.product([False,True],repeat=2):
    pp=[(r,s) for r,s in zip(av,bv) if r['gates']['S2_band']==x and s['gates']['S2_band']==y]
    cells[str(int(x))+str(int(y))]=dict(n=len(pp),CM=paired([r['CM'] for r,s in pp],[s['CM'] for r,s in pp]))
   out['comparisons'][a+':'+b+'/'+lang]=dict(events={f:paired([r[f] for r in av],[r[f] for r in bv]) for f in EVENTS},common_S2_band=cells)
 return out
def finalizer(z):
 s=state()
 if not s['controls_done'] or s['logic_repairs']>2 or s['no_value_repairs']>2 or s['formatting_repairs']>3:return 'FAILED_CONTROL'
 if not s['complete']:return 'INCOMPLETE'
 if not s['powered']:return 'UNPOWERED'
 if s['pilot_kill']:return 'FENCE_INEFFECTIVE'
 g=z['groups'];c=z['comparisons'];K=g['K0_F4_w2/all'];RR=g['R_6_3_F4_w2/all']
 if K['events']['joint_bin12']['count']/K['n']<.15:return 'FENCE_INEFFECTIVE'
 p=c['R_6_3_F4_w2:K0_F4_w2/all']['events']['CM'];k=K['events']['CM']['count'];r=RR['events']['CM']['count']
 if p['p_R']<.01 and 3*k<r:return 'FENCE_CONTEXT'
 n=c['K0_F4_w2:K0_F4_w2_NULL/all']['events']['CM'];lo,hi=p['discordant_share_exact95']
 label=None
 if p['p_K']<.01:label='FENCE_K0'
 elif p['p_R']>=.01 and p['p_K']>=.01 and .20<lo and hi<.80:label='FENCE_EVEN'
 elif p['p_R']<.01 and 3*k>=r:label='FENCE_SHRINKS'
 if label and n['p_R']<.01:return label
 if label and any(g[a+'/all']['events']['CM']['count'] for a in ['K0_F4_w2_NULL','R_6_3_F4_w2_NULL']):return 'FENCE_NULL_REACHES'
 return 'FENCE_UNRESOLVED'
def renderer(z,label):
 lines=['Label: '+label,'','|Cell|n|S2 median [95%]|E8 median [95%]|five raw-bin medians|five event medians|R / J / M medians|joint floors|CM count [rate 95%]|CM_E|NOBIN|CM E8 band|','|---|---:|---|---|---|---|---|---:|---|---:|---:|---:|']
 for arm in ARMS:
  if arm+'/all' not in z['groups']:continue
  g=z['groups'][arm+'/all'];e=g['events'];d=g['scalar'];fmt=lambda x:str(x['median'])+' '+str(x['median95'])
  lines.append('|'+arm+'|'+str(g['n'])+'|'+fmt(d['S2'])+'|'+fmt(d['E8'])+'|'+str([x['median'] for x in g['bins']])+'|'+str([x['median'] for x in g['event_bins']])+'|'+str([d[f]['median'] for f in ['R','J','M']])+'|'+str(e['joint']['count'])+'|'+str(e['CM']['count'])+' '+str(e['CM']['exact95'])+'|'+str(e['CM_E']['count'])+'|'+str(e['NOBIN']['count'])+'|'+str(e['CM_E8']['count'])+'|')
 return '\n'.join(lines)+'\n'
