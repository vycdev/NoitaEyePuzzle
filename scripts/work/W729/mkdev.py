"""Build development packets (published banks only, <= 95) for QC EN27 (cell 2) and QC FI30 (cell 3)."""
import json, sys
import partA
from w685lib import seeded_deck
lo, hi, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
assert hi <= 95, 'development uses published banks only'
D, H = seeded_deck()
jobs, banklog = partA.build(D, H, nbank=hi + 1)
pk = []
for j in jobs:
    if j['cell'] in (2, 3) and lo <= j['bank'] <= hi:
        norm = [[D.index(c) for c in w] for w in j['cards']]
        pk.append(dict(cell=j['cell'], bank=j['bank'], plant=j['plant'], R=j['R'], menu=j['menu'], panels=norm,
                       planted_f={str(k): v for k, v in j['planted_f'].items()} if j['planted_f'] else None))
json.dump(pk, open(out, 'w'))
print(len(pk))
