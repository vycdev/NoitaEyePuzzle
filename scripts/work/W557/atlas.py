from prepare557 import D,names,eyes
from pathlib import Path
import json
a=json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
assert len(a['rows'])==18
_,ys=eyes()
with (D/'atlas').open('w') as f:
    for row in a['rows']:
        q=[]
        for name,(u,v) in zip(row['bodies'],row['coordinates']):
            p=names.index(name)
            assert 1<=u<v<=len(ys[p])+1 and 25<=v-u<=34
            q.append(ys[p][u-1:v-1])
            print(p,u-1,v-u,file=f)
        assert len(q)==2 and len(q[0])==len(q[1])
        assert all((x==a)==(y==b) for x,y in zip(*q) for a,b in zip(*q))
