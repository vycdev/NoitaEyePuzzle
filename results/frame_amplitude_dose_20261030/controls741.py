"""Before-source full score, whole-validator and faulty-consumer controls."""
from analysis741 import *
from second741 import verify,independent_split
from slow739 import slow_detect,slow_floors,slow_lags
from reducers644 import primary,independent,compare
import copy

def run():
 clock('stage3_primitive_consumers_before')
 assert [x['MASS_GAP_KILL'] for x in load(D/'MASS_CONTROLS.json')]==[False,True]
 import controls739,preblock_extra739,kill_controls739,boundaries739,report739
 controls739.run();preblock_extra739.run();kill_controls739.run();boundaries739.run();report739.rehearse()
 node('native741.cjs',G/'NATIVE741.json',timeout=300);native=load(G/'NATIVE741.json');assert all(native['accepted'][a]==native['attempts'][a]==16 for a in ARMS);chars=sum(verify(p) for p in native['fixtures'])
 save('CONSTRUCTOR741.json',dict(status='PASS',accepted=native['accepted'],attempts=native['attempts'],full_size_physical_fixtures=len(native['fixtures']),independent_physical_characters=chars,covariance=native['covariance'],preclose_covariance_counterexamples=native['precloseConflicts']))
 clock('stage3_complete_score_before')
 g=G/'full_score_fixture';g.mkdir(exist_ok=False);ts=balanced(741050000,4);jobs=[dict(id=a,trial=t,stage='full_score_fixture',fixture_case=profile,identity=True,null=False) for t in ts[:2] for a in ARMS for profile in ('fullmask','shortmask','zero_returns')];save('jobs.json',jobs,g);node('worker741.cjs',g/'jobs.json',g/'packets.jsonl',START.timestamp()+CAP-RESERVE,timeout=300)
 checks=[];fields=set();mutants=set()
 for p in rows(g/'packets.jsonl'):
  r=score(p);verify(p);H=slow_detect(p['S']);assert H==p['H'];f=slow_floors(p['S'],H)
  for k,v in f.items():assert r[k]==v,(p['id'],k,r[k],v)
  a=primary(p['S'],H,C);b=independent(p['S'],H);compare(a,b)
  for k in ('R','J','M','lag_counts','opportunities','first_counts','risk_counts','Lmax','N4','N8','RF','E8'):assert r[k]==a[k],(p['id'],k)
  assert independent_split(p)==r['preclose_categories']
  hits,opp=slow_lags(p['pt']);assert [r['lag_counts'],r['opportunities']]==[hits,opp]
  assert r['E']==E_reduce(r) and r['group_corner']==corner_reduce(r) and r['joint']==joint_reduce(r)
  if p['fixture_case']=='fullmask':assert r['exact_mask'] and r['run13']
  if p['fixture_case']=='shortmask':assert not r['exact_mask'] and not r['run13']
  if p['fixture_case']=='zero_returns':assert r['S2']==0 and r['E8'] is None
  # Real faulty consumer ignores close history, unchanged inputs.
  if r['S2'] and r['precloseS2']!=r['S2']:mutants.add('preclose counts all returns without testing closes')
  if sum(r['component_histogram'].values())!=r['J']:mutants.add('J counts singleton components')
  fields.update(r);checks.append(dict(id=p['id'],trial=p['trial'],profile=p['fixture_case'],S2=r['S2'],precloseS2=r['precloseS2'],E8=r['E8'],J=r['J'],mask=r['exact_mask']))
 assert len(mutants)==2
 save('FULL_SCORE741.json',dict(status='PASS',serialized_nine_body_packets=len(checks),every_score_field=sorted(fields),actual_new_faulty_consumers=sorted(mutants),rows=checks,all_derived_from_raw_packets=True))
 # Full production validator on16 balanced distinct primitive blocks, every arm plus K0 and actual protected nulls.
 g=G/'adapter_fixture';g.mkdir(exist_ok=False);jobs=[dict(id=a,trial=t,stage='adapter_fixture',fixture_case=('fullmask','shortmask','zero_returns')[i%3],identity=True,null=True) for i,t in enumerate(balanced(741060000,16)) for a in ['K0',*ARMS]];save('jobs.json',jobs,g);node('worker741.cjs',g/'jobs.json',g/'packets.jsonl',START.timestamp()+CAP-RESERVE,timeout=600)
 last=None;parents={};physical=0;nulls=0
 with (g/'rows.jsonl').open('w') as f:
  for p in rows(g/'packets.jsonl'):
   if last!=p['trial']:parents={};last=p['trial']
   if p['control']:S.null_verify(p,parents[p['parent_id']]);nulls+=1
   else:parents[p['id']]=p;physical+=verify(p)
   f.write(json.dumps(score(p),sort_keys=True,allow_nan=False)+'\n')
 from validate741 import audit
 receipt=audit('adapter_fixture');assert receipt['slow_carriers']==352 and receipt['regenerated_packets']==176
 save('COMPLETE_ADAPTER741.json',dict(status='PASS',before_first_natural_block=True,whole_production_validator='validate741.audit',balanced_distinct_blocks=16,carriers=352,nulls=nulls,physical_characters=physical,eight_seed_blocks_regenerated=True))
 # All finalizer/report flags including new anatomy are derived from explicit primitives, then one generic coherence audit.
 from controls739 import primitive,coherent
 from preblock_extra739 import enrich
 fixtures=[];dest=G/'finalizer741_fixture';dest.mkdir(exist_ok=False)
 for case in ('FAILED_CONTROL','NO_ELIGIBLE_ARM','KILLED','NULL_REACHES','UNPOWERED_COHORT','CANDIDATE','PARTIAL','MAP_TRADEOFF','NONE'):
  rr=[enrich(r) for r in primitive(case,ARMS[0])]
  for r in rr:
   r['primitive_E1W1_mask']='1'*24+'0'*74;r['exact_mask']=r['primitive_E1W1_mask'][:49]=='1'*24+'0'*4+'1'*4+'0'*4+'1'*13;r['delimiter_share']=0.;r['preclose_categories']={'neither_closed':r['lag_counts'].copy(),**{c:[0]*64 for c in ('one_closed','both_closed_merged','both_closed_distinct')}};r['precloseS2']=r['S2'];r['postclose_mergedS2']=0;coherent(r);assert sum(sum(v[:32]) for v in r['preclose_categories'].values())==r['S2']
  rr=json.loads(json.dumps(rr,sort_keys=True));status=case if case in ('FAILED_CONTROL','NO_ELIGIBLE_ARM','KILLED','UNPOWERED_COHORT') else None;out=dest/case;out.mkdir();z,v=write_tables(rr,[ARMS[0]],out,status=status,instrument=True);assert v['all']['verdict']==case;d=details(rr);rendered=render_details(d);assert rendered==render_details(details(json.loads(json.dumps(rr))));(out/'DETAILS.md').write_text(rendered);save('DETAILS.json',d,out);fixtures.append(dict(branch=case,files=[pin(p) for p in sorted(out.iterdir())]))
 # Curve label consumers and rank/strict screen boundaries, all before source rows.
 q=dict(passer=True,medianS2=66,medianE8=.3,occupancy5_8=.08,occupancy1_4=.04);assert curve([q])=='SHAPE_HOLDS_AT_BAND';assert curve([{**q,'medianE8':.300001}])=='TRADE_HOLDS';assert curve([{**q,'passer':False,'medianS2':44}])=='NO_BAND_ARM'
 save('FINALIZER741.json',dict(status='PASS',real_finalizer_renderer=fixtures,all_curve_labels_reachable=True,frozen_row_order=ORDER,generic_coherence_audit='all serialized primitive fixtures and raw complete packets',scoreboard='advisory output only; lead applies after review'))
 base=load(D/'CONTROL_CHECKLIST.json');items=[]
 verdict={'doubles','S2','E8','J','R','M','Omega','joint','group_corner','E',*[f'occupancy_{b}' for b in T.BINS],*T.FLOORS,'triangle_failures','closure_status','hits','language','id','trial'}
 for f in sorted(fields):items.append(dict(name=f,role='VERDICT' if f in verdict else 'DESCRIPTIVE',status='DONE',receipt='FULL_SCORE741.json; COMPLETE_ADAPTER741.json'))
 for r in base['items']:items.append({**r,'role':'VERDICT'})
 for n,receipt in [('pre-close split','FULL_SCORE741.json'),('all curve labels','FINALIZER741.json'),('constructor every new arm','CONSTRUCTOR741.json'),('whole cohort validator','COMPLETE_ADAPTER741.json'),('all final renderers','FINALIZER741.json')]:items.append(dict(name=n,role='VERDICT' if n!='pre-close split' else 'DESCRIPTIVE',status='DONE',receipt=receipt))
 save('CONTROL_CHECKLIST.json',dict(status='DONE_BEFORE_FIRST_NATURAL_BLOCK',items=items,all_counters_reducers_kills_gates_verdicts_labels_report_consumers=True,frozen_row_order=ORDER,late_descriptive=[]))
 # Freeze both originals and new code. No natural source value has been generated yet.
 seal('PRE_BLOCK_SEAL.json');save('FIRST_BLOCK_AUTHORIZATION.json',dict(status='PASS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),checklist='CONTROL_CHECKLIST.json',complete_raw_score='FULL_SCORE741.json',whole_validator='COMPLETE_ADAPTER741.json',row_order=ORDER));clock('stage3_controls_checkpoint')
if __name__=='__main__':run()
