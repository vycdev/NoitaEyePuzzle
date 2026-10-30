#!/usr/bin/env python3
"""Post-seal comparison, using the frozen comparisons in FREEZE.json."""
import hashlib, importlib.util, json, sys
from pathlib import Path
P=Path('results/eye_runs_shape_cache_independent_recount_20261030'); G=P/'generated'
spec=importlib.util.spec_from_file_location('census',P/'recount526.py'); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def read(path,pin):
 raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==pin,(str(path),'hash');return json.loads(raw)
def check(directory):
 c=json.loads((directory/'counts.json').read_bytes()); prior=read(Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/eye_first_hazard_schema_safe_recount_20261030/COUNTS.json'),'3f600c7b9870e6207c9528163b1af8e2054cf8238dfd2f5ae5a917ffbd337fe2'); comparisons=m.compare(c,prior)
 old=read(Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/eye_postfork_occupancy_independent_recount_20261030/generated/sealed/counts.json'),'2a9f35c8e43ab707eba4f4c7199c37083dbd65a2fee7e6e59f6b5e68b7991bec')
 for a,b in [('FULL','FULL'),('DROP_PAIR_E1_W1','DROP_DYAD'),('DROP_BOTH_BODIES_E1_W1','DROP_BODIES')]:
  for k,(x,y) in enumerate(zip(c[a]['lags'],old[b]['lags']),1):
   for k1,k2 in [('lag','lag'),('recurrent','equalities'),('opportunities','opportunities'),('events','first_events'),('risk','first_risk')]: assert x[k1]==y[k2],(a,k,k1,x[k1],y[k2])
  for i,(lo,hi) in enumerate(m.EDGES):
   x=c[a]['bins'][i]; y=old[b]['bins'][f'{lo}-{hi}']
   for k1,k2 in [('recurrent','equalities'),('opportunities','opportunities'),('events','first_events'),('risk','first_risk')]: assert x[k1]==y[k2],(a,lo,hi,k1,x[k1],y[k2])
 for name,expected in [('FULL',(13,2,1,[26,83],66)),('DROP_PAIR_E1_W1',(3,0,0,[9,64],48))]:
  v=c[name]; actual=(v['Lmax'],v['N4'],v['N8'],v['RF'],v['S2']);assert actual==expected,(name,actual,expected)
 published=json.loads(Path('results/tb3_fresh_shape_marginals_20261029/PROTOCOL.json').read_bytes())['published']; actual=c['FULL']['marginals'];assert actual[:2]==[[2,33],[17,33]]; values=[actual[0][0]/actual[0][1],actual[1][0]/actual[1][1],*actual[2:]]
 for i,(x,y) in enumerate(zip(values,published)): assert abs(x-y)<=1e-9,('155',i,x,y)
 return {'status':'PASS','487_rows':comparisons,'497_sealed_lags_and_numeric_bins':'PASS','497_historical_protocol_verdict':'FAILED_CONTROL unchanged; no relabelling','published_full_and_deletion_runs':'PASS','published_155':'PASS','tolerance':1e-9,'155_values':values,'discrepancies':[]}
try: result=check(G/sys.argv[1])
except (AssertionError,KeyError,ValueError,IndexError) as e: result={'status':'DISCREPANCY','smallest_encountered_witness':str(e)}
(G/sys.argv[1]/'comparison.json').write_bytes(m.enc(result));print(json.dumps(result))
