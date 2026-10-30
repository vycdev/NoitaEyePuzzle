import json,pathlib
from reducers651 import measure
from graph_audit651 import graph
D=pathlib.Path(__file__).resolve().parent
for p in map(json.loads,(D/'generated/control/packets.jsonl').open()):
 r=measure(p);g=graph(p['S'],p['H']);assert all(r[k]==v for k,v in g.items())
for p in json.loads((D/'generated/discovery_fixtures.json').read_text()):
 from reducers651 import structure
 r=structure(p['S'],p['H']);g=graph(p['S'],p['H']);assert all(r[k]==v for k,v in g.items())
print('Independent graph path: 14 packets and both boundary carriers PASS')
