import json,time,datetime
from pathlib import Path
from instrument700 import lag,decide
from physical700 import verify_original,verify_null
P=Path('results/dp24_prototype_leverage_20261030');B=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/dice_parity_lock_20261030/generated');p=[json.loads(x) for x in (B/'main.jsonl').open()];idx={(q['trial'],q['id']):q for q in p};pilot=json.loads((P/'PILOT.json').read_text());sample=[q for q in p if q['trial'] in pilot['trials']];r={(x['trial'],x['id']):x for x in json.loads((B/'main_rows.json').read_text())};t=time.monotonic()
for q in sample:
 if q['id']=='DP24_NULL':verify_null(idx[q['trial'],'DP24'],q)
 else:verify_original(q)
physical=time.monotonic()-t;t=time.monotonic()
for q in sample:
 l=lag(q['S']);d=decide(r[q['trial'],q['id']],l);assert d['C5']==r[q['trial'],q['id']]['C5']
lagtime=time.monotonic()-t
synth=json.loads((P/'TIMING_SYNTHETIC.json').read_text());elapsed=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime(2026,10,30,12,17,41,tzinfo=datetime.timezone.utc)).total_seconds();remaining=10800-elapsed
# Independent replay and reconstruction receive conservative explicit allowances. Pilot discovery is already complete.
forecast=physical*64+lagtime*64+synth['full_consumer_seconds']+synth['uncertainty_seconds']+pilot['seconds']+900
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'physical64_s':physical,'lag64_s':lagtime,'consumer_s':synth['full_consumer_seconds'],'bootstrap_s':synth['uncertainty_seconds'],'regeneration_and_independent_consumer_allowance_s':900,'one_extra_audit_pilot_s':pilot['seconds'],'remaining_s':remaining,'doubled_forecast_plus_delivery_s':2*forecast+1200,'fit':2*forecast+1200<=remaining}
(P/'FORECAST.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
