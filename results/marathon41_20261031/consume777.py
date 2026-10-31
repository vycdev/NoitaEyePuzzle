print('777_CONSUMER_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
from laws777 import *
EVENTS=['CM','CMm','MF','CM5','CM5F','CMm5','RUN5','LATE4','LCM','joint']
REFS=['K0_W1','K0_F1','R_6_3_W2'];TARGET=dict(S2=66,E8=.227,R=363,J=111,M=12,largest=5,n5=18,passages=18,X=6,closures_m=7,histogram_distance=0)
GAP=read(ROOT/'results/coded_reader_cover_20261030/EYE_GAPS.json')['pooled'];EYE_OMEGA=sum(v for g,v in GAP.items()if int(g)%2)/sum(GAP.values());assert EYE_OMEGA==60/132
TARGET['Omega']=EYE_OMEGA
FAMILY=read(D/'PROTOCOL.json')['scoreboard_families']
FAMILY_SEAL=digest(FAMILY)
def rowcheck(r,stage=None):
 assert stage is None or r['stage']==stage,'pilot pooled into main'
 assert r['role_seal']==digest([r['trial'],r['id'],r['stage'],r['packet_hash']]),'arm swapped'
 a=r['id'].removesuffix('_NULL');assert a in BUILT+REFS+['K0_W2','TWIN41_W2','A'],'unknown arm'
 if a in BUILT:
  assert r['w']==2 and r['mode']=='unfenced'and r['settling']==3 and r['fair_plan_hash']==digest(plan(3)),'wrong fair BACK/dial'
  assert r['law_seal']==digest([a,FAMILY[a],3]),'late family'
 elif a in REFS:
  assert r['w']==(2 if a=='R_6_3_W2'else 1),'reference dial changed'
  assert r.get('settling',0)==0 and r.get('back',0)==0,'BACK applied to reference'
  assert r['mode']==('F4'if a=='K0_F1'else'unfenced'),'reference fence changed'
 ss=r['component_sizes'];assert sum(ss)==r['R']and len(ss)==r['J']and sum(ss)-len(ss)==r['M_graph'];assert max(ss,default=0)==r['largest'];assert ss.count(5)==r['n5'],'wrong n5'
 assert r['M']==r['merged_windows'],'legacy graph rank read as M'
 assert r['bins']==[sum(r['lag'][a:b])for a,b in[(0,4),(4,8),(8,16),(16,32),(32,64)]]
 assert r['S2']==sum(r['bins'][:4])and r['E8']==(sum(r['bins'][:2])/r['S2']if r['S2']else None)
 assert r['gates']['S2_band']==(45<=r['S2']<=95),'exclusive S2 boundary'
 assert r['LATE4']==(r['bins'][3]>=28 and r['bins'][2]<=24),'wrong LATE4'
 assert r['MF']==(r['M']>=12 and r['closures_m']>=7 and r['noncommuting']>=119 and r['triangle_agreements']>=25 and r['triangle_failures']==0)
 assert r['CMm']==(r['MF']and all(r['gates'][k]for k in['no_doubles','S2_band','bin1','bin2','R_band','J_band']))
 assert r['CMm5']==(r['CMm']and r['largest']<=5)and r['LCM']==(r['CMm']and r['LATE4'])
 assert r['RUN5']==(r['largest']<=5 and r['n5']>=12)
 if 'gap_counts'in r:
  gc=r['gap_counts'];assert len(gc)==11;assert r['Omega']==(sum(gc[1::2])/sum(gc)if sum(gc)else None),'wrong Omega'
 return True
def validate(rs,expected=None,stage=None):
 if expected is not None:assert dict(collections.Counter(r['id']for r in rs))==expected,'input row counts'
 assert len({(r['trial'],r['id'])for r in rs})==len(rs),'duplicate row'
 for r in rs:rowcheck(r,stage)
 by={(r['trial'],r['id']):r for r in rs}
 for r in rs:
  if r['control']:
   p=by.get((r['trial'],r['id'].removesuffix('_NULL')));assert p is not None and p['packet_hash']==r['parent_hash'],'unmatched own null'
 return True
def join(rs,a,b,strict=False):
 aa={r['trial']:r for r in rs if r['id']==a};bb={r['trial']:r for r in rs if r['id']==b};assert len(aa)==sum(r['id']==a for r in rs)and len(bb)==sum(r['id']==b for r in rs)
 if strict:assert aa.keys()==bb.keys(),'unmatched original blocks'
 ts=sorted(aa.keys()&bb.keys());xs=[aa[t]for t in ts];ys=[bb[t]for t in ts]
 for x,y in zip(xs,ys):
  assert all(x[k]==y[k]for k in ['trial','index','book','language','stage']),'wrong pair'
  if b==a+'_NULL':assert y['parent_hash']==x['packet_hash'],'unmatched own null'
 return xs,ys
def mid(values,t):return(sum(x<t for x in values)+.5*sum(x==t for x in values))/len(values)if values else None
def summary(v):
 fields=['S2','E8','R','J','M','M_graph','largest','n5','X','closures_m','histogram_distance','Omega',*FLOORS]
 z=dict(n=len(v),scalar={f:desc([r.get(f)for r in v])for f in fields},raw_bins=[desc([r['bins'][b]for r in v])for b in range(5)],event_bins=[desc([r['event_bins'][b]for r in v])for b in range(5)],rank_bins=[desc([r['rank_bins'][b]for r in v])for b in range(5)],events={f:ev(r[f]for r in v)for f in EVENTS},gates={k:ev(r['gates'][k]for r in v)for k in v[0]['gates']},merged_floors={k:ev(c(r)for r in v)for k,c in dict(M=lambda r:r['M']>=12,closures_m=lambda r:r['closures_m']>=7,noncommuting=lambda r:r['noncommuting']>=119,triangle=lambda r:r['triangle_agreements']>=25 and r['triangle_failures']==0).items()},n5_cuts={str(c):ev(r['largest']<=5 and r['n5']>=c for r in v)for c in [8,12,16]},largest_le5=ev(r['largest']<=5 for r in v),whole_histogram_counts=dict(collections.Counter(canon(r['class_histogram'])for r in v)),histogram_by_size={str(k):desc([1027-r['R']if k==1 else r['component_sizes'].count(k)for r in v])for k in sorted({1}|{s for r in v for s in r['component_sizes']})},CMm5_corners=[{k:r[k]for k in ['trial','language','class_histogram','bins','event_bins','rank_bins','R','J','M','n5','LATE4','LCM']}for r in v if r['CMm5']])
 def gates(r):return dict(M=r['M']>=12,closures_m=r['closures_m']>=7,noncommuting=r['noncommuting']>=119,triangle=r['triangle_agreements']>=25 and r['triangle_failures']==0,**{k:r['gates'][k]for k in ['no_doubles','S2_band','bin1','bin2','R_band','J_band']},largest=r['largest']<=5)
 z['first_failure_merged']=dict(collections.Counter(next((k for k,x in gates(r).items()if not x),'PASS')for r in v));z['first_failure_CM']=dict(collections.Counter(r['first_failed']for r in v));z['Eye_midrank']={f:mid([r[f]for r in v if r.get(f)is not None],t)for f,t in TARGET.items()};z['Eye_midrank_raw_bins']=[mid([r['bins'][b]for r in v],t)for b,t in enumerate([4,11,17,34,17])];z['Eye_midrank_event_bins']=[mid([r['event_bins'][b]for r in v],t)for b,t in enumerate(V772.EYE_EVENT)];z['Eye_midrank_rank_bins']=[mid([r['rank_bins'][b]for r in v],t)for b,t in enumerate(V772.EYE_RANK)]
 rank=z['Eye_midrank']['Omega'];z['Omega_two_sided_placement']=2*min(rank,1-rank)if rank is not None else None
 corners=[r for r in v if r['CMm5']];z['within_CMm5']={f:dict(n=len(corners),target=t,central95=desc([r[f]for r in corners])['central95'],inside=bool(corners)and desc([r[f]for r in corners])['central95'][0]<=t<=desc([r[f]for r in corners])['central95'][1])for f,t in [('R',363),('J',111),('M',12)]};z['late_given_CMm5']=ev(r['LATE4']for r in corners)
 return z
def pairtable(xs,ys):return {f:ptest([r[f]for r in xs],[r[f]for r in ys])for f in ['CMm5','CMm','LATE4','LCM','RUN5']}
def tables(rs,expected,stage):
 validate(rs,expected,stage);arms=sorted(expected);z=dict(stage=stage,input_counts=expected,groups={},comparisons={},common_block_band={})
 for a in arms:
  for lang in ['all','en','fi']:
   v=[r for r in rs if r['id']==a and(lang=='all'or r['language']==lang)]
   if v:z['groups'][a+'/'+lang]=summary(v)
 for a in [x for x in BUILT+['A']if x in expected]:
  for b in [x for x in REFS+[a+'_NULL']if x in expected]:
   for lang in ['all','en','fi']:
    v=[r for r in rs if lang=='all'or r['language']==lang];xs,ys=join(v,a,b,strict=b in REFS)
    if xs:z['comparisons'][a+':'+b+'/'+lang]=pairtable(xs,ys)
  if a+'_NULL'in expected:
   xs,ys=join(rs,a,a+'_NULL');z['common_block_band'][a]={}
   for x,y in itertools.product([False,True],repeat=2):
    vv=[(r,s)for r,s in zip(xs,ys)if r['gates']['S2_band']==x and s['gates']['S2_band']==y];z['common_block_band'][a][str(int(x))+str(int(y))]=dict(n=len(vv),CMm5=ptest([r['CMm5']for r,s in vv],[s['CMm5']for r,s in vv]))
 return z
def primitives(z,a):
 g=z['groups'][a+'/all'];p=z['comparisons'];null=a+'_NULL';refs=[r for r in REFS if r+'/all'in z['groups']]
 return dict(CMm5_p=[p[a+':'+r+'/all']['CMm5']['p_R']for r in refs+[null]],missing_reference=len(refs)!=3,null_corners=z['groups'][null+'/all']['events']['CMm5']['k'],above_null=p[a+':'+null+'/all']['CMm5']['p_R'],late_share=g['late_given_CMm5']['rate']or 0,T_inside=all(x['inside']for x in g['within_CMm5'].values()),E8=g['scalar']['E8']['median'],Omega_out=g['Omega_two_sided_placement']is None or g['Omega_two_sided_placement']<=.02,S2=g['scalar']['S2']['median'],bin1=g['raw_bins'][0]['median'],late_p=p[a+':R_6_3_W2/all']['LATE4']['p_R'])
def decide(st,d):
 if not st['controls_done']or st['failed_control']or st['logic_repairs']>2 or st['no_value_repairs']>4 or st['formatting_repairs']>3:return'FAILED_CONTROL'
 if not st['complete']:return'INCOMPLETE'
 if st['instrument']is False:return'INSTRUMENT_WEAK'
 if not st['eligible']:return'NO_ELIGIBLE_ARM'
 if st['killed']:return'KILLED'
 if d['null_corners']>=1 and d['above_null']>=.01:return'NULL_REACHES'
 if not st['powered']:return'UNPOWERED_COHORT'
 above=not d['missing_reference']and all(p<.01 for p in d['CMm5_p'])
 if above and d['late_share']>=.25 and d['T_inside']and abs(d['E8']-.227)<=.10 and not d['Omega_out']:return'CANDIDATE'
 if above:return'PARTIAL'
 if 45<=d['S2']<=95 and d['bin1']<=6 and d['late_p']<.01:return'LATE_ONLY'
 return'NONE'
def finalizer(z,a):return decide(state(),primitives(z,a))
def renderer(z,labels):
 lines=['Verdicts: '+canon(labels),'','|Cell|n|S2|raw bins|J|M|LATE4|MF|CMm5|LCM|','|---|---:|---:|---|---:|---:|---|---|---|---|']
 for a,g in z['groups'].items():
  if not a.endswith('/all'):continue
  lines.append('|'+a[:-4]+'|'+str(g['n'])+'|'+str(g['scalar']['S2']['median'])+'|'+str([x['median']for x in g['raw_bins']])+'|'+str(g['scalar']['J']['median'])+'|'+str(g['scalar']['M']['median'])+'|'+'|'.join(str(g['events'][f]['k'])+' '+str(g['events'][f]['exact95'])for f in ['LATE4','MF','CMm5','LCM'])+'|')
 return'\n'.join(lines)+'\n'
