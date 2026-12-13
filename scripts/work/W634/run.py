"""Run from repository root with python3 -B scripts/work/W634/run.py."""
from collections import Counter
import itertools
import json
import sys
import time
from bank import SIZES, LENS, rng, graph, degrees, color, complete, solve
from check import NAMES, OUT, read_csv, recount, verify

sys.path.insert(0, 'scripts')
import corpus


def load():
    data = corpus.load()
    raw = read_csv()
    assert NAMES == corpus.NAMES and set(NAMES) == set(data)
    for name, wire in zip(NAMES, raw):
        item = data[name]
        rows = item['rows']
        assert rows == [list(map(int, s)) for s in item['rendered_stream'].rstrip('5').split('5')]
        assert corpus.triangles(rows) == item['trigrams']
        # Reconstruct each pair of adjacent triangles as a six-digit block.
        rebuilt = []
        for a, b in zip(rows[::2], rows[1::2]):
            for i in range(0, len(a), 3):
                digits = a[i:i+2] + b[i:i+1] + b[i+1:i+3][::-1] + a[i+2:i+3]
                assert len(digits) in (3, 6)
                rebuilt.extend(int(''.join(map(str, digits[j:j+3])), 5)
                               for j in range(0, len(digits), 3))
        assert rebuilt == wire == item['values'] == [x['value'] for x in item['trigrams']]
        assert sum(map(len, rows)) == 3*len(wire)
    packet = [r[1:] for r in raw]
    assert tuple(map(len, packet)) == LENS
    assert all(b[0] == 66 for b in packet) and sorted(set(sum(packet, []))) == list(range(83))
    return packet


def save(name, value):
    (OUT/(name+'.json')).write_text(json.dumps(value, separators=(',', ':'))+'\n')


def small():
    records = []
    for kind, sizes in [('cycle', range(3, 84, 2)), ('clique', range(1, 8))]:
        for n in sizes:
            edges = ([(i, i+1) for i in range(n-1)]+[(0, n-1)] if kind == 'cycle'
                     else list(itertools.combinations(range(n), 2)))
            k = 3 if kind == 'cycle' else (0 if n == 1 else n-1+n%2)
            if k:
                assert (k-1)*(n//2) < len(edges) and color(edges, k-1, n) is None
            proof = color(edges, k, n)
            for pair in (False, True):
                moves = complete(proof['classes'], n, pair)
                assert len(moves) == k
                assert all(all(row[row[i]] == i for i in range(n)) for row in moves)
                assert all(any(row[x] == y and row[y] == x for row in moves) for x, y in edges)
                if pair:
                    assert all(sum(x == i for i, x in enumerate(row)) == n%2 for row in moves)
            records.append([kind, n, k, proof['attempt'], proof['swaps']])
    return records


def plant(rep):
    rand = rng('bank', rep)
    k = SIZES[rep%4]
    labels = rand.sample(range(83), 83)
    byes = rand.sample([i for i in range(83) if labels[i] != 66], k)
    bank = [[labels[(2*i-labels.index(x))%83] for x in range(83)] for i in byes]
    assert all(sum(x == y for x, y in enumerate(p)) == 1 and
               all(p[p[x]] == x for x in range(83)) for p in bank)
    packet = []
    for length in LENS:
        body = [66]
        if not packet:
            body.extend([bank[0][66], 66])
            for row in bank:
                body.extend([row[66], 66])
        while len(body) < length:
            x = body[-1]
            body.append(rand.choice([p[x] for p in bank if p[x] != x]))
        packet.append(body)
    outside = min(set(range(83)) - {66} - {row[66] for row in bank})
    results = []
    for t in (0, 1):
        p = solve(packet, t)
        verify(packet, t, p)
        assert p['minimum'] == k and 66 in p['centers']
        edges = graph(packet, t)
        assert all(any(row[x] == y and row[y] == x for row in bank) for x, y in edges)
        edges[tuple(sorted((66, outside)))] += 1
        assert degrees(edges)[66] == k+1 and color(edges, k) is None
        assert recount(packet + [[66, outside, 66]], t)[0][66] == k+1
        results.append([p['types'], k, p['attempt'], p['swaps'], outside])
    return results


def draw(packet, rep, arm='N', masks=None):
    rand = rng(arm, rep)
    result, tries = [], []
    for i, body in enumerate(packet):
        fixed = {0} if masks is None else masks[i]
        idx = [j for j in range(len(body)) if j not in fixed]
        values = [body[j] for j in idx]
        b = body.copy()
        attempts = 0
        while True:
            attempts += 1
            rand.shuffle(values)
            for j, v in zip(idx, values):
                b[j] = v
            if all(x != y for x, y in zip(b, b[1:])):
                break
        assert Counter(b) == Counter(body) and all(b[j] == body[j] for j in fixed)
        result.append(b)
        tries.append(attempts)
    return result, tries


def compare(packet, eyes, arm='N', masks=None, count=99):
    samples = []
    for rep in range(count):
        q, tries = draw(packet, rep, arm, masks)
        bounds = []
        for t in (0, 1):
            d = degrees(graph(q, t))
            assert d == recount(q, t)[0]
            bounds.append(max(d))
        samples.append([bounds, tries])
    hist = [dict(sorted(Counter(x[0][t] for x in samples).items())) for t in (0, 1)]
    ranks = [1+sum(x[0][t] <= eyes[t]['minimum'] for x in samples) for t in (0, 1)]
    adjusted = [min(count+1, max(r, 2*min(ranks))) for r in ranks]
    print(arm, hist, ranks, adjusted, sum(sum(x[1]) for x in samples))
    save(arm, dict(samples=samples, hist=hist, lower=ranks, holm=adjusted, denominator=count+1))


if __name__ == '__main__':
    start = time.perf_counter()
    save('controls', dict(small=small(), banks=[plant(i) for i in range(24)]))
    print('controls', time.perf_counter()-start)
    packet = load()
    eyes = [solve(packet, t) for t in (0, 1)]
    for t, p in enumerate(eyes):
        verify(packet, t, p)
        print(t, p['minimum'], p['centers'], p['types'], p['attempt'], p['swaps'],
              sorted(enumerate(p['degrees']), key=lambda x:-x[1])[:15])
    save('eye', eyes)
    compare(packet, eyes)
    print('total', time.perf_counter()-start)
