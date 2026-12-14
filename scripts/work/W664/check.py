"""Small independent check of W664's two central negative results.

From repository root, python3 -B scripts/work/W664/check.py.
Uses only the derived CSV and the compact primary receipt.
"""
import csv
import json
from collections import Counter
from itertools import product, permutations

panels = {k: [] for k in 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()}
with open('data/derived/trigrams.csv') as stream:
    for row in csv.DictReader(stream):
        name = row['message'][0].upper() + row['message'][-1]
        assert int(row['index']) == len(panels[name])
        value = int(row['digits_base5'], 5)
        assert value == int(row['value'])
        panels[name].append(value)
assert all(row[1] == 66 for row in panels.values())
alphabet = sorted({x for row in panels.values() for x in row[1:]})
assert len(alphabet) == 83 and alphabet[66] == 66
spans = [(k, start-1, row[start:start+31]) for k,row in panels.items()
         for start in range(2, len(row)-30)]
assert len(spans) == 748

# FI has no internal AA or OO. An EN copy can supply at most one
# adjacent pair of that letter. Five S copies give at most two pairs.
fi = ['HAHMO', 'VOI', 'SANOA']
en = ['THIS', 'SEEMS', 'DANGEROUS']
for left, right in product(permutations(fi), permutations(en)):
    a, b = ''.join(left), ''.join(right)
    for x in 'AO':
        assert x+x not in a and a.count(x) == 3 and b.count(x) == 1
    assert (a+b).count('S') == 5
triples = Counter(sum(w.count(r)//3 for r in set(w)) for _,_,w in spans)
assert triples == {0:459, 1:248, 2:41}

with open('results/work/W664/primary.json') as stream:
    receipt = json.load(stream)
for j, (unit, lead, tagged) in enumerate(product(['letter','word'], range(2), range(2))):
    streams = [list(''.join(track)) if unit == 'letter' else track[:] for track in (fi,en)]
    events = []
    l = lead
    while any(streams):
        if streams[l]:
            events.extend((l,c) for c in streams[l].pop(0))
        l = 1-l
    text = ''.join(c for _,c in events)
    t = []
    for i, (l,c) in enumerate(events):
        run = len(text[:i]) - len(text[:i].rstrip(c))
        t.append((l if tagged else None, c, run%2))
    hist = Counter()
    sites = []
    for name,start,w in spans:
        left, right = {}, {}
        size = 0
        for x,y in zip(t,w):
            if left.setdefault(x,y) != y or right.setdefault(y,x) != x:
                break
            size += 1
        hist[str(size)] += 1
        sites.append((size,name,start))
    best = max(sites)[0]
    row = receipt['arms'][j]
    assert row['arm'] == [unit,lead,tagged]
    assert best < 31 and row['hits'] == 0 and hist == row['prefix_histogram']
    assert [s for s in sites if s[0] == best] == [
        (r['prefix'],r['panel'],r['start']) for r in row['longest']]
    print(unit, ('FI','EN')[lead], ('shared','tagged')[tagged], 'prefix', best)
print('0 of', 8*len(spans), 'matches. Disjoint triples per span', dict(triples))
