import datetime,json,time
from pathlib import Path
from instrument712 import fixture,score,dense
from target712 import consume
from report712 import make,render
D=Path(__file__).resolve().parent;P=Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main');t=time.monotonic();pilot=json.loads((D/'PILOT.json').read_text());vals=pilot['groups_values'];keys={(v['trial'],v['id']):v for v in vals};jobs=json.loads((P/'jobs.json').read_text());j={(q['trial'],q['id']):q for q in jobs};seen=set()
with (P/'rows.jsonl').open() as f:
 for line in f:
  r=json.loads(line);k=(r['trial'],r['id'])
  if k in keys:
   assert k not in seen and r['language']==keys[k]['language'] and r['book']['id']==keys[k]['book'];seen.add(k)
   assert (k[0], 'R_6_3' if k[1]=='R_6_3_NULL' else k[1]) in j
assert seen==set(keys)
ref=[{'id':v['id'],'language':v['language'],'T':v['T'],'Z':v['Z']} for v in vals];summary=make(ref);assert json.loads(json.dumps(summary))==summary and render(summary)==render(json.loads(json.dumps(summary)))
b,_,_=fixture(712321);actual=consume(b,ref);assert actual['T']==max(score(dense(b,p))[1] for p in range(2,13));assert len(actual['placements'])==9
elapsed=time.monotonic()-t;prior=pilot['seconds'];replay=json.loads((D/'REPLAY.json').read_text())['seconds'];used=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat('2026-10-30T12:54:54+00:00')).total_seconds();forecast=2*(prior*256+elapsed+replay+120);remaining=10800-used-1200
assert forecast<remaining,(forecast,remaining)
pilot.update({'status':'PASS','job_row_alignment':'PASS','actual_consumer_rehearsal':'PASS','reference_report_serialization':'PASS','seed_replay':'PASS','elapsed_additional_seconds':elapsed,'forecast_doubled_seconds':forecast,'research_seconds_available':remaining,'runtime_release':'PASS','remaining_pilot_requirements':[]})
(D/'PILOT.json').write_text(json.dumps(pilot,indent=2)+'\n');print('PASS pilot and runtime release',forecast,remaining)
