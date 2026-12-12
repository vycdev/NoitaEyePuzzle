"""Local arithmetic certificate. No candidate reconstruction or scoring."""
import csv
import json
from pathlib import Path
from collections import defaultdict

root = Path(__file__).resolve().parents[3]
out = root/'results/work/W531'
result = json.loads((out/'sealed.json').read_bytes())
assert not result['offer'] and result['distinct']==29
(order,) = {tuple(p) for p,h in result['winners']}
assert sorted(h for p,h in result['winners']) == list(range(29))
rows = defaultdict(list)
with (root/'data/derived/trigrams.csv').open() as f:
    for row in csv.DictReader(f):
        if int(row['index']):
            rows[row['message']].append(int(row['value']))
checks = {}
for name,b in rows.items():
    # y is displaced up one by the deletion exactly when previous < y.
    def outside(t):
        return (b[t] - int(b[t-1]<b[t]) - 17*t) % 82 >= 29
    offsets = {c:1+sum((len(b)+4-d)//6 for d in order[:order.index(c)]) for c in range(3)}
    mask = [outside(t) for t in offsets.values()]
    checks[name] = dict(t=list(offsets.values()),outside=mask,
                        total=sum(map(outside,range(1,len(b)))))
assert sum(v['total'] for v in checks.values()) == result['minimum']
proof = dict(panels=checks, all_penalized=all(any(v['outside']) for v in checks.values()))
with (out/'certificate.json').open('x') as f:
    json.dump(proof,f,indent=2)
    f.write('\n')
print(proof)
