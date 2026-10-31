print('PREPARE_REDRAW761',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,shutil
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from tables761 import *
clock('repair2_pre_redraw_before')
assert load(P/'ALL_TABLES_REBUILD.json')['status']=='PASS';assert load(P/'FRESH_VALIDATION.json')['seed_replay_status']=='PASS'
# Actual report-only arithmetic consumer: a constant-transfer fixture has an exact answer.
fixture=dict(arm='FIXTURE',X=9,transfer_lag=[dict(ties=10,tie_hits=5,unequal=100,unequal_hits=1)for _ in range(64)])
z=transfer_arithmetic([fixture])['arms']['FIXTURE'];assert abs(z['net_gain_uniform_opportunity']-.49)<1e-12 and abs(z['extra_ties_to_lift_median_to18']-9/.49)<1e-10
# FRAME's real inline counter is independently checked by mapped action symbol0.
fr=list(stream(G/'frame_rows.jsonl'));by={r['trial']:r for r in fr};checks=[]
for p in stream(LANE/'results/return_tie_statistic_20261031/generated/fresh/packets.jsonl'):
 if p['w']!='R0'or p['machine']!='FRAME_PRODUCT_c32':continue
 counts=[0,0,0]
 for e in events(p['S']):
  if not e['cross']or e['lag']>32:continue
  a=p['pt'][e['i']][e['c']];b=p['pt'][e['j']][e['c']];u=p['key']['letter_map'][a];v=p['key']['letter_map'][b];counts[0 if u==v==0 else 1 if a==b else 2]+=1
 r=by[p['trial']];assert counts==[r['delimiter_X'],r['other_tie_X'],r['unequal_X']];checks.append(dict(trial=p['trial'],counts=counts))
assert len(checks)==256
bad=[2,0,1];pairs=[(1,1),(2,2),(0,1)];good=[sum(bad[a]==bad[b]==0 for a,b in pairs),sum(a==b and bad[a]!=0 for a,b in pairs),sum(a!=b for a,b in pairs)];wrong=sum(a==b==0 for a,b in pairs);assert good==[1,1,1]and wrong!=good[0]
# Archive the whole initial cohort and every scientific result without regrading.
d=G/'uncredited_initial';d.mkdir(exist_ok=False)
for name in('fresh','frame_rows.jsonl','empty_rebuild','VERDICT_stage3_before_production_validation.json'):
 q=G/name
 if q.exists():shutil.move(str(q),d/name)
receipts=['FRESH_VALIDATION.json','SEED_REPLAY.json','ALL_TABLES_REBUILD.json','ALLOCATION.json','LOW_KEY_ASSIGNMENTS.json','PRE_COHORT_SEAL.json','FRESH_TABLES.json','TRANSFER_ARITHMETIC.json','INSTRUMENT.json','MODELS.json','POWER.json','STAGE3_SCORE_SEAL.json','EYE_PLACEMENT.json','VERDICT.json','VERDICT.txt','STAGE2_CHECKPOINT.json','STAGE3_CHECKPOINT.json']
arch=[]
for name in receipts:
 q=P/name
 if q.exists():arch.append(dict(name=name,sha256=sha(q)));shutil.move(str(q),d/name)
old_ready=load(P/'CONTROL_READY_SEAL.json');save('CONTROL_READY_BEFORE_REPAIR.json',old_ready,d)
rep=load(P/'REPAIRS.json');rep['wrong_value_logic'].append(dict(stage='after_initial_cohort_before_fresh_redraw',reason='Pre-cohort checklist had credited the full seeded source/key replay validator against an event-replay receipt. First cohort and its fitted results are preserved as uncredited controls. Actual8-source/40-packet seed replay, full table rebuild, mapped-symbol FRAME split and exact tie-transfer arithmetic now pass. All sources/keys redrawn with761200000+; laws,features,thresholds,fit and original45-minute Stage2 cap unchanged. Decision recorded before viewing first fitted results.'));save('REPAIRS.json',rep)
save('PRE_REDRAW_VALIDATION_CONTROLS.json',dict(status='PASS',seed_replay_receipt_sha256=sha(d/'SEED_REPLAY.json'),seed_sources=8,seed_packets=40,all_tables_rebuild_sha256=sha(d/'ALL_TABLES_REBUILD.json'),transfer_exact_net=.49,transfer_exact_extra_ties=9/.49,FRAME_counter_rows=len(checks),FRAME_splits_hash=objsha(checks),wrong_delimiter_consumer_caught=True,archived_initial_receipts=arch,initial_cohort_credit=False,all_corrected_before_redraw=True))
x=load(P/'CONTROL_CHECKLIST.json')
for n in('source/key_seed_replay','FRAME_delimiter_split','per_lag_transfer_arithmetic'):x['items'][n]['receipt']='PRE_REDRAW_VALIDATION_CONTROLS.json'
save('CONTROL_CHECKLIST.json',x);s=load(P/'CONTROL_LEDGER.json');s.update(items=x['items'],controls_pass=True,complete=False,instrument_pass=False,power_pass=False,production_validation=dict(status='PENDING_FRESH_REDRAW'));save('CONTROL_LEDGER.json',s);seal_ledger()
save('REDRAW_FREEZE.json',dict(status='FROZEN',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),seed_base=761200000,initial_cohort_credit=False,original_stage2_deadline='2026-10-31T06:04:33.059043+00:00',time_shrink=[1024,768,512],scientific_settings_unchanged=True,scientific_code_sha256={n:sha(P/n)for n in('common761.py','machine761.cjs','tables761.py','stage3_761.py')},corrected_control_receipt_sha256=sha(P/'PRE_REDRAW_VALIDATION_CONTROLS.json'),repairs_sha256=sha(P/'REPAIRS.json')))
ready=load(P/'CONTROL_READY_SEAL.json');ready.update(checklist_sha256=sha(P/'CONTROL_CHECKLIST.json'),repair2_pre_redraw_receipt_sha256=sha(P/'PRE_REDRAW_VALIDATION_CONTROLS.json'),repair_sha256=sha(P/'REPAIRS.json'),redraw_freeze_sha256=sha(P/'REDRAW_FREEZE.json'),ready_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());save('CONTROL_READY_SEAL.json',ready)
clock('repair2_pre_redraw_checkpoint')
