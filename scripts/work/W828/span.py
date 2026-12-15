"""Linear combinations of earlier word statistics. No fit or output of a path."""
import itertools as it
import math
import random
import time
from collections import Counter, defaultdict
from functools import lru_cache
import model as m
import relax


def crt(matrix, n):
    """Eliminate generator columns over both prime fields, then lift directions."""
    p = n//2
    field = {}
    for q in (2, p):
        pivots = {}
        for col in zip(*matrix):
            v = [x % q for x in col]
            for i, x in enumerate(v):
                if not x:
                    continue
                if i not in pivots:
                    scale = pow(x, -1, q)
                    pivots[i] = [(y*scale) % q for y in v]
                    break
                for j, z in enumerate(pivots[i]):
                    v[j] = (v[j]-x*z) % q
        field[q] = pivots
    zeros = [0]*len(matrix)
    for i in range(len(matrix)):
        g = (1 if i in field[2] else 2)*(1 if i in field[p] else p)
        two = field[2].get(i, zeros)
        odd = field[p].get(i, zeros)
        yield g, [(g*(p*x+(1-p)*y)) % n for x, y in zip(two, odd)]


def ring(matrix, n):
    """Column reduction directly in Z/n. Retain the nullifying multiple too."""
    cols = list(zip(*matrix))
    for i in range(len(matrix)):
        step = n
        direction = [0]*len(matrix)
        for v in cols:
            if v[i] % step == 0:
                continue
            d = math.gcd(step, v[i])
            b = pow(v[i]//d, -1, step//d)
            a = (d-b*v[i])//step
            direction = [(a*x+b*y) % n for x, y in zip(direction, v)]
            step = d
        yield step, direction
        if step == n:
            continue
        new = [tuple((x-(v[i]//step)*y) % n for x, y in zip(v, direction)) for v in cols]
        new.append(tuple(x*(n//step) % n for x in direction))
        cols = list(dict.fromkeys(v for v in new if any(v)))


def features(past, law):
    if law == "last":
        return (1,)+tuple(s for s, l in past[-1:])
    if law == "pair":
        return (1,)+tuple(s for s, l in past[-2:])
    if law == "length":
        return (1,)+((past[-1][0], past[-1][1]) if past else ())
    if law == "all":
        return (1,)+tuple(s for s, l in past)
    if law == "both":
        return (1,)+tuple(it.chain.from_iterable(past))
    raise ValueError(law)


def make_tables(r, rows, lo, hi, cap):
    if r == 0:
        edge = relax.first(rows, 82, lo, hi)
    else:
        scan = relax.ends(rows, 82, lo, hi)

    @lru_cache(None)
    def table(i, t):
        out = {}
        if r == 0:
            for z in range(82):
                q = edge(i, t, z)
                if q is not None and q[2].bit_count() <= cap:
                    out[z] = q
        else:
            for z, (j, h, diff) in scan(i, t).items():
                if len(diff) <= cap:
                    out[z] = (j, h, sum(1 << x for x in diff))
        return out
    return table


def search(rows, law, test, r, deadline, limit=m.LIMIT, func=features):
    lo, hi, cap, fresh = bounds[test]
    table = make_tables(r, rows, lo, hi, cap)
    reduce = (crt, ring)[r]
    c = Counter(nodes=0, branches=0, depth=0)

    def visit(active, used, w):
        if not active:
            return True
        c["nodes"] += 1
        c["depth"] = max(c["depth"], w)
        if time.process_time() >= deadline:
            raise m.Cap
        groups = defaultdict(list)
        for i, t, past in active:
            groups[func(past, law)].append((i, t, past))
        # Equal feature vectors must have equal effective space codes.
        blocks = []
        for feature, group in groups.items():
            options = {z:(used, []) for z in range(82)}
            for i, t, past in group:
                candidates = {}
                for z, (j, h, u) in table(i, t).items():
                    if z not in options:
                        continue
                    mask, tail = options[z]
                    if (mask | u).bit_count() > cap:
                        continue
                    next_row = [(i, j, past+((h, j-1-t),))] if j < len(rows[i]) else []
                    candidates[z] = (mask | u, tail+next_row)
                options = candidates
                if not options:
                    c["empty"] += 1
                    return False
            blocks.append((len(options), feature, options))
        blocks.sort()
        dim = len(blocks)
        basis = list(reduce([b[1] for b in blocks], 82))
        # Project onto successive coordinates. At each step all possible
        # residues form one coset with stride g. The suffix stays free.
        def take(j, offset, letters, tail):
            if j == dim:
                return visit(tail, 0 if fresh else letters, w+1)
            g, v = basis[j]
            opts = blocks[j][2]
            if g == 82:
                k = offset[j]
                q = opts.get(k)
                if q is None or (letters | q[0]).bit_count() > cap:
                    return False
                return take(j+1, offset, letters | q[0], tail+q[1])
            for k, (u, t) in sorted(opts.items()):
                if (k-offset[j]) % g or (u | letters).bit_count() > cap:
                    continue
                if c["branches"] >= limit:
                    raise m.Cap
                c["branches"] += 1
                if c["branches"] % 1024 == 0 and time.process_time() >= deadline:
                    raise m.Cap
                d = (k-offset[j])//g
                new = [(x+d*y) % 82 for x, y in zip(offset, v)]
                if take(j+1, new, letters | u, tail+t):
                    return True
            return False
        return take(0, [0]*dim, used, [])

    try:
        ok = visit([(i, 0, ()) for i in range(len(rows))], 0, 0)
    except m.Cap:
        ok = None
    return dict(ok=ok, **c)


bounds = {"L": (1, 32, 81, True), "F": (0, 999, 36, True), "P": (1, 32, 36, False)}


def test_linear():
    rng = random.Random(8282)
    c = Counter()
    for n, tests, cols in [(6, 500, 4), (10, 200, 3), (82, 25, 2)]:
        for _ in range(tests):
            f = rng.randint(1, cols)
            matrix = [[rng.randrange(n)*rng.choice((1, 2, n//2, 0)) % n for j in range(f)]
                      for i in range(rng.randint(1, 6))]
            def full(cols, limits):
                return {tuple(sum(x*y for x, y in zip(row, u)) % n for row in cols)
                        for u in it.product(*(range(v) for v in limits))}
            expected = full(matrix, [n]*f)
            c["matrices"] += 1
            c["images"] += len(expected)
            for reduce in (crt, ring):
                directions = list(reduce(matrix, n))
                steps = [n//g for g, v in directions]
                assert math.prod(steps) == len(expected)
                assert full(list(zip(*(v for g, v in directions))), steps) == expected
    return c


def cases():
    rng = random.Random(82820)
    for law in ("last", "length", "pair", "all", "both"):
        for i in range(4):
            words = 5
            keys = [[rng.randrange(82) for _ in range(2*words+1)] for _ in range(words)]
            chart = rng.sample(range(1, 82), 19)
            rows = []
            for j in range(9):
                z, past = [], ()
                for w in range(words):
                    v = [rng.choice(chart) for _ in range(rng.randint(2, 8))]
                    b = sum(x*y for x,y in zip(features(past, law), keys[w]))
                    z.extend((x+b) % 82 for x in v+[0])
                    past += ((sum(v) % 82, len(v)),)
                rows.append(bytes(z))
            yield law, rows


def main():
    start = time.process_time()
    c = test_linear()
    for law, rows in cases():
        for r in range(2):
            z = search(rows, law, "P", r, start+450)
            assert z["ok"], (law, z)
            c["positive"] += 1
    c["cpu"] = time.process_time()-start
    print(c, flush=True)
    data = {}
    _, packets = m.inputs()
    start = time.process_time()
    for test in ("F", "L", "P"):
        for law in ("all", "length", "pair", "last"):
            records = {}
            totals, times = Counter(), [0, 0]
            for name, (_, rows) in packets.items():
                # Superset rejections imply narrower ones directly.
                if any(data.get(t+"_"+u, {}).get("records", {}).get(name, {}).get("ok") is False
                       for t in (["F", "L", "P"] if test == "P" else [test])
                       for u in ({"last":["all","length","pair"],"pair":["all"]}.get(law, [])+[law])):
                    continue
                pair = []
                for r in range(2):
                    t = time.process_time()
                    z = search(rows, law, test, r, start+600)
                    times[r] += time.process_time()-t
                    pair.append(z)
                assert pair[0] == pair[1], pair
                records[name] = pair[0]
                totals[str(z["ok"])] += 1
                totals["branches"] += z["branches"]
                totals["nodes"] += z["nodes"]
                totals["maxdepth"] = max(totals["maxdepth"], z["depth"])
                if z["ok"] is None:
                    print("cap", test, law, name, z, flush=True)
            data[test+"_"+law] = dict(totals=totals, times=times, records=records)
            print(test, law, totals, times, flush=True)
            m.save("span.json", dict(practice=c, runs=data))
            if time.process_time()-start >= 600:
                return


if __name__ == "__main__":
    main()
