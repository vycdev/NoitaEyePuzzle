from common781 import *
from menu781 import ev
from saved781 import desc
from scipy.stats import binom
EVENTS=['CM','MF','CMm','CM5','CM5F','CMm5','CMm5F','RUN5','FS5','NOBIN5F','NOBINm','joint','LATE4','LATE5','B15']
def paired(a,b,field):
 aa={r['trial']:r for r in a};bb={r['trial']:r for r in b};ts=sorted(aa.keys()&bb.keys());cs=[0]*4
 for t in ts:
  x,y=aa[t],bb[t];assert x['index']==y['index'] and x['language']==y['language'] and x['book']==y['book'] and x['stage']==y['stage'];assert not y['control'] or y['parent_hash']==x['packet_hash'];cs[2*bool(x[field])+bool(y[field])]+=1
 w,l=cs[2],cs[1];return dict(n=len(ts),cells_00_01_10_11=cs,wins=w,losses=l,p=float(binom.sf(w-1,w+l,.5)) if w+l else 1.,reverse_p=float(binom.sf(l-1,w+l,.5)) if w+l else 1.)
def omega(v):
 ss=[r for r in v if r['O']+r['V']];n=len(ss);lo=sum(11*r['O']<=5*(r['O']+r['V']) for r in ss);hi=sum(11*r['O']>=5*(r['O']+r['V']) for r in ss);p=min(1,2*(1+min(lo,hi))/(n+1)) if n else None
 return dict(n=n,undefined=len(v)-n,lower_inclusive=lo,upper_inclusive=hi,two_sided=p,OUT=p is not None and p<=.02)
def validate(rs,stage):
 assert len({(r['trial'],r['id']) for r in rs})==len(rs)
 for r in rs:
  assert r['stage']==stage and r['trial']>=781000000;assert r['role_seal']==digest([r['trial'],r['id'],stage,r['packet_hash']]);ss=r['component_sizes'];assert (r['R'],r['J'],r['graph_M'])==(sum(ss),len(ss),sum(ss)-len(ss));assert r['M']==r['merged_windows'];assert r['n5']==ss.count(5);assert r['CMm5']==(r['CMm'] and r['largest']<=5);assert r['CM5F']==(r['CM5'] and r['n5']>=12);assert r['MF']==all(r['merged_gates'].values());assert r['bins']==[sum(r['lag'][a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
  assert r['S2']==sum(r['lag'][:32]) and r['E8']==(sum(r['lag'][:8])/r['S2'] if r['S2'] else None)
 by={(r['trial'],r['id']):r for r in rs}
 for r in rs:
  if r['control']:assert (r['trial'],r['parent_id'] if 'parent_id' in r else r['id'][:-5]) in by and by[r['trial'],r['id'][:-5]]['packet_hash']==r['parent_hash']
 return True
def defined_midrank(v,k,t):
 a=[r[k] for r in v if r.get(k) is not None]
 return dict(value=t,midrank=(sum(x<t for x in a)+.5*sum(x==t for x in a))/len(a) if a else None)
def summary(v):
 corners=[r for r in v if r['CMm5']];targets=dict(S2=66,E8=15/66,R=363,J=111,M=12,largest=5,n5=18,histogram_distance=0,passages=18,closures_m=7)
 scalar={k:desc([r[k] for r in v if r.get(k) is not None]) for k in ['S2','E8','R','J','M','X','largest','n5','histogram_distance','passages','extras','closures','closures_m','noncommuting','triangle_agreements','Omega','b','total','total64']}
 return dict(n=len(v),scalar=scalar,raw_bins=[desc([r['bins'][i] for r in v]) for i in range(5)],event_bins=[desc([r['event_bins'][i] for r in v]) for i in range(5)],rank_bins=[desc([r['rank_bins'][i] for r in v]) for i in range(5)],raw_gaps2_64=[desc([r['raw'][i] for r in v]) for i in range(63)],events={e:ev(sum(bool(r[e]) for r in v),len(v)) for e in EVENTS},S2_band=ev(sum(45<=r['S2']<=95 for r in v),len(v)),Omega=omega(v),largest_quantiles={str(p):sorted(r['largest'] for r in v)[min(len(v)-1,int(p*len(v)))] for p in [.01,.05,.25,.5,.75,.95,.99]},histogram_by_size={str(k):desc([r['component_sizes'].count(k) for r in v]) for k in sorted({x for r in v for x in r['component_sizes']})},n5_at={str(k):ev(sum(r['n5']>=k for r in v),len(v)) for k in [8,12,16]},old_floors={k:ev(sum(r['hits'][k] for r in v),len(v)) for k in v[0]['hits']},merged_floors={k:ev(sum(r['merged_gates'][k] for r in v),len(v)) for k in v[0]['merged_gates']},gates={k:ev(sum(r['gates'][k] for r in v),len(v)) for k in v[0]['gates']},first_failure_old=dict(collections.Counter(r['first_failed'] for r in v)),first_failure_merged=dict(collections.Counter(r['first_failed_merged'] for r in v)),class_confinement=desc([r['class_confinement'] for r in v if r['class_confinement'] is not None]),bodies_in_no_class=dict(collections.Counter(canon(r['bodies_in_no_class']) for r in v)),eye_midrank={k:defined_midrank(v,k,t) for k,t in targets.items()},within_CMm5=dict(n=len(corners),scalar={k:desc([r[k] for r in corners]) for k in targets},eye_midrank={k:dict(value=t,midrank=(sum(r[k]<t for r in corners)+.5*sum(r[k]==t for r in corners))/len(corners) if corners else None) for k,t in targets.items()}),corners=[{k:r[k] for k in ['trial','index','language','book','S2','E8','bins','event_bins','rank_bins','class_histogram','R','J','M','largest','n5','class_confinement']} for r in corners])
def tables(rs,stage):
 validate(rs,stage);groups={};comparisons={};selected=[a['law'] for a in read(D/'MENU.json')['selected']]
 for id in sorted({r['id'] for r in rs}):
  for lang in ['all','en','fi']:
   x=[r for r in rs if r['id']==id and(lang=='all' or r['language']==lang)]
   if x:groups[id+'/'+lang]=summary(x)
 for law in selected:
  for machine in ['K0','R_6_3']:
   id=law+'__'+machine;a=[r for r in rs if r['id']==id]
   for other in ['BASELINE__'+machine,id+'_NULL']:
    b=[r for r in rs if r['id']==other]
    if a and b:comparisons[id+':'+other]={e:paired(a,b,e) for e in ['CMm5','CMm','CM5F','RUN5','LATE5']}
  a=[r for r in rs if r['id']==law+'__K0'];b=[r for r in rs if r['id']==law+'__R_6_3']
  if a and b:comparisons[law+'/K0:R_6_3']={e:paired(a,b,e) for e in ['CMm5','CMm','CM5F','RUN5','LATE5']}
 common={}
 for law in selected:
  for machine in ['K0','R_6_3']:
   id=law+'__'+machine;a={r['trial']:r for r in rs if r['id']==id};b={r['trial']:r for r in rs if r['id']==id+'_NULL'};cells={}
   for x,y in itertools.product([False,True],repeat=2):
    ts=[t for t in a.keys()&b.keys() if (45<=a[t]['S2']<=95)==x and(45<=b[t]['S2']<=95)==y];cells[str(int(x))+str(int(y))]=dict(n=len(ts),CMm5=paired([a[t] for t in ts],[b[t] for t in ts],'CMm5'))
   common[id]=cells
 return dict(stage=stage,row_counts=dict(collections.Counter(r['id'] for r in rs)),groups=groups,comparisons=comparisons,original_null_common_S2_band=common)
def finish_controls():
 clock('stage4_reduce_before');rs=[r for slot in range(2) for r in rows(G/'pilot_refs'/f'part{slot}'/'rows.jsonl')];kill=[r for slot in range(2) for r in rows(G/'pilot_refs'/f'part{slot}'/'kill_rows.jsonl')];assert len(rs)==1024 and len(kill)==256
 import cipher781
 null_checks=[]
 with (G/'prearm_null_controls.jsonl').open('w') as nf:
  for slot in range(2):
   for i,q in enumerate(rows(G/'pilot_refs'/f'part{slot}'/'packets.jsonl')):
    if i>=16:break
    n,err=cipher781.null_packet(q);assert err is None,err;n2,err=cipher781.null_packet(q);assert err is None and n2==n
    nf.write(canon(dict(parent=q,null=n))+'\n');null_checks.append(dict(trial=q['trial'],id=q['id'],parent_hash=q['packet_hash'],null_hash=n['packet_hash'],seed=n['null_receipt']['seed']))
 save('OWN_NULL_CONTROLS.json',dict(status='DONE',n=len(null_checks),checks=null_checks,channel='759 unchanged null759; same seed independently replayed, histograms/prefixes/no-doubles/protected isomorph mask checked. These controls are never pooled into pilot or main.'))
 a=[dict(r,bin1pass=r['bins'][0]<=6) for r in rs if r['id']=='K0_W1'];b=[dict(r,bin1pass=r['bins'][0]<=6) for r in rs if r['id']=='R63_W2'];run=paired(a,b,'RUN5');bin1=paired(b,a,'bin1pass');passed=run['p']<.01 and bin1['p']<.01
 checks={};control_ok=True
 for machine in ['K0','R_6_3']:
  base=[r for r in rs if r['id']=='BASELINE__'+machine];uniform=[r for r in kill if r['id']=='UNIFORM__'+machine];indep=[r for r in kill if r['id']=='INDEP__'+machine];band=lambda v:sum(45<=r['S2']<=95 for r in v)/len(v);repeat=lambda v:statistics.median(r['M'] for r in v)
  bb=band(base);ub=band(uniform);im=repeat(indep);bm=repeat(base);demote_band=bb<.1;demote_repeat=bm<8
  checks[machine]=dict(baseline_band=ev(int(bb*len(base)),len(base)),uniform_band=ev(int(ub*len(uniform)),len(uniform)),BAND_KILL_fires_uniform=ub<.1,BAND_KILL_spares_baseline=not demote_band,BAND_KILL_margin_uniform=.1-ub,BAND_KILL_margin_baseline=bb-.1,baseline_M=desc([r['M'] for r in base]),INDEP_M=desc([r['M'] for r in indep]),REPEAT_KILL_fires_INDEP=im<8,REPEAT_KILL_spares_baseline=not demote_repeat,REPEAT_KILL_margin_INDEP=8-im,REPEAT_KILL_margin_baseline=bm-8,demoted_report_only=[name for name,flag in [('BAND_KILL',demote_band),('REPEAT_KILL',demote_repeat)] if flag])
  control_ok&=ub<.1 and im<8
 save('INSTRUMENT.json',dict(n=256,RUN5_K0_W1_above_R63_W2=run,bin1_R63_W2_above_K0_W1=bin1,pass_=passed,label='PASS' if passed else 'INSTRUMENT_WEAK'))
 save('KILL_CONTROLS.json',dict(status='PASS' if control_ok else 'FAILED_CONTROL',cells=checks,source='fresh frozen synthetic controls; every baseline/reference/kill packet physically round-trips',demotion_rule='A kill firing on baseline is report-only for that machine, with margins shown. Failure to fire on its declared negative control fails control.'))
 save('REFERENCE_TABLES.json',tables(rs,'pilot'));stats=[read(D/f'STAGE4_REFERENCES_PART{k}.json') for k in range(2)];attempts=sum(s['source_attempts'] for s in stats);bad=collections.Counter()
 for s in stats:bad.update(s['source_failures_by_cell'])
 st=state();st.update(controls_done=bool(control_ok),failed_control=not control_ok,instrument_required=True,instrument=passed,source_failure_rates={a['law']:bad[a['law']]/attempts for a in read(D/'MENU.json')['selected']},source_attempts=attempts,source_drops=sum(s['whole_trial_source_drops'] for s in stats),source_failures_by_cell=dict(bad),no_value_rates={});seal(st)
 checklist=read(D/'CONTROL_CHECKLIST.json')
 for k,v in checklist['entries'].items():
  if v['status']=='CONDITIONAL_STAGE4':v.update(status='DONE',receipt='INSTRUMENT.json' if k=='instrument_two_parts' else 'KILL_CONTROLS.json' if k in ['BAND_KILL','REPEAT_KILL'] else 'STAGE4_REFERENCES_PART0.json' if k in ['detector_independent','own_null_channel'] else 'PRE_STUDY_ARM_SEAL.json',scope='Pipeline counters/validation adapter checked; prospective main power and all-main replay remain required after pilot, without fixture defaults.')
 save('CONTROL_CHECKLIST.json',checklist);save('PRE_STUDY_ARM_SEAL.json',dict(clock=clock('before_first_study_arm'),files={n:sha(D/n) for n in ['cipher781.py','cohort781.py','reduce781.py','decision781.py','source781.cjs','channel781.cjs','reference781.py','CATALOG.json','PROTOCOL.json','MENU.json','CONTROL_CHECKLIST.json']},controls=control_ok,instrument=passed,first_study_arm_cipher=False,qualification='Control/reference ciphertexts precede study-arm ciphertexts as required to measure the instrument. Checklists were instantiated before them; the two prospective cipher-dependent gate receipts are now complete.'))
 save('STAGE4_CHECKPOINT.json',dict(clock=clock('stage4_after'),controls=control_ok,instrument=passed,rows=len(rs),kill_rows=len(kill),source_attempts=attempts));print(canon(dict(controls=control_ok,instrument=passed,run=run,bin1=bin1,kills=checks)),flush=True);return control_ok and passed
def finish_pilot():
 clock('stage5_reduce_before');rs=[r for slot in range(2) for folder in ['pilot_refs','pilot'] for r in rows(G/folder/f'part{slot}'/'rows.jsonl')];z=tables(rs,'pilot');save('PILOT_TABLES.json',z);selected=[a['law'] for a in read(D/'MENU.json')['selected']];kills={};ctl=read(D/'KILL_CONTROLS.json')['cells']
 for law in selected:
  for machine in ['K0','R_6_3']:
   id=law+'__'+machine;a=[r for r in rs if r['id']==id];b=[r for r in rs if r['id']=='BASELINE__'+machine];p=paired(b,a,'MF');count=sum(r['MF'] for r in a);bc=sum(r['MF'] for r in b);band=sum(45<=r['S2']<=95 for r in a)/len(a);med=statistics.median(r['M'] for r in a);flags=dict(NO_DOUBLE_KILL=any(r['doubles'] for r in a),BAND_KILL=band<.1,REPEAT_KILL=med<8,FLOOR_KILL=2*count<bc and p['p']<.01,GAP_KILL=omega(a)['OUT']);demoted=ctl[machine]['demoted_report_only'];fires=[k for k,v in flags.items() if v and k not in demoted];kills[id]=dict(fires=fires,flags=flags,band_share=ev(sum(45<=r['S2']<=95 for r in a),len(a)),median_M=med,MF=count,baseline_MF=bc,paired_baseline_above_MF=p,Omega=omega(a),demoted_report_only=demoted)
 fully=all(v['fires'] for v in kills.values());save('PILOT_KILLS.json',dict(fully_killed=fully,cells=kills));st=state();st.update(killed=fully,complete=fully);losses=[r for slot in range(2) for r in read(D/f'PILOT_COUNTS_PART{slot}.json')['no_value']];st['no_value_rates']={id:sum(r['id']==id+'_NULL' for r in losses)/64 for id in kills};seal(st)
 save('STAGE5_CHECKPOINT.json',dict(clock=clock('stage5_after'),fully_killed=fully,rows=len(rs),no_value=losses));print(canon(dict(fully_killed=fully,kills=kills,row_counts=z['row_counts'])),flush=True);return fully
if __name__=='__main__':
 if sys.argv[1]=='controls':finish_controls()
 elif sys.argv[1]=='pilot':finish_pilot()
