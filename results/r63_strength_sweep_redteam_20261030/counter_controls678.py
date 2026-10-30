import json,pathlib
from instrument678 import decisions,lag_arrays,literal_arrays
D=pathlib.Path(__file__).resolve().parent
packets=[json.loads(x) for x in (D/'generated/control/packets.jsonl').open()]
for p in packets: assert lag_arrays(p['S'])==literal_arrays(p['S'])
base={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25,'triangle_failures':0,'closure_status':'AT_LEAST'}
h=[0]*64;o=[36]*64;h[4]=8;h[8]=45
assert decisions(base,h,o,0)[1:]==(True,True)
for patch in ({'triangle_agreements':24},{'triangle_failures':1},{'closure_status':'UNKNOWN'}):
 x=base|patch;assert decisions(x,h,o,0)[1:]==(False,False)
assert not decisions(base,h,[0]*64,0)[2]
assert not decisions(base,h,o,1)[2]
for field in ('passages','extras','closures','noncommuting'):
 x=base.copy();x[field]-=1;assert not decisions(x,h,o,0)[1]
(D/'COUNTER_CONTROLS.json').write_text(json.dumps({'two_counter_routes_packets':len(packets),'predicate_synthetic_support_24_fail_25_pass':True,'conflict_unknown_and_zero_opportunity_veto':True,'limits':'Synthetic predicate tests; detector and graph not exercised.'},indent=2)+'\n')
print('paired counters',len(packets),'predicate controls passed')
from discovery678 import triangle
from instrument678 import graph
fixtures=json.loads((D/'generated/discovery_fixtures.json').read_text())
for f in fixtures:
 z=graph(f['S'],f['H']);assert z['triangle_agreements']==f['n'] and z['triangle_failures']==0
assert graph(fixtures[1]['S'],fixtures[1]['H'],limit=0)['closure_status']=='UNKNOWN'
import copy
for f in fixtures[1:]:
 bad=copy.deepcopy(f['H']); x=bad[0]['arrows'][0]; x[1]=(x[1]+1)%83
 try:
  support,conflict=triangle(f['S'],bad)
  if conflict: print('corrupted map yields',conflict,'conflicts')
 except KeyError: print('corruption invalidated path map')
