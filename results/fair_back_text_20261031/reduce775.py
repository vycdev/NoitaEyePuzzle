"""Frozen merged-card counters, authenticated joins and first-match labels."""
from base775 import *
sys.path.append(str(P772))
import reduce772 as V
from functools import lru_cache
EVENTS=['CMm5','CMm','CM','CM5','CM5F','NOBINm','NOBIN5F','RUN5','FS5','MF','joint','NOBIN','NOBIN5','CMm5F']
LABELS=['FAILED_CONTROL','INCOMPLETE','NO_SOURCE','INSTRUMENT_WEAK','NULL_REACHES','UNPOWERED','BX_K0','BX_LEADS','BX_EVEN']
def augment(r):
 z=V.augment(r);nonfloor={k:v for k,v in z['gates'].items()if k not in FLOORS}
 z['merged_gates']=dict(merged_windows=z['merged_windows']>=12,merged_closures=z['closures_m']>=7,noncommuting=z['hits']['noncommuting'],triangle_agreements=z['hits']['triangle_agreements'])
 z['MF']=all(z['merged_gates'].values());z['CMm']=z['MF']and all(nonfloor.values());z['CMm5']=z['CMm']and z['largest']<=5;z['CMm5F']=z['CMm5']and z['RUN5']
 z['NOBINm']=z['MF']and all(v for k,v in nonfloor.items()if k not in ['bin1','bin2'])
 z['first_failed_merged']=next((k for k,v in {**z['merged_gates'],**nonfloor}.items()if not v),'PASS')
 return z
def measured(q):
 r=V.measured(q);r['graph_M']=r['M'];r['M']=r['merged_windows'];r['back_variant']=q['back_variant'];return augment(r)
@lru_cache(None)
def planhash(w,d,sh,mode):return digest(plan(w,d,sh,mode))
def validate(rs,stage,expected=None,admitted=None):
 if expected is not None:assert dict(collections.Counter(r['id']for r in rs))==expected,'row count before reduction'
 seen=set()
 for r in rs:
  a=r['id'].removesuffix('_NULL');assert a in SPECS
  _,w,d,sh,mode=SPECS[a];assert(r['w'],r['back'],r['back_short'],r['mode'])==(w,d,sh,mode),'wrong BACK/dial'
  assert r['back_variant']==('BX'if d else'unchanged')
  assert r['source_tag']==canon([w,d,sh,mode])and r['plan_hash']==planhash(w,d,sh,mode),'wrong source plan'
  k=r['trial'],r['id'];assert k not in seen;seen.add(k)
  assert r['stage']==stage,'stage pooling'
  assert r['trial']>=775000000,'772 pooled into main'
  if admitted is not None:assert r['trial']in admitted,'dropped trial kept'
  assert r['role_seal']==digest([r['trial'],r['id'],stage,r['packet_hash']])
  ss=r['component_sizes'];assert sorted(ss)==ss and min(ss,default=2)>1
  assert(r['R'],r['J'],r['graph_M'])==(sum(ss),len(ss),sum(ss)-len(ss))
  assert r['M']==r['merged_windows'],'legacy graph rank used as M'
  assert r['class_histogram']=={str(k):v for k,v in collections.Counter(ss).items()}
  assert r['bins']==[sum(r['lag'][a:b])for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
  assert r['S2']==sum(r['lag'][:32])and r['E8']==(sum(r['lag'][:8])/r['S2']if r['S2']else None)
  fresh=augment(r)
  for f in [*EVENTS,'largest','n5','gates','hits','merged_gates','first_failed','first_failed_merged']:assert canon(r[f])==canon(fresh[f]),f
 by={(r['trial'],r['id']):r for r in rs}
 for r in rs:
  if r['control']:assert(r['trial'],r['id'][:-5])in by and by[r['trial'],r['id'][:-5]]['packet_hash']==r['parent_hash'],'unmatched null'
 return True
def join(rs,a,b):
 aa={r['trial']:r for r in rs if r['id']==a};bb={r['trial']:r for r in rs if r['id']==b};ts=sorted(aa.keys()&bb.keys());av=[aa[t]for t in ts];bv=[bb[t]for t in ts]
 for x,y in zip(av,bv):
  assert all(x[f]==y[f]for f in ['trial','index','stage','book','language']),'wrong trial pairing'
  if x['source_tag']==y['source_tag']:assert x['source_hash']==y['source_hash']
  if b==a+'_NULL':assert x['packet_hash']==y['parent_hash']
 return av,bv
def pair_table(a,b):return{f:paired([r[f]for r in a],[r[f]for r in b])for f in EVENTS[:9]}
def summary(v):
 z=V.summary(v);z['events']={f:event([bool(r[f])for r in v])for f in EVENTS}
 z['eye_midrank']['M']=dict(value=12,midrank=(sum(r['M']<12 for r in v)+.5*sum(r['M']==12 for r in v))/len(v))
 z['merged_floors']={f:event([r['merged_gates'][f]for r in v])for f in v[0]['merged_gates']}
 z['first_failure_merged']=dict(collections.Counter(r['first_failed_merged']for r in v))
 z['largest_quantiles']={str(q):float(np.quantile([r['largest']for r in v],q))for q in [.01,.05,.25,.5,.75,.95,.99]}
 z['n5_at']= {str(k):event([r['n5']>=k for r in v])for k in [8,12,16]}
 z['CMm5_corners']=[dict(trial=r['trial'],language=r['language'],histogram=r['class_histogram'],n5=r['n5'],M=r['M'],passages=r['passages'],R=r['R'],J=r['J'])for r in v if r['CMm5']]
 z['CMm5_histograms']=dict(collections.Counter(canon(r['class_histogram'])for r in v if r['CMm5']))
 remaining=v;chain={}
 for name,fn in [('MF',lambda r:r['MF']),('S2',lambda r:r['gates']['S2_band']),('bin1',lambda r:r['gates']['bin1']),('bin2',lambda r:r['gates']['bin2']),('R',lambda r:r['gates']['R_band']),('J',lambda r:r['gates']['J_band'])]:
  before=len(remaining);remaining=[r for r in remaining if fn(r)];chain[name]=dict(before=before,after=len(remaining),conditional_exact95=interval(len(remaining),before)if before else None)
 z['merged_chain']=chain;return z
def tables(rs,stage,expected=None,admitted=None):
 validate(rs,stage,expected,admitted);out=dict(stage=stage,groups={},comparisons={},row_counts=dict(collections.Counter(r['id']for r in rs)))
 for a in sorted({r['id']for r in rs}):
  for lang in ['all','en','fi']:
   vv=[r for r in rs if r['id']==a and(lang=='all'or r['language']==lang)]
   if vv:out['groups'][a+'/'+lang]=summary(vv)
 for b in ['K0_W1','K0_F1','K0_BX','R63_W2','R63_BX_NULL']:
  for lang in ['all','en','fi']:
   av,bv=join([r for r in rs if lang=='all'or r['language']==lang],'R63_BX',b)
   if av:out['comparisons']['R63_BX:'+b+'/'+lang]=pair_table(av,bv)
 av,bv=join(rs,'R63_BX','R63_BX_NULL');out['original_null_common_S2_band']={}
 for x,y in itertools.product([False,True],repeat=2):
  vv=[(a,b)for a,b in zip(av,bv)if a['gates']['S2_band']==x and b['gates']['S2_band']==y]
  out['original_null_common_S2_band'][str(int(x))+str(int(y))]=dict(n=len(vv),CMm5=paired([a['CMm5']for a,b in vv],[b['CMm5']for a,b in vv]))
 out['decision']=dict(groups={a[:-4]:g['events']for a,g in out['groups'].items()if a.endswith('/all')},pairs={a[:-4]:p for a,p in out['comparisons'].items()if a.endswith('/all')})
 av,bv=join(rs,'R63_BX','R63_W2');_,kv=join(rs,'R63_BX','K0_W1');out['auxiliary']=auxiliary(av,bv,kv)
 return out
def ledger_read(folder=D):
 assert sha(folder/'CONTROL_LEDGER.json')==(folder/'CONTROL_LEDGER.sha256').read_text().strip()
 return read(folder/'CONTROL_LEDGER.json')
def finalizer(z,folder=D):
 s=ledger_read(folder)
 if not s['controls_done']or s['failed_control']or s['logic_repairs']>2 or s['no_value_repairs']>4 or s['formatting_repairs']>3:return'FAILED_CONTROL'
 if not s['complete']:return'INCOMPLETE'
 if s['source_failed']:return'NO_SOURCE'
 if not s['instrument']:return'INSTRUMENT_WEAK'
 if z['pairs']['R63_BX:R63_BX_NULL']['CMm5']['p_R']>=.01 and z['groups']['R63_BX_NULL']['CMm5']['count']>=1:return'NULL_REACHES'
 if not s['powered']:return'UNPOWERED'
 if any(z['pairs']['R63_BX:'+a]['CMm5']['p_K']<.01 for a in ['K0_W1','K0_F1']):return'BX_K0'
 if all(z['pairs']['R63_BX:'+a]['CMm5']['p_R']<.01 for a in ['K0_W1','K0_F1','K0_BX','R63_BX_NULL']):return'BX_LEADS'
 return'BX_EVEN'
def auxiliary(av,bv,kv):
 if not av:return dict(GIANT='NOT_RUN',RUN='NOT_RUN',COST='NOT_RUN')
 gr=sum(r['largest']>=30 for r in av)/len(av);gw=sum(r['largest']>=30 for r in bv)/len(bv)
 giant='GIANT_GONE'if gr<.05 else'GIANT_LIKE_W2'if gr<=gw+.03 else'GIANT_STAYS'
 run=paired([r['RUN5']for r in av],[r['RUN5']for r in bv]);share=sum(r['RUN5']for r in av)/len(av);kshare=sum(r['RUN5']for r in kv)/len(kv)if kv else 1.
 rl='RUN_RESTORED'if run['p_R']<.01 and share>=kshare-.03 else'RUN_PARTIAL'if run['p_R']<.01 else'RUN_UNCHANGED'
 diff={g:sum(r['gates'][g]for r in av)/len(av)-sum(r['gates'][g]for r in bv)/len(bv)for g in ['bin1','S2_band']}
 return dict(GIANT=giant,RUN=rl,COST='COST_NONE'if all(abs(x)<=.03 for x in diff.values())else'COST_SOME',matched_n=len(av),giant_shares=[gr,gw],RUN5_shares=[share,kshare],RUN5_pair=run,cost_differences=diff)
def renderer(z,label):
 lines=['Label: '+label,'','|Cell|n|M|passages|R|J|largest|RUN5|MF|CMm|CMm5|CM5F|','|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|']
 for a,g in sorted(z['groups'].items()):
  if not a.endswith('/all'):continue
  sc=g['scalar'];ev=g['events'];lines.append('|'+a[:-4]+'|'+str(g['n'])+'|'+ '|'.join(str(sc[f]['median'])for f in ['M','passages','R','J','largest'])+'|'+ '|'.join(str(ev[f]['count'])for f in ['RUN5','MF'])+'|'+ '|'.join(str(ev[f]['count'])+' '+str(ev[f]['exact95'])for f in ['CMm','CMm5','CM5F'])+'|')
 return '\n'.join(lines)+'\n'
