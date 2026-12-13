"""Follow-up 2. Number panels from least significant bit in natural order."""
import time
from itertools import combinations
from check import verify, read_csv
from bank import solve, SIZES, color
from run import save
from context import SHORT


def audit(packet, trim):
    masks = {}
    for j, b in enumerate(packet):
        for i in range(trim, len(b)-1):
            e = tuple(sorted(b[i:i+2]))
            masks[e] = masks.get(e, 0) | 1 << j
    data = []
    for r in range(1, 10):
        for ids in combinations(range(9), r):
            mask = sum(1 << i for i in ids)
            sub = [packet[i] for i in ids]
            p = solve(sub, trim)
            verify(sub, trim, p)
            edges = sorted(e for e, m in masks.items() if mask & m)
            assert color(edges, p['minimum'])['classes'] == p['classes']
            assert p['minimum'] == max(sum(i in e for e in edges) for i in range(83))
            data.append([mask, r, p['minimum'], p['centers'], p['types'], p['attempt']])
    for k in SIZES:
        counts = [sum(r == n and d > k for _, r, d, *_ in data) for n in range(1, 10)]
        first = next(m for m, r, d, *_ in data if d > k)
        print(k, counts, [x for i, x in enumerate(SHORT) if first >> i & 1])
    print('omitting', [next(d for m, _, d, *_ in data if m == 511-(1 << i)) for i in range(9)])
    return data


if __name__ == '__main__':
    start = time.perf_counter()
    packet = [r[1:] for r in read_csv()]
    save('subsets', [audit(packet, t) for t in (0, 1)])
    print('total', time.perf_counter()-start)
