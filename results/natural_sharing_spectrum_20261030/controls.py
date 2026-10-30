#!/usr/bin/env python3
"""Independent finite literal-window control, not a packet sampler."""
import json
from pathlib import Path
from datetime import datetime, timezone

def same(a, b):
    def canonical(x):
        return json.dumps(json.loads(json.dumps(x, ensure_ascii=False)), sort_keys=True, ensure_ascii=False)
    return canonical(a) == canonical(b)

def discover(bodies, minimum):
    covered = [set() for _ in bodies]
    runs = []
    positions = [(i, j) for i, s in enumerate(bodies) for j in range(len(s))]
    for x, (a, i) in enumerate(positions):
        for b, j in positions[x + 1:]:
            if i and j and same(bodies[a][i-1], bodies[b][j-1]):
                continue
            n = 0
            while i+n < len(bodies[a]) and j+n < len(bodies[b]) and same(bodies[a][i+n], bodies[b][j+n]):
                n += 1
            if n >= minimum:
                runs.append([a, i, b, j, n])
                covered[a].update(range(i, i+n))
                covered[b].update(range(j, j+n))
    return {'runs': len(runs), 'coverage': [len(s) for s in covered]}

# Expected values are declared before any control executes.
cases = [
    {'name': 'three_body', 'bodies': ['ABCDX', 'ABCDY', 'ZBCDZ'], 'minimum': 3, 'expected': {'runs': 3, 'coverage': [4,4,3]}},
    {'name': 'distinct', 'bodies': ['ABCDEFGHIJKLMNOPQRSTUVWXYZ'], 'minimum': 2, 'expected': {'runs': 0, 'coverage': [0]}},
    {'name': 'duplicate', 'bodies': ['ABCDEF', 'ABCDEF'], 'minimum': 4, 'expected': {'runs': 1, 'coverage': [6,6]}},
]
results = []
for c in cases:
    got = discover(c['bodies'], c['minimum'])
    results.append({'name': c['name'], 'expected': c['expected'], 'actual': got, 'pass': same(got, c['expected'])})
receipt = {'utc': datetime.now(timezone.utc).isoformat(), 'controls': results, 'all_pass': all(r['pass'] for r in results)}
Path(__file__).with_name('CONTROLS.json').write_text(json.dumps(receipt, indent=2) + '\n')
if not receipt['all_pass']:
    raise SystemExit('control failure')
