"""Print numeric evidence from the primary receipt."""
import json
from pathlib import Path
from collections import Counter

doc = json.loads((Path(__file__).resolve().parents[3] / 'results/work/W700/primary.json').read_text())
print({k:v for k,v in doc.items() if k not in ('inputs','rows','readings','panel_aliases')})
print('panel aliases',len(doc['panel_aliases']))
print('readings',Counter(z[2] for z in doc['readings']))
for frame in ('c1','c3'):
    rows = [r for r in doc['rows'] if r['rule'].startswith(frame)]
    print(frame, 'packet',Counter(r['support'] for r in rows))
    for group in [*zip(*(r['panels'] for r in rows)),sum([r['panels'] for r in rows],[])]:
        print(group[0][0] if len(group) == len(rows) else 'all',
              sum(x[1] for x in group),
              *[(min(a),max(a)) if None not in a else Counter(a) for a in list(zip(*group))[2:]])
    for idx in (2,5,6,7):
        a = [(x[idx],r['rule'],x[0]) for r in rows for x in r['panels']]
        if all(x[0] is not None for x in a):
            best = sorted(a,reverse=idx!=2)
            print(idx,best[0],sum(z[0]==best[0][0] for z in a))
