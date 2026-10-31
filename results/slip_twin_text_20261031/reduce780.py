print('780_REDUCER_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
from runtime780 import *
PAIRS=[(a,b)for a in MACHINES for b in REFS+[a+'_NULL']]+[('TWS_SB3L','TW_SB3L'),('TW_BX','TW_SB3L'),('TWS_BX','TW_BX')]
ENDPOINTS=['CMm5','CMm','CM','CM5F','RUN5','LATE4','LCM','LATE5']
def late5(r):return 45<=r['S2']<=95 and r['bins'][0]<=6 and r['bins'][1]>=8 and r['bins'][2]<=24 and r['bins'][3]>=28 and r['bins'][4]<=24
def regate(r):
 z=dict(r);ss=z['component_sizes'];z.update(R.gates(z));z.update(largest=max(ss,default=0),n5=ss.count(5));z['RUN5']=z['largest']<=5 and z['n5']>=12;z['CM5']=z['CM']and z['largest']<=5;z['CM5F']=z['CM5']and z['RUN5'];z['NOBIN5']=z['NOBIN']and z['largest']<=5;z['NOBIN5F']=z['NOBIN5']and z['RUN5'];z['FS5']=z['RUN5']and z['joint']and z['gates']['S2_band']
 z['MF']=z['M']>=12 and z['closures_m']>=7 and z['hits']['triangle_agreements']and z['hits']['noncommuting'];z['CMm']=z['MF']and all(z['gates'][k]for k in ['no_doubles','S2_band','bin1','bin2','R_band','J_band']);z['CMm5']=z['CMm']and z['largest']<=5;z['CMm5F']=z['CMm5']and z['RUN5'];z['LATE4']=z['bins'][3]>=28 and z['bins'][2]<=24;z['LCM']=z['CMm']and z['LATE4'];z['LATE5']=late5(z);return z
def rowcheck(r,stage):
 assert r['stage']==stage,'stage pooling';assert r['role_seal']==digest([r['trial'],r['id'],stage,r['packet_hash']]),'role seal';assert r['trial']>=780000000,'777 pooled into main'
 a=r['id'].removesuffix('_NULL');assert a in PRIMARY+REPORT+['K0_W1','R_6_3_W2']
 kind=spec(a);settle=3 if kind in ['SB3L','BX']else 0
 assert(r['text_kind'],r['settling'])==(kind,settle),'BACK or L32 applied asymmetrically'
 assert r['plan_hash']==digest(plan780(kind,settle)),'wrong text plan'
 assert r['w']==(3 if kind=='SB3L'else 2 if kind in ['BX','W2']else 1),'wrong width'
 assert r['mode']==('F4'if kind=='F1L'else'unfenced'),'wrong fence'
 ss=r['component_sizes'];assert ss==sorted(ss)and min(ss,default=2)>1
 assert(r['R'],r['J'],r['M_graph'])==(sum(ss),len(ss),sum(ss)-len(ss));assert r['M']==r['merged_windows'],'legacy graph rank as M';assert r['class_histogram']=={str(k):v for k,v in collections.Counter(ss).items()}
 assert r['bins']==[sum(r['lag'][a:b])for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]];assert r['S2']==sum(r['lag'][:32]);assert r['E8']==(sum(r['lag'][:8])/r['S2']if r['S2']else None)
 fresh=regate(r)
 for f in EVENTS+['largest','n5','gates','hits','first_failed']:assert canon(fresh[f])==canon(r[f]),f
 assert len(r['gap_counts'])==11 and len(r['gaps64'])==63 and r['gap_counts']==r['gaps64'][:11]
 assert r['Omega']==(sum(r['gap_counts'][1::2])/sum(r['gap_counts'])if sum(r['gap_counts'])else None);assert r['gaps_total64']==sum(r['gaps64'])
 return True
def validate(rs,expected,stage,admitted=None):
 assert dict(collections.Counter(r['id']for r in rs))==expected,'input row counts first';assert len({(r['trial'],r['id'])for r in rs})==len(rs)
 by={(r['trial'],r['id']):r for r in rs}
 for r in rs:
  rowcheck(r,stage)
  if admitted is not None:assert r['trial']in admitted,'dropped trial kept'
  if r['control']:
   p=by.get((r['trial'],r['id'].removesuffix('_NULL')));assert p is not None and p['packet_hash']==r['parent_hash'],'unmatched null'
 prim=[a for a in PRIMARY if a in expected]
 if stage in ['pilot','main']:
  sets=[{r['trial']for r in rs if r['id']==a}for a in prim];assert not sets or all(x==sets[0]for x in sets),'one-sided dropped trial'
 return True
def join(rs,a,b,strict=False):
 aa={r['trial']:r for r in rs if r['id']==a};bb={r['trial']:r for r in rs if r['id']==b}
 if strict:assert aa.keys()==bb.keys(),'unmatched trial sets'
 ts=sorted(aa.keys()&bb.keys());av=[aa[t]for t in ts];bv=[bb[t]for t in ts]
 for x,y in zip(av,bv):
  assert all(x[k]==y[k]for k in ['trial','index','book','language']),'wrong trial pairing'
  assert x['stage']==y['stage']or(a,b)==('TW_BX','TW_SB3L')and{x['stage'],y['stage']}=={'main','report'},'wrong stage pairing'
  if x['text_kind']==y['text_kind']:assert x['source_hash']==y['source_hash'],'unpaired source'
  if b==a+'_NULL':assert y['parent_hash']==x['packet_hash'],'unmatched own null'
 return av,bv
def summary(v):
 fields=['S2','E8','R','J','M','M_graph','largest','n5','X','closures_m','histogram_distance','Omega','gaps_total64','b','T_b','F_early','F_late','slope',*FLOORS]
 z=dict(n=len(v),scalar={f:desc([r.get(f)for r in v])for f in fields},raw_bins=[desc([r['bins'][b]for r in v])for b in range(5)],event_bins=[desc([r['event_bins'][b]for r in v])for b in range(5)],rank_bins=[desc([r['rank_bins'][b]for r in v])for b in range(5)],events={f:ev([r[f]for r in v])for f in EVENTS},gates={k:ev([r['gates'][k]for r in v])for k in v[0]['gates']},floor={f:ev([r['hits'][f]for r in v])for f in FLOORS},merged_floors={k:ev([fn(r)for r in v])for k,fn in dict(M=lambda r:r['M']>=12,closures=lambda r:r['closures_m']>=7,noncommuting=lambda r:r['noncommuting']>=119,triangles=lambda r:r['triangle_agreements']>=25 and r['triangle_failures']==0).items()},n5_at={str(k):ev([r['n5']>=k for r in v])for k in [8,12,16]},B15=ev([r['B15']for r in v]),whole_histogram_counts=dict(collections.Counter(canon(r['class_histogram'])for r in v)),histogram_by_size={str(k):desc([1027-r['R']if k==1 else r['component_sizes'].count(k)for r in v])for k in sorted({1}|{s for r in v for s in r['component_sizes']})},largest_quantiles={str(q):float(np.quantile([r['largest']for r in v],q))for q in [.01,.05,.25,.5,.75,.95,.99]},mean_raw_by_lag={str(g):desc([r['lag'][g-1]for r in v])for g in range(1,65)},gaps_by_gap={str(g):desc([r['gaps64'][g-2]for r in v])for g in range(2,65)})
 def gates(r):return dict(M=r['M']>=12,closures_m=r['closures_m']>=7,noncommuting=r['noncommuting']>=119,triangle=r['triangle_agreements']>=25 and r['triangle_failures']==0,**{k:r['gates'][k]for k in ['no_doubles','S2_band','bin1','bin2','R_band','J_band']},largest=r['largest']<=5)
 z['first_failure_merged']=dict(collections.Counter(next((k for k,x in gates(r).items()if not x),'PASS')for r in v));z['first_failure_old']=dict(collections.Counter(r['first_failed']for r in v));z['Eye_midrank']={f:mid([r[f]for r in v if r.get(f)is not None],t)for f,t in TARGET.items()}
 z['Eye_midrank_raw_bins']=[mid([r['bins'][b]for r in v],t)for b,t in enumerate([4,11,17,34,17])];z['Eye_midrank_event_bins']=[mid([r['event_bins'][b]for r in v],t)for b,t in enumerate(V772.EYE_EVENT)];z['Eye_midrank_rank_bins']=[mid([r['rank_bins'][b]for r in v],t)for b,t in enumerate(V772.EYE_RANK)]
 z['fork_zero_weight']={name:{f:ev([r.get('fork_report_only',{}).get(name,{}).get(f,False)for r in v])for f in ['exact','first_return4']}for name in ['E1W1','E4E5']}
 z['Omega_two_sided_placement']=placement([r['Omega']for r in v if r['Omega']is not None],TARGET['Omega']);z['gap_total_two_sided_placement']=placement([r['gaps_total64']for r in v],564)
 corners=[r for r in v if r['CMm5']];z['CMm5_corners']=[{k:r[k]for k in ['trial','language','class_histogram','bins','event_bins','rank_bins','R','J','M','largest','n5','LATE4','LATE5','LCM','E8','Omega','b','gaps_total64']}for r in corners];z['late_given_CMm5']=ev([r['LATE4']for r in corners]);z['within_CMm5']={f:dict(n=len(corners),target=t,central95=desc([r[f]for r in corners])['central95'],inside=bool(corners)and desc([r[f]for r in corners])['central95'][0]<=t<=desc([r[f]for r in corners])['central95'][1],midrank=mid([r[f]for r in corners],t))for f,t in TARGET.items()if f in v[0]}
 rem=v;z['chain']={}
 for f,fn in [('MF',lambda r:r['MF']),('S2',lambda r:r['gates']['S2_band']),('bin1',lambda r:r['gates']['bin1']),('bin2',lambda r:r['gates']['bin2']),('R',lambda r:r['gates']['R_band']),('J',lambda r:r['gates']['J_band'])]:
  n=len(rem);rem=[r for r in rem if fn(r)];z['chain'][f]=dict(before=n,after=len(rem),exact95=interval(len(rem),n)if n else None)
 return z
def tables(rs,expected,stage):
 validate(rs,expected,stage);z=dict(stage=stage,input_counts=expected,groups={},comparisons={},common_block_band={})
 for a in sorted(expected):
  for lang in ['all','en','fi']:
   v=[r for r in rs if r['id']==a and(lang=='all'or r['language']==lang)]
   if v:z['groups'][a+'/'+lang]=summary(v)
 for a,b in PAIRS:
  if a not in expected or b not in expected:continue
  for lang in ['all','en','fi']:
   v=[r for r in rs if lang=='all'or r['language']==lang];av,bv=join(v,a,b,strict=a in MACHINES and b in REFS+['TW_SB3L'])
   if av:z['comparisons'][a+':'+b+'/'+lang]={f:ptest([r[f]for r in av],[r[f]for r in bv])for f in ENDPOINTS}
 for a in MACHINES:
  av,bv=join(rs,a,a+'_NULL');z['common_block_band'][a]={}
  for x,y in itertools.product([False,True],repeat=2):
   vv=[(r,s)for r,s in zip(av,bv)if r['gates']['S2_band']==x and s['gates']['S2_band']==y];z['common_block_band'][a][str(int(x))+str(int(y))]=dict(n=len(vv),CMm5=ptest([r['CMm5']for r,s in vv],[s['CMm5']for r,s in vv]))
 return z
def primitives(z,a):
 g=z['groups'][a+'/all'];p=z['comparisons'];refs=REFS+[a+'_NULL'];get=lambda ep:[p[a+':'+b+'/all'][ep]['p_R']for b in refs]
 return dict(CMm5_p=get('CMm5'),LATE5_p=get('LATE5'),null_corners=z['groups'][a+'_NULL/all']['events']['CMm5']['k'],above_null=get('CMm5')[-1],late_share=g['late_given_CMm5']['rate']or 0,T_inside=all(g['within_CMm5'][f]['inside']for f in ['R','J','M']),E8=g['scalar']['E8']['median'],Omega_place=g['Omega_two_sided_placement'],gaps_place=g['gap_total_two_sided_placement'],S2=g['scalar']['S2']['median'],bins=[x['median']for x in g['raw_bins']],J=g['scalar']['J']['median'],M=g['scalar']['M']['median'],late_p=p[a+':R63_SB3L/all']['LATE4']['p_R'])
def decide(s,d,a):
 if not s['controls_done']or s['failed_control']or s['logic_repairs']>2 or s['no_value_repairs']>4 or s['formatting_repairs']>3:return'FAILED_CONTROL'
 if not s['complete']or s['no_value_drop_fraction'].get(a,0)>.01:return'INCOMPLETE'
 if a.startswith('TWS')and not s['built'].get(a,False):return'NOT_BUILT'
 if s['source_failed'].get(a,False)or s['source_drop_fraction'].get(a,0)>.02:return'NO_TEXT'
 if not s['instrument']:return'INSTRUMENT_WEAK'
 if d['null_corners']>=1 and d['above_null']>=.01:return'NULL_REACHES'
 if not s['powered']:return'UNPOWERED'
 above=all(p<.01 for p in d['CMm5_p'])
 if above and d['late_share']>=.25 and d['T_inside']and abs(d['E8']-.227)<=.10 and d['Omega_place']>.02:return'CANDIDATE'
 if above:return'PARTIAL'
 b=d['bins']
 if 45<=d['S2']<=95 and b[0]<=6 and b[1]>=8 and b[2]<=24 and b[3]>=28 and all(p<.01 for p in d['LATE5_p'])and d['Omega_place']>.02 and d['gaps_place']>.02 and d['J']>=100 and d['M']>=12:return'LATE_FIT'
 if 45<=d['S2']<=95 and b[0]<=6 and d['late_p']<.01:return'LATE_ONLY'
 return'NONE'
def finalizer(z,a):return decide(state(),primitives(z,a),a)
def renderer(z,labels):
 lines=['Verdicts: '+canon(labels),'','|Cell|n|S2|raw bins|E8|Omega|gaps2-64|J|M|largest|LATE5|MF|CMm|CMm5|CM5F|LATE4|LCM|','|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---|---|---|---|---|---|---|']
 for a,g in z['groups'].items():
  if not a.endswith('/all'):continue
  sc=g['scalar'];lines.append('|'+a[:-4]+'|'+str(g['n'])+'|'+str(sc['S2']['median'])+'|'+str([x['median']for x in g['raw_bins']])+'|'+'|'.join(str(sc[f]['median'])for f in ['E8','Omega','gaps_total64','J','M','largest'])+'|'+'|'.join(str(g['events'][f]['k'])+' '+str(g['events'][f]['exact95'])for f in ['LATE5','MF','CMm','CMm5','CM5F','LATE4','LCM'])+'|')
 return'\n'.join(lines)+'\n'
