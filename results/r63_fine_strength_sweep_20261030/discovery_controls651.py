import pathlib,sys,json
D=pathlib.Path(__file__).resolve().parent
from reducers651 import structure
from discovery651 import slow_detect
fixtures=json.loads((D/'generated/discovery_fixtures.json').read_text())
for p in fixtures:
 assert slow_detect(p['S'])==p['H'];z=structure(p['S'],p['H']);assert z['triangle_agreements']==p['n'] and z['hits']['triangle_agreements']==(p['n']==25) and z['triangle_failures']==0
# Deliberately inconsistent edge maps exercise the graph conflict branch; such
# a corrupted map is not claimed as valid output of the canonical detector.
p=fixtures[1];h=json.loads(json.dumps(p['H']));h[0]['arrows'][0][1],h[0]['arrows'][1][1]=h[0]['arrows'][1][1],h[0]['arrows'][0][1];z=structure(p['S'],h);assert z['triangle_failures']>0 and not z['hits']['triangle_agreements']
z=structure(p['S'],p['H'],cap=0);assert z['closure_status']=='UNKNOWN' and not z['hits']['closures']
O=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/action_strength_dose_v2_20261030/generated/physical/packets.jsonl')
q=next(q for q in map(json.loads,O.open()) if q['id']=='K0' and q['trial']==632000000 and not q['control']);assert slow_detect(q['S'])==q['H']
(D/'DISCOVERY_CONTROLS.json').write_text(json.dumps({'status':'PASS','natural_carrier':'632 physical K0, nine bodies, independently detected','triangles':'24 and 25 through actual discovery; deliberately corrupted arrow map exercises conflict veto','closure':'UNKNOWN forced by zero traversal cap'},indent=2)+'\n')
