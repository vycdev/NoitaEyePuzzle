print('782_REDUCER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base782 import *
EVENTS=[*V779.EVENTS,'LATE5'];TEST_EVENTS=['CMm5','CMm','CM','CM5F','RUN5','LATE5']
K_LABELS=['FAILED_CONTROL','INCOMPLETE','NO_TEXT','INSTRUMENT_WEAK','UNPOWERED','K0_CATCHES','K0_CLOSES','K0_BEHIND','K0_BOUNDED']
R_LABELS=['FAILED_CONTROL','INCOMPLETE','NOT_BUILT','INSTRUMENT_WEAK','UNPOWERED','RAILS_OUT','RAILS_KEEP','RAILS_COST','RAILS_MIXED']
def augment(r):
 z=V779.augment(r);b=z['bins'];z['LATE5']=45<=z['S2']<=95 and b[0]<=6 and b[1]>=8 and b[2]<=24 and b[3]>=28 and b[4]<=24;return z
def legal_key(k,machine):
 assert k['id']==machine and sorted(k['deck'])==list(range(83))and sorted(k['S'])==list(range(83))
 assert len(set(k['read']))==len(k['read'])and all(sorted(u)==list(range(83))for u in k['actions'])
 if machine=='IRREG_R6_3':
  assert k['kind']=='IRREG'and k['d']==3 and k['guard']is False and k['S']==[(x+1)%83 for x in range(83)]
  bank=set(k['read']);assert all((x+1)%83 not in bank for x in bank)
  for U in k['actions']:assert {k['S'].index(U[p])for p in bank}==bank
 else:assert k['kind']==('RAIL'if machine=='R_6_3'else'K0')
 return True
def measured(q):
 if not q['control']:legal_key(q['key'],SPECS[q['id']][0])
 r=V779.measured(q);r.update(omega(q['S']));return augment(r)
def validate(rs,stage,expected=None,admitted=None):
 if expected is not None:assert dict(collections.Counter(r['id']for r in rs))==expected,'row counts before reduction'
 # Pinned779 validation checks plans, rows, sources, n5, inclusive bands and matched joins.
 V779.validate(rs,stage,expected,admitted)
 for r in rs:
  assert r['trial']>=782000000,'779 pooled into main'
  ov=GAP.ov(r['raw_short']);assert all(r[f]==v for f,v in ov.items()),'Omega parity or gap mismatch'
  assert len(r['raw_short'])==11
  assert r['LATE5']==augment(r)['LATE5']
 return True
join=V779.join
pair_table=lambda a,b:{f:paired([r[f]for r in a],[r[f]for r in b])for f in TEST_EVENTS}
def summary(v):
 z=V779.summary(v);z['events']={f:event([bool(r[f])for r in v])for f in EVENTS};z['omega']=omega_summary(v)
 z['gaps2_12']=[describe([r['raw_short'][i]for r in v])for i in range(11)]
 c=[r for r in v if r['CMm5']];z['corner_omega']=omega_summary(c)if c else None
 z['CMm5_corners']=[{**{f:r[f]for f in ['trial','book','language','S2','E8','bins','event_bins','rank_bins','R','J','M','X','passages','closures','closures_m','largest','n5','class_histogram','O','V','total','Omega','raw_short']}}for r in c]
 z['CMm5_corner_distributions']={f:describe([r[f]for r in c])for f in ['S2','E8','R','J','M','X','passages','closures','closures_m','largest','n5']if c}
 remaining=v;chain={}
 for name,fn in [('largest_le5_and_MF',lambda r:r['largest']<=5 and r['MF']),('S2',lambda r:r['gates']['S2_band']),('bin1',lambda r:r['gates']['bin1']),('bin2',lambda r:r['gates']['bin2']),('R',lambda r:r['gates']['R_band']),('J',lambda r:r['gates']['J_band'])]:
  before=len(remaining);remaining=[r for r in remaining if fn(r)];chain[name]=dict(before=before,after=len(remaining),exact95=interval(len(remaining),before)if before else None)
 z['requested_chain']=chain
 eye={'R':363,'J':111,'M':12,'largest':5,'n5':18,'S2':66,'E8':15/66,'Omega':60/132,'total':132,'passages':18,'closures_m':7,'X':6}
 z['eye_all_and_corner']={which:{f:dict(value=x,n=len(vv),midrank=(sum(r[f]<x for r in vv)+.5*sum(r[f]==x for r in vv))/len(vv)if vv else None)for f,x in eye.items()}for which,vv in [('all',v),('CMm5',c)]}
 z['eye_corner_bins']={field:[dict(value=x,n=len(c),midrank=(sum(r[field][i]<x for r in c)+.5*sum(r[field][i]==x for r in c))/len(c)if c else None)for i,x in enumerate(target)]for field,target in [('bins',[4,11,17,34,17]),('event_bins',V779.V775.V.EYE_EVENT),('rank_bins',V779.V775.V.EYE_RANK)]}
 return z
PAIRS=[(a,b)for a in PRIMARY[:2]for b in DIALS]+[('IRREG_SB3L','R63_SB3L')]+[(a,a+'_NULL')for a in PRIMARY[1:]]
REPORT_PAIRS=[('K0_F2L','K0_F1L'),('K0_LOW_F2L','K0_F2L')]
def tables(rs,stage,expected=None,admitted=None):
 validate(rs,stage,expected,admitted);out=dict(stage=stage,groups={},comparisons={},report_pairs={},row_counts=dict(collections.Counter(r['id']for r in rs)))
 for a in sorted({r['id']for r in rs}):
  for lang in ['all','en','fi']:
   v=[r for r in rs if r['id']==a and(lang=='all'or r['language']==lang)]
   if v:out['groups'][a+'/'+lang]=summary(v)
 for name,pp in [('comparisons',PAIRS),('report_pairs',REPORT_PAIRS)]:
  for a,b in pp:
   for lang in ['all','en','fi']:
    av,bv=join([r for r in rs if lang=='all'or r['language']==lang],a,b)
    if av:out[name][a+':'+b+'/'+lang]=pair_table(av,bv)
 out['original_null_common_S2_band']={}
 for a in PRIMARY[1:]:
  av,bv=join(rs,a,a+'_NULL');out['original_null_common_S2_band'][a]={}
  for x,y in itertools.product([False,True],repeat=2):
   vv=[(a,b)for a,b in zip(av,bv)if a['gates']['S2_band']==x and b['gates']['S2_band']==y]
   out['original_null_common_S2_band'][a][str(int(x))+str(int(y))]=dict(n=len(vv),CMm5=paired([a['CMm5']for a,b in vv],[b['CMm5']for a,b in vv]))
 out['decision']=decision(out);return out
def decision(z,lang='all'):
 return dict(groups={k.split('/')[0]:g for k,g in z['groups'].items()if k.endswith('/'+lang)},pairs={k.split('/')[0]:p for k,p in z['comparisons'].items()if k.endswith('/'+lang)})
def finalizer(z,folder=D):
 s=state(folder);r=s['repairs'];failed=not s['controls_done']or s['failed_control']or len(r['logic'])>2 or len(r['no_value'])>4 or len(r['formatting'])>3
 if failed:return dict(K0='FAILED_CONTROL',rails='FAILED_CONTROL')
 def part(which):
  if not s['complete']or s['no_value_rate_failed']:return'INCOMPLETE'
  built=[a for a in DIALS if s['built'].get(a)=='BUILT']
  if which=='K0'and(s['source_failed_K0']or not built):return'NO_TEXT'
  if which=='rails'and s['built'].get('IRREG_SB3L')!='BUILT':return'NOT_BUILT'
  if not s['instrument']:return'INSTRUMENT_WEAK'
  if not s['powered_'+which]:return'UNPOWERED'
  ps=z['pairs'];g=z['groups']
  def p(a,b):return ps[a+':'+b]['CMm5']
  def share(a,b):
   q=p(a,b);return q['n10'],q['n10']+q['n01']
  if which=='K0':
   eligible=[a for a in built if p(a,a+'_NULL')['p_R']<.01]
   for label,num,den in [('K0_CATCHES',2,5),('K0_CLOSES',1,4)]:
    for a in eligible:
     q=p('R63_SB3L',a);d=q['n01']+q['n10']
     if d and den*q['n01']>=num*d and(label=='K0_CATCHES'or 5*q['n01']<2*d):return label
   if built and all(p('R63_SB3L',a)['p_R']<.01 and 4*p('R63_SB3L',a)['n01']<p('R63_SB3L',a)['n01']+p('R63_SB3L',a)['n10']for a in built):return'K0_BEHIND'
   return'K0_BOUNDED'
  gi=g['IRREG_SB3L'];b=gi['omega']['b'];cb=gi['corner_omega']['b']if gi.get('corner_omega')else None;nc=gi['events']['CMm5']['count']
  if b<=.02:return'RAILS_OUT'
  w,d=share('IRREG_SB3L','R63_SB3L')
  if p('IRREG_SB3L','IRREG_SB3L_NULL')['p_R']<.01 and all(p('IRREG_SB3L',a)['p_R']<.01 for a in built)and d and 5*w>=2*d and b>.02 and(nc<16 or cb is not None and cb>.02):return'RAILS_KEEP'
  if p('IRREG_SB3L','R63_SB3L')['p_K']<.01 and d and 4*w<d:return'RAILS_COST'
  return'RAILS_MIXED'
 return dict(K0=part('K0'),rails=part('rails'))
def renderer(z,label):
 lines=['Labels: '+canon(label),'','|Cell|n|S2|raw bins|E8|Omega / b|J|M|largest|MF|CMm|CMm5|CM5F|LATE5|','|---|---:|---:|---|---:|---|---:|---:|---:|---:|---|---|---|---|']
 for k,g in sorted(z['groups'].items()):
  if not k.endswith('/all'):continue
  sc=g['scalar'];ev=g['events'];lines.append('|'+k[:-4]+'|'+str(g['n'])+'|'+str(sc['S2']['median'])+'|'+str([b['median']for b in g['raw_bins']])+'|'+str(sc['E8']['median'])+'|'+str(g['omega']['Omega']['median'])+' / '+str(g['omega']['b'])+'|'+ '|'.join(str(sc[f]['median'])for f in ['J','M','largest'])+'|'+str(ev['MF']['count'])+'|'+ '|'.join(str(ev[f]['count'])+' '+str(ev[f]['exact95'])for f in ['CMm','CMm5','CM5F','LATE5'])+'|')
 return'\n'.join(lines)+'\n'
