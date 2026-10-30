import json,time
from rebuild676 import *
from core652 import writers
clock('pilot_report_before');design=json.loads((D/'DESIGN.json').read_text());p=json.loads((D/'PILOT.json').read_text());rows=[]
for s,z in p['studies'].items():
 rr=json.loads((OLD/'generated'/('rows_'+s+'.json')).read_text());rows.extend(r for r in rr if r['trial'] in z['trials'])
t=time.monotonic();writers(rows,design,G/'pilot_report676',reps=2000);elapsed=time.monotonic()-t
seed={'582':21.03,'597':9.66,'598':8.77,'632':23.81};scientific=0
for s,z in p['studies'].items():
 scientific+=2*z['measure_seconds']/z['carriers']*design[s]['expected_carriers']+4*z['discovery_seconds']+2*seed[s]
forecast=2*(scientific+4*elapsed)+1200;remaining=10800-(time.time()-START.timestamp())
p.update(status='PASS' if forecast<5400 and forecast<remaining else 'UNPOWERED_RUNTIME',report_seconds=elapsed,seed_replay_seconds=seed,forecast_seconds_including_reserve=forecast,remaining_seconds=remaining,formula='2*(two full measurement passes + 16-block literal discovery + 8-block seed replay + four measured report costs) + 1200 reserve',qualifications='Replayed 652 report consumer; separate independent report rebuild remains a validation obligation.',tail_gate=None)
save('PILOT.json',p);clock('pilot_forecast_checkpoint');assert p['status']=='PASS'
