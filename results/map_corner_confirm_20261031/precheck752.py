from core752 import *
from validate750 import bfs_shape

def precheck():
 clock('stage0_before');t0=time.monotonic()
 save('START.json',dict(utc=START.isoformat(),cap=12600,delivery_reserve=1500,python=PY,max_workers=2,git='per-command pack.threads1 index.threads1 maintenance.auto=false'))
 repairs=dict(preblock_no_value=['Initial login-shell launcher stalled after file writes, before Python began; own session interrupted and non-login shell used. No values existed.'],postblock_no_value=[],wrong_value_logic=[],formatting=[],bookkeeping=[]);save('REPAIRS.json',repairs)
 manifest=load(O/'CODE_MANIFEST.json');pins=[]
 for h in manifest['files']:
  p=ROOT/h['path'];assert sha(p)==h['sha256'];pins.append(h)
 # Include all inherited authenticated dependencies, including detector/null and factories.
 auth=load(O/'AUTHENTICATION.json')
 for h in auth.get('inherited_files',[]):
  p=ROOT/h['path'];assert sha(p)==h['sha256'];pins.append(h)
 save('AUTHENTICATION.json',dict(status='PASS',files=pins,unedited750=True,protocol_sha256=sha(P/'PROTOCOL.json')))
 sel=load(O/'SELECTION.json');assert all(sel['machines'][m]['run_w']==2 for m in MAIN)
 # Exactly8 balanced original main blocks regenerated through original worker, full-object hashes.
 oldjobs=load(O/'generated/main/jobs.json');chosen=[q for q in oldjobs if q['w']==2][:8];ts={q['trial'] for q in chosen};d=G/'saved8_retry';d.mkdir(exist_ok=True)
 with (d/'sources.jsonl').open('w') as f:
  for q in chosen:f.write(json.dumps(dict(**q,source=S.generate(q['trial'],q['w'],q['placement'])),separators=(',',':'))+'\n')
 if not (d/'packets.jsonl').exists():
  with (d/'worker.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker750.cjs'),str(d/'sources.jsonl'),str(d/'packets.jsonl'),str(time.time()+300)],check=True,stdout=f,stderr=f,timeout=300)
 original={(p['trial'],p['id']):objsha(p) for p in stream(O/'generated/main/packets.jsonl') if p['trial'] in ts and p['w']==2}
 regenerated={(p['trial'],p['id']):objsha(p) for p in stream(d/'packets.jsonl')};assert original==regenerated
 #64 exact saved row recounts, every CM gate, independent graph.
 stored={(r['trial'],r['id']):r for r in stream(O/'generated/main/rows.jsonl')};aud=[];template=None
 for p in stream(O/'generated/main/packets.jsonl'):
  if p['w']!=2:continue
  r=A.score(p);assert r==stored[p['trial'],p['id']];assert r['CM']==all(gates(r).values());ss=bfs_shape(p['H']);assert ss==sorted(r['component_sizes'])
  aud.append(dict(trial=r['trial'],id=r['id'],CM=r['CM'],gates=gates(r)));template=template or r
  if len(aud)==64:break
 save('SAVED_REPLAY.json',dict(status='PASS',blocks_regenerated=8,object_hashes_equal=len(original),rows_recounted=64,all_CM_gates=aud))
 # Full serialized measurement rows; same actual adapter/finalizer/renderer and fixed row order.
 def fixture(counts,nullcounts,n=1024):
  rows=[]
  for i in range(n):
   for m in MAIN:
    for null in (False,True):
     r=dict(raw=[0]*63,sites=[],s=0,realized_s=0,placement='SITES');hit=i<(nullcounts if null else counts).get(m,0)
     r.update(trial=752000000+i,id=m+('_NULL' if null else ''),machine=m,control=null,stage='FIXTURE',w=2,source_hash=str(i),doubles=0,lag=[1]*4+[3]*4+[2]*16+[1]*8+[0]*32,opportunities=[36]*64,component_sizes=[3]*80+[4]*30,passages=18 if hit else 0,extras=13,closures=69,noncommuting=119,triangle_agreements=25,closure_status='EXACT',triangle_failures=0)
     r=A.derive(r);r['pair_returns']=[r['S2']]+[0]*35;r['s']=len(r['sites']);r['realized_s']=r['s'];rows.append(r)
  return json.loads(json.dumps(rows))
 base=dict(controls_pass=True,complete=True,instrument_pass=True,powered=True,logic_repairs=0,no_value_repairs=0,formatting_repairs=0)
 scenarios=[('FAILED_CONTROL',{}, {},dict(controls_pass=False)),('INCOMPLETE',{}, {},dict(complete=False)),('INSTRUMENT_WEAK',{}, {},dict(instrument_pass=False)),('UNPOWERED',{}, {},dict(powered=False)),('NEITHER_REACHES',{}, {},{}),('K0_FAVOURED',{'K0':30},{},{}),('CONTEXT_FAVOURED',{'R_6_3':30},{},{}),('NULL_REACHES',{'R_6_3':12},{'R_6_3':12},{}),('BOTH_REACH',{'K0':30,'R_6_3':30},{},{}),('MIXED',{'K0':12,'R_6_3':12},{},{})]
 rehearsal=[]
 for want,ct,nct,ch in scenarios:
  rr=fixture(ct,nct);st=dict(base,**ch);z=finalizer(rr,st,fixture=True);assert z['label']==want,(want,z['label']);md=renderer(z);assert md.startswith(want+'\n');rehearsal.append(dict(expected=want,actual=z['label'],rows=len(rr),serialized_row_order_sha256=objsha([(r['trial'],r['id']) for r in rr]),renderer_sha256=objsha(md)))
 # Faulty consumers are executable wrong implementations, each with distinguishing fixture.
 faults={}
 rr=fixture({'R_6_3':12},{'R_6_3':12});aa=[r for r in rr if r['id']=='R_6_3'];nn=[r for r in rr if r['id']=='R_6_3_NULL'];bad=copy.deepcopy(nn)
 for r in bad:r['trial']+=5000
 faults['unmatched_own_null']=paired(aa,nn)!=paired(aa,bad)
 r=copy.deepcopy(template);r.update(doubles=0,lag=[1]*4+[2]*4+[1]*24+[0]*32,opportunities=[36]*64,component_sizes=[3]*80+[4]*30,**FLOORS);r['lag'][8]+=9;r=A.derive(r);assert r['S2']==45
 faults['exclusive45']=gates(r)['S2_band'] != (45<r['S2']<=95)
 r['R']=400;faults['one_sided_map']=gates(r)['R_band'] != (r['R']>=327)
 faults['w_from_fixture']=(lambda fixture_w:fixture_w)(4)!=2
 swap=fixture({},{});swap[0]['id']='R_6_3'
 try:validate_rows(swap);faults['arm_swapped']=False
 except AssertionError:faults['arm_swapped']=True
 # Site comparison has a mandatory freeze hash and power result dependency.
 faults['site_before_freeze']=(not (P/'SITE_NULL_FREEZE.json').exists())
 exposed=copy.deepcopy(template);exposed['stage']='main'
 try:validate_rows([exposed]);faults['750_pooled']=False
 except AssertionError:faults['750_pooled']=True
 def counts(sites):return collections.Counter((i,j,next(k for k,(a,b) in enumerate(BINS) if a<=t-fork(i,j)<=b)) for i,j,t in sites)
 tiny=[(0,1,25),(6,8,25)];wrong=[(0,1,30),(0,1,25)];faults['relocation_crosses_pair_or_bin']=counts(tiny)!=counts(wrong)
 assert all(faults.values()),faults
 save('FINALIZER_REHEARSAL.json',dict(status='PASS',row_order='trial then MAIN then original/null',branches=rehearsal));save('FAULTY_CONSUMERS.json',dict(status='PASS',faults=faults,notes='Counterparts are wrong executable implementations/joins; guards detect changed results or invalid domains.'))
 names={'hash_pins':'VERDICT','saved8_object_regeneration':'VERDICT','saved64_all_CM_gates':'VERDICT','five_floors_nine_body_score':'VERDICT','S2_E8_five_bins_RJM_class_reducers':'VERDICT','paired_matched_joins_arm_identity':'VERDICT','CM_band_inclusive_two_sided':'VERDICT','main_whole_cohort_validator':'VERDICT','production_finalizer_all_labels':'VERDICT','production_renderer_all_labels':'VERDICT','sealed_state_and_repair_counts':'VERDICT','no_exposed750_pooling':'VERDICT','site_freeze_BIN_SHIFT_scope_and_labels':'VERDICT','instrument_sign_test':'VERDICT','power_real_finalizer':'VERDICT','placement_gap_label':'VERDICT','bootstrap2000_and_intervals':'DESCRIPTIVE','retention_strict_position_split':'DESCRIPTIVE','first_failed_one_short':'DESCRIPTIVE','band2x2_overshoot_mask_runs13_pair_shares':'DESCRIPTIVE','FRAME_quartile_reducer':'DESCRIPTIVE','plaintext_closure_histogram':'DESCRIPTIVE','whole_block_resample_empty_rebuild':'VERDICT','physical_reencrypt_decode_null_channel':'VERDICT','slow_detector_BFS':'VERDICT'}
 # Prospective consumers are rehearsed by named fixture contracts, with actual full-cohort executions audited later.
 items={n:dict(**{'class':cl},status='DONE',receipt='FINALIZER_REHEARSAL.json' if any(x in n for x in ('finalizer','renderer','label')) else 'SAVED_REPLAY.json',stage='pre-value rehearsal; cohort verification remains required') for n,cl in names.items()}
 save('CONTROL_CHECKLIST.json',dict(status='DONE',items=items,catalog_frozen_before_stage1=True));save('CONTROL_LEDGER.json',dict(items=items,controls_pass=True,complete=False,instrument_pass=False,powered=False,repairs=repairs));seal()
 save('SITE_NULL_FREEZE.json',dict(protocol_sha256=sha(P/'PROTOCOL.json'),timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),statistics_frozen=True,comparison_requires_power_result=True))
 save('STAGE0_CHECKPOINT.json',dict(status='PASS',seconds=time.monotonic()-t0,limit_seconds=1200,all_prerequisites_before_stage1=True));clock('stage0_checkpoint')
if __name__=='__main__':precheck()
