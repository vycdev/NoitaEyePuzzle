print('779_REDUCER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base779 import *
import reduce775 as V775
from functools import lru_cache
EVENTS=[*V775.EVENTS,'LATE4']
TEST_EVENTS=['CMm5','CMm','CM','CM5','CM5F','RUN5','FS5','LATE4']
LABELS=['FAILED_CONTROL','INCOMPLETE','NO_TEXT','INSTRUMENT_WEAK','NULL_REACHES','UNPOWERED','SB3_K0','SB3_LEADS','SB3_EVEN','SB3_LEAN']
def augment(r):
 z=V775.augment(r);z['LATE4']=z['bins'][3]>=28 and z['bins'][2]<=24;return z
def fork_details(ct):
 out={}
 for name,(i,j,lo,hi)in {'MASK1':(0,1,24,49),'MASK2':(6,8,20,42)}.items():
  target=[any(a==i and b==j and t==x for a,b,t in ALL_SITES)for x in range(lo,hi)]
  bits=[ct[i][x]==ct[j][x]for x in range(lo,hi)];prefix=[]
  for end in range(1,len(bits)+1):prefix.append(bits[:end]==target[:end])
  first=next((t-S.FORK[i,j]for t in range(S.FORK[i,j]+1,min(L[i],L[j]))if ct[i][t]==ct[j][t]),None)
  out[name]=dict(exact=bits==target,prefix=prefix,first_return=first)
 out['both4']=all(out[x]['first_return']==4 for x in ['MASK1','MASK2']);return out
def measured(q):
 r=V775.measured(q)
 for f in ['text_tag','site_scope']:r[f]=q[f]
 r['fork']=fork_details(q['S']);return augment(r)
@lru_cache(None)
def expected_hash(a):return digest(plan779(a))
def validate(rs,stage,expected=None,admitted=None):
 if expected is not None:assert dict(collections.Counter(r['id']for r in rs))==expected,'row counts before reduction'
 seen=set()
 for r in rs:
  a=r['id'].removesuffix('_NULL');assert a in SPECS;_,bx,scope,w,mode=SPECS[a]
  assert(r['w'],r['back'],r['back_short'],r['mode'],r['site_scope'])==(w,3 if bx else 0,False,mode,scope),'wrong text/dial'
  assert r['text_tag']==r['source_tag']==text_tag(a)and r['plan_hash']==expected_hash(a),'wrong plan'
  assert r['back_variant']==('BX'if bx else'unchanged')
  key=r['trial'],r['id'];assert key not in seen;seen.add(key)
  assert r['stage']==stage and r['trial']>=779000000,'stage or namespace pooling'
  if admitted is not None:assert r['trial']in admitted,'dropped trial retained'
  assert r['role_seal']==digest([r['trial'],r['id'],stage,r['packet_hash']])
  ss=r['component_sizes'];assert sorted(ss)==ss and all(x>1 for x in ss)
  assert(r['R'],r['J'],r['graph_M'])==(sum(ss),len(ss),sum(ss)-len(ss))
  assert r['M']==r['merged_windows'],'legacy graph rank as M'
  assert r['class_histogram']=={str(k):v for k,v in collections.Counter(ss).items()}
  assert r['bins']==[sum(r['lag'][a:b])for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
  assert r['S2']==sum(r['lag'][:32])and r['E8']==(sum(r['lag'][:8])/r['S2']if r['S2']else None)
  fresh=augment(r)
  for f in [*EVENTS,'largest','n5','gates','hits','merged_gates','first_failed','first_failed_merged']:assert canon(r[f])==canon(fresh[f]),f
 by={(r['trial'],r['id']):r for r in rs}
 for r in rs:
  if r['control']:
   p=by.get((r['trial'],r['id'].removesuffix('_NULL')));assert p and p['packet_hash']==r['parent_hash'],'unmatched null'
 for a,b in [(PRIMARY[0],x)for x in PRIMARY[1:]]:
  if any(r['id']==b for r in rs):join(rs,a,b)
 return True
def join(rs,a,b):
 aa={r['trial']:r for r in rs if r['id']==a};bb={r['trial']:r for r in rs if r['id']==b};ts=sorted(aa.keys()&bb.keys())
 av=[aa[t]for t in ts];bv=[bb[t]for t in ts]
 if b==a+'_NULL':assert bb.keys()<=aa.keys()
 for x,y in zip(av,bv):
  assert all(x[f]==y[f]for f in ['trial','index','stage','book','language']),'pairing across trials'
  if x['text_tag']==y['text_tag']:assert x['source_hash']==y['source_hash']
  if b==a+'_NULL':assert y['parent_hash']==x['packet_hash']
 return av,bv
def pair_table(av,bv,fields=TEST_EVENTS):return{f:paired([r[f]for r in av],[r[f]for r in bv])for f in fields}
def summary(v):
 z=V775.summary(v);z['events']={f:event([bool(r[f])for r in v])for f in EVENTS}
 z['whole_histograms']=dict(collections.Counter(canon(r['class_histogram'])for r in v))
 z['fork']={m:dict(exact=event([r['fork'][m]['exact']for r in v]),prefix=[event([r['fork'][m]['prefix'][j]for r in v])for j in range(len(v[0]['fork'][m]['prefix']))],first_return_histogram=dict(collections.Counter(str(r['fork'][m]['first_return'])for r in v)))for m in ['MASK1','MASK2']}
 z['fork']['both4']=event([r['fork']['both4']for r in v])
 corners=[r for r in v if r['CMm5']]
 z['CMm5_corners']=[dict(trial=r['trial'],language=r['language'],histogram=r['class_histogram'],bins=r['bins'],event_bins=r['event_bins'],rank_bins=r['rank_bins'],n5=r['n5'],S2=r['S2'],M=r['M'],R=r['R'],J=r['J'],largest=r['largest'])for r in corners]
 z['eye_within_CMm5']={f:dict(value=x,midrank=(sum(r[f]<x for r in corners)+.5*sum(r[f]==x for r in corners))/len(corners)if corners else None,n=len(corners))for f,x in [('R',363),('J',111),('M',12),('largest',5),('n5',18),('S2',66)]}
 return z
def report_pair(av,bv):
 fs={'largest_le5':lambda r:r['largest']<=5,'MF':lambda r:r['MF'],'CMm':lambda r:r['CMm'],'CMm5':lambda r:r['CMm5'],'S2_band':lambda r:r['gates']['S2_band'],'R_band':lambda r:r['gates']['R_band'],'J_band':lambda r:r['gates']['J_band'],'bin1':lambda r:r['gates']['bin1']}
 return{k:paired([f(r)for r in av],[f(r)for r in bv])for k,f in fs.items()}
def tables(rs,stage,expected=None,admitted=None):
 validate(rs,stage,expected,admitted);out=dict(stage=stage,groups={},comparisons={},row_counts=dict(collections.Counter(r['id']for r in rs)),report_pairs={})
 for a in sorted({r['id']for r in rs}):
  for lang in ['all','en','fi']:
   v=[r for r in rs if r['id']==a and(lang=='all'or r['language']==lang)]
   if v:out['groups'][a+'/'+lang]=summary(v)
 for b in PRIMARY[1:]:
  for lang in ['all','en','fi']:
   av,bv=join([r for r in rs if lang=='all'or r['language']==lang],PRIMARY[0],b)
   if av:out['comparisons'][PRIMARY[0]+':'+b+'/'+lang]=pair_table(av,bv)
 for a,b in [('R63_BXL2','R63_BX'),('K0_W1L','K0_W1'),('R63_BXL1','R63_SB3L'),('K0_SB3L','R63_SB3L')]:
  for lang in ['all','en','fi']:
   av,bv=join([r for r in rs if lang=='all'or r['language']==lang],a,b)
   if av:out['report_pairs'][a+':'+b+'/'+lang]=report_pair(av,bv)
 av,bv=join(rs,PRIMARY[0],PRIMARY[3]);out['original_null_common_S2_band']={}
 for x,y in itertools.product([False,True],repeat=2):
  vv=[(a,b)for a,b in zip(av,bv)if a['gates']['S2_band']==x and b['gates']['S2_band']==y]
  out['original_null_common_S2_band'][str(int(x))+str(int(y))]=dict(n=len(vv),CMm5=paired([a['CMm5']for a,b in vv],[b['CMm5']for a,b in vv]))
 out['decision']=dict(groups={a[:-4]:g['events']for a,g in out['groups'].items()if a.endswith('/all')},pairs={a[:-4]:p for a,p in out['comparisons'].items()if a.endswith('/all')})
 return out
def finalizer(z,folder=D):
 s=state(folder)
 if not s['controls_done']or s['failed_control']or s['logic_repairs']>2 or s['no_value_repairs']>4 or s['formatting_repairs']>3:return'FAILED_CONTROL'
 if not s['complete']or s.get('no_value_rate_failed'):return'INCOMPLETE'
 if s['source_failed']:return'NO_TEXT'
 if not s['instrument']:return'INSTRUMENT_WEAK'
 ps=z['pairs'];pre=PRIMARY[0]+':'
 if ps[pre+PRIMARY[3]]['CMm5']['p_R']>=.01 and z['groups'][PRIMARY[3]]['CMm5']['count']>=1:return'NULL_REACHES'
 if not s['powered']:return'UNPOWERED'
 if any(ps[pre+a]['CMm5']['p_K']<.01 for a in PRIMARY[1:3]):return'SB3_K0'
 if all(ps[pre+a]['CMm5']['p_R']<.01 for a in PRIMARY[1:]):return'SB3_LEADS'
 if ps[pre+PRIMARY[3]]['CMm5']['p_R']<.01 and all(5*ps[pre+a]['CMm5']['n10']>=2*(ps[pre+a]['CMm5']['n10']+ps[pre+a]['CMm5']['n01'])for a in PRIMARY[1:3]):return'SB3_EVEN'
 return'SB3_LEAN'
def far_label(rs):
 av,bv=join(rs,'R63_BXL2','R63_BX')
 if not av:return dict(label='NOT_RUN')
 pair=paired([r['largest']<=5 for r in av],[r['largest']<=5 for r in bv]);a=sum(r['largest']<=5 for r in av);b=sum(r['largest']<=5 for r in bv);ma=sum(r['MF']for r in av);mb=sum(r['MF']for r in bv)
 label='FAR_CURES'if pair['p_R']<.01 and a>=2*b and 5*ma>=4*mb else'FAR_PART'if pair['p_R']<.01 else'FAR_NONE'
 return dict(label=label,n=len(av),largest_le5_counts=[a,b],MF_counts=[ma,mb],paired=pair)
def renderer(z,label):
 return V775.renderer(z,label).replace('|Cell|n|M|','|Cell|n|M|')
