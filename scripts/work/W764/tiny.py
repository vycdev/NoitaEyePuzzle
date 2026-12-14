"""Tiny exhaustive controls on Z_n: nested single-entry test and quarter test versus brute force over all subsets."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import itertools, json, random
import w764lib as L
P = L.P
rng = random.Random(76401)

def single_ok_n(vis, m, f, n):
    pts = [(0, 0), (n - 1, m - 1)] + [(y, f(m, s)) for y, s in vis]
    pts.sort()
    return all(0 <= o1 - o0 <= y1 - y0 for (y0, o0), (y1, o1) in zip(pts, pts[1:]))

def brute(e, vis, m, f, n):
    others = [x for x in range(n) if x != e]
    for comb in itertools.combinations(others, m - 1):
        Pset = set(comb) | {e}
        if all(sum(((e - y + j) % n) in Pset for j in range(y)) == f(m, s) for y, s in vis):
            return True
    return False

def quick(vis):
    hmin = min((y for y, s in vis if 4 * s > 3 * P), default=None)
    lmax = max((y for y, s in vis if 4 * s < P), default=None)
    return hmin is not None and lmax is not None and lmax >= hmin

stats = {"cases": 0, "single_decisions": 0, "quick_forced": 0, "mismatch": 0, "quick_unsound": 0}
for n in (6, 7, 8):
    for case in range(400):
        f = L.ordR if case % 2 == 0 else L.ordF
        kind = case % 4 // 2       # 0 planted from a random partition, 1 random events
        labels = [rng.randrange(rng.randint(1, n)) for _ in range(n)]
        pools = {}
        for e, c in enumerate(labels):
            pools.setdefault(c, []).append(e)
        ev = {}
        for _ in range(rng.randint(2, 4 * n)):
            s = rng.randrange(1, P)
            if kind == 0:
                b0 = rng.randrange(n); mem = pools[labels[b0]]; a = rng.randrange(n)
                o = f(len(mem), s)
                b = sorted(mem, key=lambda z: (z - a) % n)[o]
                y = (b - a) % n
            else:
                b, y = rng.randrange(n), rng.randrange(n)
            ev.setdefault(b, []).append((y, s))
        for e, vis in ev.items():
            q = quick(vis)
            anyok = False
            for m in range(2, n + 1):
                a1 = single_ok_n(vis, m, f, n)
                a2 = brute(e, vis, m, f, n)
                stats["single_decisions"] += 1
                stats["mismatch"] += (a1 != a2)
                anyok |= a2
            stats["quick_forced"] += q
            stats["quick_unsound"] += (q and anyok)
            if kind == 0:
                assert single_ok_n(vis, len(pools[labels[e]]), f, n)   # true size always feasible
        stats["cases"] += 1
assert stats["mismatch"] == 0 and stats["quick_unsound"] == 0, stats
print(stats)
json.dump(stats, open(os.path.join(os.environ.get("W764_OUT", "."), "controls_tiny.json"), "w"), indent=1)
