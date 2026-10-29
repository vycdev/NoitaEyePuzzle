import study_366 as s
import json,time,collections,hashlib,sys
from pathlib import Path
O=s.O;G=s.G
s.clock('preparation start')
a=s.fixtures('fixture_rebuild');
for p in (G/'fixture_empty').iterdir():assert p.read_bytes()==(G/'fixture_rebuild'/p.name).read_bytes(),p
s.write(O/'PREPARATION.json',dict(**a,historical_v2_records=16,historical_replay='PASS',empty_destination_rebuild='PASS'))
# Freeze observed factory closure, public source books and the complete scientific pipeline.
inputs=json.loads((G/'historical_replay/packets.jsonl.IO.json').read_text())['files'];inputs=[p for p in inputs if '/generated/historical_replay/jobs.json' not in p]
original=json.loads((s.ROOT/'results/tb3_fresh_onset_baseline_20261029/INPUT_CLOSURE.json').read_text())['files'];lookup={q['path']:q for q in original}
for p in inputs:
 assert p in lookup and s.pin(p)==lookup[p],p
pilot=s.jobs(366010000,8,0,'pilot');main=s.jobs(366100000,64,8,'main')
protocol={'pilot_jobs':pilot,'main_jobs':main,'edit_namespace':366000000,'bootstrap_namespace':366200000,'bootstrap_replicates':2000,'bootstrap':'sample 32 groups with replacement within each language, preserving arms and multiplicity','null':'305 pinned block-null; SHA256([305000000,block-null,trial,TB3]); no mixing or uniformity certificate','references':{'F_early':'4/66','F_late':'34/66','slope':.010473108393564188,'E8_primary':'227/1000','E8_historical':'15/66','ratio_legacy':.4958886780518659},'ranks':'ceil(n/40),ceil(39n/40); missing omitted; infinity included; inclusive ranks (1+count)/(n+1)','rejection':'234 tree only, cap 100000; no score rejection','pair_selection':'36 first-mismatch pairs with nonempty prefix, lags 1..64','scope':'synthetic only, no Eye input or family verdict'}
s.write(O/'PROTOCOL.json',protocol);s.write(O/'INPUT_CLOSURE.json',{'files':[s.pin(p) for p in inputs],'historical_closure':'results/tb3_fresh_onset_baseline_20261029/INPUT_CLOSURE.json'})
files=[O/x for x in ('study_366.py','run_366.py','worker_366.cjs','block_null_366.py','prefix_366.py','PROTOCOL.json','INPUT_CLOSURE.json','PREPARATION.json')];s.write(O/'PIPELINE_SEAL.json',{'files':s.seal(files)})
s.clock('freeze checkpoint');s.clock('pilot start');start=time.monotonic()
p,rows=s.generate(pilot,G/'pilot');s.check_independent(rows);neg=s.negative_checks(pilot,p,rows,G/'pilot');s.report_phase(G/'pilot',pilot,rows);elapsed=time.monotonic()-start
s.clock('pilot checkpoint');s.clock('pilot full regeneration start');start=time.monotonic()
p2,r2=s.generate(pilot,G/'pilot_regen');s.report_phase(G/'pilot_regen',pilot,r2);regen=time.monotonic()-start
for f in ('jobs.json','packets.jsonl','nulls.json','rows.json','draws.json','status.json','report.json'):assert (G/'pilot'/f).read_bytes()==(G/'pilot_regen'/f).read_bytes(),f
forecast=8*(elapsed+regen);remaining=10800-s.clock('pilot benchmark checkpoint');s.write(O/'PILOT.json',{'groups':8,'originals':8,'nulls':8,'languages':'4EN/4FI','full_lag_recounts':16,'physical_and_null_checks':'PASS','negative_checks':neg,'regeneration':'PASS','generation_and_report_seconds':elapsed,'regeneration_and_report_seconds':regen,'doubled_forecast_seconds':forecast,'remaining_seconds':remaining,'delivery_reserve_seconds':1200,'no_yield_or_containment_selection':True})
assert forecast+1200<remaining,(forecast,remaining)
for x in json.loads((O/'PIPELINE_SEAL.json').read_text())['files']:assert s.pin(x['path'])==x
s.clock('main start');p,rows=s.generate(main,G/'main');s.check_independent(rows[:32]);result=s.report_phase(G/'main',main,rows);s.clock('main sealed and report checkpoint')
s.clock('full regeneration start');p2,r2=s.generate(main,G/'main_regen');s.report_phase(G/'main_regen',main,r2)
for f in ('jobs.json','packets.jsonl','nulls.json','rows.json','draws.json','status.json','report.json'):assert (G/'main'/f).read_bytes()==(G/'main_regen'/f).read_bytes(),f
s.validate(rows,main,p,json.loads((G/'main/nulls.json').read_text()));s.check_independent(rows[:32]);
for x in json.loads((O/'PIPELINE_SEAL.json').read_text())['files']:assert s.pin(x['path'])==x
s.write(O/'VALIDATION.json',{'status':'PASS','full_main_regeneration':'byte-identical jobs, packets, nulls, rows, bootstrap draws, denominators and reports','physical_roundtrips':64,'null_invariants':64,'independent_all_lag_recounts':128,'independent_summary_recounts_preselected_groups':16,'bootstrap_draws':2000,'pipeline_and_source_pins':'PASS','pilot_negative_checks':neg})
s.write(O/'RESULT.json',result);s.write(O/'ALLOCATION.json',{'books':dict(collections.Counter(str(q['book']['id']) for q in p)),'groups':[{'trial':q['trial'],'source_trial':q['source_trial'],'key_trial':q['key_trial'],'book':q['book'],'language':q['language'],'source_hash':q['source_hash'],'key_hash':q['key_hash'],'structural_attempts':q['structural_attempts'],'rejections':q['rejections']} for q in p]})
s.clock('regeneration checkpoint')
