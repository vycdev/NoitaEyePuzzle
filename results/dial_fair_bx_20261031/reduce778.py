from base778 import *
EVENTS=REF.EVENTS
LABELS=['FAILED_CONTROL','INCOMPLETE','NO_SOURCE','INSTRUMENT_WEAK','NULL_REACHES','UNPOWERED','W1BX_K0','W1BX_LEADS','W1BX_EVEN','W1BX_LEAN']
def measured(q):return REF.measured(q)
def validate(rs,stage,expected=None,admitted=None):
 REF.validate(rs,stage,expected,admitted)
 for r in rs:
  assert r['trial']>=778000000,'775 pooled into main'
 by={r['trial']for r in rs if r['id']=='R63_W1_BX'}
 for r in rs:
  if r['id']in PRIMARY:assert r['trial']in by
 return True
def join(rs,a,b):return REF.join(rs,a,b)
def finalizer(z,folder=D):
 s=REF.ledger_read(folder)
 if not s['controls_done']or s['failed_control']or s['logic_repairs']>2 or s['no_value_repairs']>4 or s['formatting_repairs']>3:return'FAILED_CONTROL'
 if not s['complete']or s.get('no_value_failed',False):return'INCOMPLETE'
 if s['source_failed']:return'NO_SOURCE'
 if not s['instrument']:return'INSTRUMENT_WEAK'
 pairs=z['pairs'];null=pairs['R63_W1_BX:R63_W1_BX_NULL']['CMm5']
 if null['p_R']>=.01 and z['groups']['R63_W1_BX_NULL']['CMm5']['count']>=1:return'NULL_REACHES'
 if not s['powered']:return'UNPOWERED'
 refs=[pairs['R63_W1_BX:'+a]['CMm5']for a in ['K0_W1','K0_F1']]
 if any(p['p_K']<.01 for p in refs):return'W1BX_K0'
 if null['p_R']<.01 and all(p['p_R']<.01 for p in refs):return'W1BX_LEADS'
 if null['p_R']<.01 and all(5*p['n10']>=2*(p['n10']+p['n01'])and p['n10']+p['n01']>0 for p in refs):return'W1BX_EVEN'
 return'W1BX_LEAN'
def decision(rs):
 groups={a:{'CMm5':event([r['CMm5']for r in rs if r['id']==a])}for a in PRIMARY}
 pairs={}
 for b in ['K0_W1','K0_F1','R63_W1_BX_NULL']:
  av,bv=join(rs,'R63_W1_BX',b);pairs['R63_W1_BX:'+b]={'CMm5':paired([r['CMm5']for r in av],[r['CMm5']for r in bv])}
 return dict(groups=groups,pairs=pairs)
def tables(rs,stage,expected,admitted=None):
 validate(rs,stage,expected,admitted);out=dict(stage=stage,row_counts=dict(collections.Counter(r['id']for r in rs)),groups={},comparisons={})
 for a in sorted(expected):
  for lang in ['all','en','fi']:
   v=[r for r in rs if r['id']==a and(lang=='all'or r['language']==lang)]
   if not v:continue
   z=REF.summary(v);corners=[r for r in v if r['CMm5']]
   z['CMm5_corners']=[{f:r[f]for f in ['trial','language','book','S2','E8','bins','event_bins','rank_bins','class_histogram','M','passages','R','J','largest','n5']}for r in corners]
   z['CMm5_corner_scalar']={f:describe([r[f]for r in corners])for f in ['S2','E8','R','J','M','largest','n5','passages','closures_m']}
   eye={'S2':66,'E8':15/66,'R':363,'J':111,'M':12,'largest':5,'n5':18,'passages':18,'closures_m':7}
   z['CMm5_corner_Eye_midrank']={f:dict(value=x,midrank=(sum(r[f]<x for r in corners)+.5*sum(r[f]==x for r in corners))/len(corners)if corners else None)for f,x in eye.items()}
   out['groups'][a+'/'+lang]=z
 contrasts=[('R63_W1_BX',b)for b in ['K0_W1','K0_F1','R63_W1_BX_NULL','R63_BX','R63_W2']]+[(a,b)for a in ['R63_BX','R63_W2']for b in ['K0_F1','K0_W1']]
 for a,b in contrasts:
  for lang in ['all','en','fi']:
   av,bv=join([r for r in rs if lang=='all'or r['language']==lang],a,b)
   if av:out['comparisons'][a+':'+b+'/'+lang]={f:paired([r[f]for r in av],[r[f]for r in bv])for f in ['CMm5','CMm','CM','CM5','CM5F','RUN5','FS5']}
 av,bv=join(rs,'R63_W1_BX','R63_W1_BX_NULL');out['original_null_common_S2_band']={}
 for x,y in itertools.product([False,True],repeat=2):
  vv=[(a,b)for a,b in zip(av,bv)if a['gates']['S2_band']==x and b['gates']['S2_band']==y]
  out['original_null_common_S2_band'][str(int(x))+str(int(y))]=dict(n=len(vv),CMm5=paired([a['CMm5']for a,b in vv],[b['CMm5']for a,b in vv]))
 out['decision']=decision(rs);return out
def renderer(z,label):return REF.renderer(z,label)
