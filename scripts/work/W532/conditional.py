import json
from prepare import D,O,eyes,lens,names,rng,legal,write
from pathlib import Path
from collections import Counter
import csv

atlas=json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
fixed={name:set() for name in names}
for row in atlas['rows']:
    for name,(u,v) in zip(row['bodies'],row['coordinates']):
        fixed[name].update(range(u,v))
assert {k:len(v) for k,v in fixed.items()}==atlas['overlap']['unique_endpoint_coverage']
free=[sorted(i-1 for i in range(24,n+1) if i not in fixed[name]) for name,n in zip(names,lens)]
chart,wires=eyes()
attempts=Counter()
with (D/'N').open('w') as f:
    for case in range(1,1000):
        g=rng('N',case)
        for b,(wire,ix) in enumerate(zip(wires,free)):
            z=wire.copy()
            pool=[wire[j] for j in ix]
            while True:
                g.shuffle(pool)
                attempts[names[b]]+=1
                for j,v in zip(ix,pool): z[j]=v
                if legal(z,chart.index(66)):break
            assert Counter(z)==Counter(wire)
            assert all(i in ix or x==y for i,(x,y) in enumerate(zip(z,wire)))
            write(f,z)
with (O/'scan.csv').open() as f:
    rows=list(csv.DictReader(f))
assert len(rows)==432
score=max(min(int(row['longest']) for row in rows[i:i+9]) for i in range(0,len(rows),9))
(D/'cut').write_text(str(score)+'\n')
(O/'conditional.json').write_text(json.dumps(dict(score=score,free=free,attempts=attempts),indent=1)+'\n')
print(score,attempts)
