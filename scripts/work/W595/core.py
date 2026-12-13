"""Small stand-alone verifier for W595's two primary decisions.

From the repository root run python3 -B scripts/work/W595/core.py.
Requires only Python 3.9+, the trigram CSV, and five compact JSON receipts.
It never imports solver code or consults the generated directory.
"""
import csv
import json
from collections import Counter
from itertools import combinations
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / 'results/work/W595'


def receipt(name):
    return json.loads((RESULTS / (name + '.json')).read_text())


def panels():
    names = [name for i in range(1, 5) for name in ('east'+str(i), 'west'+str(i))]
    raw = {name: [] for name in names + ['east5']}
    with (ROOT / 'data/derived/trigrams.csv').open(newline='') as source:
        for record in csv.DictReader(source):
            seq = raw[record['message']]
            assert int(record['index']) == len(seq)
            value = int(record['digits_base5'], 5)
            assert int(record['value']) == value
            seq.append(value)
    bodies = [seq[1:] for seq in raw.values()]
    assert [len(body) for body in bodies] == [98, 102, 117, 101, 136, 123, 118, 119, 113]
    assert all(body[0] == 66 for body in bodies)
    assert set().union(*map(set, bodies)) == set(range(83))
    return bodies


def partition(rows, n):
    assert len(rows) == n and all(1 <= len(row) <= 5 for row in rows)
    assert sorted(x for row in rows for x in row) == list(range(83))


def padded(data, n, zero, bodies):
    rows = data['cover']
    partition(rows, n)
    assert len(data['padded']) == n
    for row, witnesses in zip(rows, data['padded']):
        assert len(witnesses) == 9
        for seq, (cut, blocks) in zip(bodies, witnesses):
            assert 0 <= cut < 2*len(row)
            assert not zero or cut == 0
            assert blocks and all(sorted(block) == sorted(2*row) for block in blocks)
            expected = [x for x in seq if x in row]
            assert sum(blocks, [])[cut:cut+len(expected)] == expected


def capacity(edge, proof):
    """Enumerate all cliques of size at most five, a necessary superset.

    No assumption about pair sufficiency is required for a lower bound.
    """
    weight = proof['weights']
    assert len(weight) == 83 and all(type(w) is int for w in weight)
    graph = [set() for _ in range(83)]
    for x, y in combinations(range(83), 2):
        if edge(x, y):
            graph[x].add(y)
            graph[y].add(x)

    def visit(available, k, total):
        while available:
            x = available.pop()
            value = total + weight[x]
            yield value
            if k < 5:
                yield from visit(available & graph[x], k+1, value)

    maximum = max(visit(set(range(83)), 1, 0))
    assert maximum > 0
    return (sum(weight) + maximum - 1) // maximum, [x for x in range(83) if not graph[x]]


def check():
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    bodies = panels()
    counts = list(map(Counter, bodies))

    def pair_at_zero(x, y):
        # A third occurrence before the other sign has used two tickets fails.
        for seq in bodies:
            a = b = 0
            for z in seq:
                a += z == x
                b += z == y
                if max(a, b) > 2:
                    return False
                if a == b == 2:
                    a = b = 0
        return True

    def possible_pair(x, y):
        # Some ordering. Remove complete balanced blocks, then at most two of each.
        return all(max(c[x], c[y]) <= 2*(min(c[x], c[y])//2) + 2 for c in counts)

    padded(receipt('arm1'), 27, False, bodies)
    padded(receipt('free17'), 17, False, bodies)
    assert 16*5 < 83
    zero = receipt('bound_zero')
    padded(zero, 41, True, bodies)
    lower, forced = capacity(pair_at_zero, zero)
    assert lower == 41 and forced == receipt('arm0')['forced'] and len(forced) == 22

    data = receipt('counts')
    possible = data['possible0']
    assert capacity(possible_pair, possible)[0] == 29
    partition(possible['cover'], 29)
    for row in possible['cover']:
        for c in counts:
            sizes = [c[x] for x in row]
            assert max(sizes) <= 2*(min(sizes)//2) + 2

    # Universal free witness. Each nonsingleton has at most one sign with
    # more than two occurrences per panel. Cut just after its second use.
    rows = data['universal1']['cover']
    partition(rows, 24)
    for row in rows:
        if len(row) == 1:
            continue
        for c in counts:
            assert max(c[x] for x in row) <= 4
            assert sum(c[x] > 2 for x in row) <= 1
    assert sum(any(c[x] > 4 for c in counts) for x in range(83)) == 9
    print('Verified minima of 17 free and 41 zero. Counts alone decide the 27-pool test.')


if __name__ == '__main__':
    check()
