#!/usr/bin/env python3
import copy,json
from pathlib import Path
from diagnostic596 import replay,masks,triangles,fixed_segments
P=Path(__file__).resolve().parent/'generated'; p=json.loads((P/'physical_plant.json').read_text());k=copy.deepcopy(p['key']);k['deck']=[(x+1)%83 for x in k['deck']]
out=[replay(k,x)[0] for x in p['pt']];assert out==[[(x+1)%83 for x in body] for body in p['S']]
q=dict(key=k,pt=p['pt'],S=out,scope='label-conjugate physical second packet; paired control, not independent power')
(P/'physical_plant_second.json').write_text(json.dumps(q,separators=(',',':'))+'\n')
