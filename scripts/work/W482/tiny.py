"""Five sites, forward enumeration versus inversion on the union of input wires."""
from collections import defaultdict, Counter
from itertools import permutations, product
from tree import OUT, w, decode, canonical, flatten, pairwise, legal, constraints, save, perf_counter


def forward(base):
    valid = set(range(1,5)) - {base.index(0)}
    traces = {s: bytes(w.emit_physical(base, range(5), s)) for s in product(valid,repeat=4)}
    table = {}
    for h, k in permutations(valid, 2):
        for x, y, z, u, v in product(valid, repeat=5):
            if y == z or len({h,k,x,y,z,u,v}) > 3:
                continue
            key = traces[h,x,y,u], traces[k,x,z,v]
            assert key not in table
            table[key] = canonical([x,y,u,x,z,v])
    return table


def run():
    t = perf_counter()
    tables = {base:forward(base) for base in permutations(range(5))}
    union = defaultdict(set)
    for table in tables.values():
        for key, partition in table.items():
            union[key].add(partition)
    single = {wire for key in union for wire in key}
    counts = Counter()
    for base, expected in tables.items():
        rows = {wire:decode(base, range(5), [wire])[0] for wire in single}
        for wire, row in rows.items():
            assert bytes(w.emit_trace(base, range(5), row)) == wire
        recovered = {}
        for key, classes in union.items():
            pair = rows[key[0]], rows[key[1]]
            if not pairwise(pair, [(0,1,1)]):
                continue
            counts['pair'] += len(classes)
            if not all(legal(base, pair, 3)):
                continue
            body = flatten(r[1:] for r in pair)
            for c in classes:
                flag = constraints(body,c)[1]
                assert flag == (expected.get(key) == c)
                if flag:
                    recovered[key] = c
        assert recovered == expected
        counts['accepted'] += len(recovered)
    counts.update(dict(bases=len(tables), wires=len(union), single=len(single),
                       inputs=sum(map(len,union.values())), seconds=perf_counter()-t))
    save(OUT/'tiny.json', counts)
    print(counts)


if __name__ == '__main__':
    run()
