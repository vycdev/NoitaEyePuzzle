import json,math,statistics,hashlib,datetime
from pathlib import Path
from fractions import Fraction
from scipy.stats import binom
O=Path(__file__).resolve().parent

def summarize(name):
 p=O/'generated'/f'{name}.jsonl'; rows=[json.loads(line) for line in p.read_text().splitlines()]
 signs=[]
 for r in rows:
  a,b=(r['arms'][arm]['measurement']['E8'] for arm in ('LF4','K0'))
  signs.append(None if a is None or b is None else (Fraction(*b)>Fraction(*a))-(Fraction(*b)<Fraction(*a)))
 return {'groups':len(rows),'language_counts':{l:sum(r['language']==l for r in rows) for l in ['en','fi']},'decrease':signs.count(1),'increase':signs.count(-1),'ties':signs.count(0),'missing':signs.count(None),'floor':2**-(signs.count(1)+signs.count(-1)),'LF4_median_E8':statistics.median(float(Fraction(*r['arms']['LF4']['measurement']['E8'])) for r in rows),'K0_median_E8':statistics.median(float(Fraction(*r['arms']['K0']['measurement']['E8'])) for r in rows),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
p=summarize('pilot');c=summarize('calibration');pt=p['ties']/p['groups']; projected=round(64*c['ties']/c['groups']);floor=2**-(64-projected)
power=0
for n in range(65):
 if n:
  passing=sum(binom.pmf(k,n,.8) for k in range(n+1) if binom.sf(k-1,n,.5)<.01)
 else:passing=0
 power+=binom.pmf(n,64,1-pt)*passing
z={'pilot':p,'calibration':c,'projected_n64_ties_from_calibration_rate':projected,'projected_n64_attainable_floor':floor,'assumed_0_8_sign_power_pilot_tie_rate':power,'limits':'No floor audit, planted-shift detection, block nulls, main, or final-report rebuild is completed. Preliminary outcomes do not authorize main.'}
(O/'PARTIAL_SUMMARY.json').write_text(json.dumps(z,indent=2)+'\n');print(json.dumps(z,indent=2))
with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':'calibration_partial','utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
