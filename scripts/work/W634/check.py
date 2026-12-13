"""Independent data and certificate verifier. Run directly on saved receipts."""
import csv
import json
from pathlib import Path

OUT = Path('results/work/W634')
NAMES = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()


def read_csv():
    raw = {name: [] for name in NAMES}
    with open('data/derived/trigrams.csv') as stream:
        for record in csv.DictReader(stream):
            values = raw[record['message']]
            assert int(record['index']) == len(values)
            value = int(record['digits_base5'], 5)
            assert value == int(record['value'])
            values.append(value)
    return [raw[name] for name in NAMES]


def recount(packet, trim):
    masks = [0]*83
    counts = {}
    for body in packet:
        for i in range(len(body)-1, trim, -1):
            x, y = body[i], body[i-1]
            assert x != y
            masks[x] |= 1 << y
            masks[y] |= 1 << x
            edge = frozenset([x, y])
            counts[edge] = counts.get(edge, 0) + 1
    return [bin(m).count('1') for m in masks], counts


def verify(packet, trim, proof):
    d, counts = recount(packet, trim)
    k = proof['minimum']
    assert d == proof['degrees'] and max(d) == k
    assert proof['centers'] == [x for x in range(83) if d[x] == k]
    assert len(counts) == proof['types'] and sum(counts.values()) == proof['occurrences']
    assert proof['feasible'] == {str(j): j >= k for j in (26, 27, 29, 30)}
    classes = proof['classes']
    assert len(classes) == k
    lookup = {}
    for j, matching in enumerate(classes):
        assert len(set(x for e in matching for x in e)) == 2*len(matching)
        for e in matching:
            assert frozenset(e) not in lookup
            lookup[frozenset(e)] = j
    assert lookup.keys() == counts.keys()
    for mode in ('free', 'paired'):
        bank = proof[mode]
        assert len(bank) == k
        for row, matching in zip(bank, classes):
            assert sorted(row) == list(range(83))
            assert all(row[y] == x for x, y in enumerate(row))
            assert sum(i == x for i, x in enumerate(row)) == (
                1 if mode == 'paired' else 83-2*len(matching))
        for body in packet:
            for i in range(trim, len(body)-1):
                u, v = body[i:i+2]
                row = bank[lookup[frozenset([u, v])]]
                assert row[u] == v and row[v] == u


if __name__ == '__main__':
    bodies = [b[1:] for b in read_csv()]
    assert sorted(set(sum(bodies, []))) == list(range(83))
    for t, p in enumerate(json.loads((OUT/'eye.json').read_text())):
        verify(bodies, t, p)
        print(t, p['minimum'], p['centers'], p['types'], p['occurrences'], p['feasible'])
