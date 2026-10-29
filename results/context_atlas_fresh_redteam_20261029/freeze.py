import datetime,hashlib,json
from pathlib import Path
p=Path(__file__).parent
for n in ('PILOT_STRUCTURE.json','PILOT_DETECTOR.json','PILOT_COUNTERS.json','STRUCTURE_PRECHECK.json'):
 assert json.loads((p/n).read_text())['status']=='PASS',n
assert json.loads((p/'PILOT_CODEC_SCALARS.json').read_text())['measurement_fixtures']==32
pilot=json.loads((p/'PILOT_STRUCTURE.json').read_text());forecast=pilot['seconds']*4+180
files=['SPEC.md','atlas.py','measure.py','structure.py','pipeline.py','source.cjs','selector.py','SELECTOR.json','census.py','verify.py','counter_check.py','detector_check.cjs','precheck.py','pilot.py','pilot_structure.py','structure_precheck.py','saved.py','PILOT_STRUCTURE.json','PILOT_DETECTOR.json','PILOT_COUNTERS.json','PILOT_CODEC_SCALARS.json','STRUCTURE_PRECHECK.json','PRECHECK_CODEC.json']
pins=[]
for f in files:
 b=(p/f).read_bytes();pins.append({'path':f,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
closure=json.loads((p/'generated/replay_packets.jsonl.closure.json').read_text())
for q in closure['reads']:
 b=Path(q['path']).read_bytes();assert len(b)==q['bytes'] and hashlib.sha256(b).hexdigest()==q['sha256']
now=datetime.datetime.now(datetime.timezone.utc);start=datetime.datetime.fromisoformat('2026-10-29T17:46:51+00:00');remaining=10800-(now-start).total_seconds()
assert forecast<remaining-1200
out={'utc':now.isoformat(),'gate':'PASS','pilot_seconds':pilot['seconds'],'fresh_and_verification_forecast_seconds':forecast,'remaining_seconds':remaining,'files':pins,'source_closure':closure,'selection':'SELECTOR.json','sealed_before_fresh':True}
(p/'SEAL.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:out[k] for k in ('utc','gate','pilot_seconds','fresh_and_verification_forecast_seconds','remaining_seconds')}))
