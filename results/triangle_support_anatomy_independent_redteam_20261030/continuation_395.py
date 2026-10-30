"""Same frozen inputs and scorer: bounded, non-blind procedural continuation."""
import datetime,hashlib,json,os,pathlib,subprocess,sys,time
import run_independent as r
P=r.P; G=r.G; base=G/'continuation_395';base.mkdir(exist_ok=False)
original=json.loads((P/'FREEZE.json').read_text());selected=json.loads((P/'INPUT_SELECTION.json').read_text())['selection'];assert original['selected']==selected
for n,pin in original['pins'].items():assert r.digest(P/n)==pin,n
# Recheck the originally missing combined veto before this repetition's pilot.
for script in ['controls.py','artificial.py','supplemental_control.py']:
 with (base/(script+'.log')).open('w') as out:subprocess.run([sys.executable,str(P/script)],stdout=out,check=True,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
receipt=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_continuation_pilot=True,previously_exposed=True,original_scoring_code_unchanged=True,source_freeze_sha256=r.digest(P/'FREEZE.json')['sha256'],selected=selected,control_logs={n:r.digest(base/(n+'.log')) for n in ['controls.py','artificial.py','supplemental_control.py']},runtime_rule='Original start 2026-10-30T00:43:18Z; 10800s cap; 1200s delivery reserve. Doubled 16-group regeneration forecast from two-group pilot.')
r.dump(P/'CONTINUATION_FREEZE.json',receipt)
start=r.clock('continuation before pilot');pilotq=r.generate(base/'pilot',r.TRIALS[:2]);pilots=r.score(pilotq,base/'pilot',True);duration=r.clock('continuation pilot checkpoint')-start
forecast=duration*16;remaining=r.CAP-(datetime.datetime.now(datetime.timezone.utc)-r.START).total_seconds()-r.RESERVE
r.dump(P/'CONTINUATION_PILOT.json',dict(packets=len(pilotq),groups=r.TRIALS[:2],seconds=duration,doubled_full_reconstruction_forecast_seconds=forecast,available_before_delivery_reserve=remaining,detector_and_counter_agreement=True))
assert forecast<remaining
r.clock('continuation before sixteen-group reconstruction');q=r.generate(base/'main',r.TRIALS);s=r.score(q,base/'main',True);assert len(q)==len(s)==64
ps={(x['trial'],x['id']):x for x in pilots};assert all(ps[x['trial'],x['id']]==x for x in s if x['trial'] in r.TRIALS[:2])
seal=json.loads((P/'OUTPUT_SEAL.json').read_text());assert r.digest(base/'main'/'packets.jsonl')==seal['packets'] and r.digest(base/'main'/'scores.json')==seal['scores']
r.dump(P/'CONTINUATION_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),packet_hash=r.digest(base/'main'/'packets.jsonl'),score_and_witness_hash=r.digest(base/'main'/'scores.json'),matches_original_seal=True,producer_records_not_reopened_in_continuation_before_this_seal=True,original_outcomes_previously_exposed=True))
r.clock('continuation full output seal checkpoint')
# These reads are after the continuation seal, but the task is no longer blind.
rows=r.compare(s,q);(base/'main'/'report.md').write_text(r.report(s,rows));assert (base/'main'/'report.md').read_text()==(P/'REPORT_DRAFT.md').read_text()
env=os.environ.copy();env.update(BATCH='continuation_395/main',COMPARISON_OUT=str(base/'main'),PYTHONDONTWRITEBYTECODE='1')
subprocess.run([sys.executable,str(P/'postseal_compare.py')],env=env,stdout=subprocess.DEVNULL,check=True)
for f in ['COMPARISON.json','IDENTITIES.csv']:assert (base/'main'/f).read_bytes()==(P/f).read_bytes()
r.clock('continuation producer comparison checkpoint')
r.clock('continuation before empty-storage rebuild');q2=r.generate(base/'rebuild',r.TRIALS);s2=r.score(q2,base/'rebuild',True);assert q==q2 and s==s2
rows2=r.compare(s2,q2);(base/'rebuild'/'report.md').write_text(r.report(s2,rows2));assert (base/'main'/'report.md').read_bytes()==(base/'rebuild'/'report.md').read_bytes()
env.update(BATCH='continuation_395/rebuild',COMPARISON_OUT=str(base/'rebuild'))
subprocess.run([sys.executable,str(P/'postseal_compare.py')],env=env,stdout=subprocess.DEVNULL,check=True)
for f in ['COMPARISON.json','IDENTITIES.csv']:assert (base/'main'/f).read_bytes()==(base/'rebuild'/f).read_bytes()
r.dump(P/'CONTINUATION_RESULT.json',dict(status='PASS for non-blind continuation',protocol_verdict='INCOMPLETE for original pre-pilot ordering and expanded comparator timing',pilot_packets=8,main_packets=64,rebuild_packets=64,slow_detector_matches=128,physical_original_characters_each_batch=32864,own_nulls_each_batch=32,original_seal_match=True,producer_fields_match=True,empty_storage_rebuild_match=True,all_tables_and_report_match=True,limitations='Producer outcomes and triangle witnesses were exposed before this repetition. The original run sealed its scores before exposure but the combined veto fixture and expanded comparator were late. This continuation cannot change those historical facts.'))
r.clock('continuation complete checkpoint')
