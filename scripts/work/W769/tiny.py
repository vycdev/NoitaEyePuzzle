"""W769 tiny exhaustive check: closure + search vs brute force over all T (balanced) and all sigma_t, on 4- and 7-rank
books (1 or 2 letters with three tags plus a spare), 3 panels, lags j = 1, 2. Legal plants and random packets."""
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w769lib as v  # noqa: E402

PERMS = v.w.PERMS


def brute(ys, j, n):
    """Exists T (counts m,m,m+1) and sigma_t with F well defined (F(A) = sigma_t^-1(T(a)) consistent)?"""
    m = (n - 1) // 3
    clocks = [ev for _t, ev in v.events(ys, j)]
    found = [False]

    def colourings():
        import itertools
        for T in itertools.product(range(3), repeat=n):
            if sorted(T.count(c) for c in range(3)) == [m, m, m + 1]:
                yield T

    for T in colourings():
        def dfs(k, F):
            if k == len(clocks):
                return True
            for s in PERMS:
                inv = [0, 0, 0]
                for i, x in enumerate(s):
                    inv[x] = i
                F2 = dict(F)
                ok = True
                for _p, a, A in clocks[k]:
                    f = inv[T[a]]
                    if F2.get(A, f) != f:
                        ok = False
                        break
                    F2[A] = f
                if ok and dfs(k + 1, F2):
                    return True
            return False
        if dfs(0, {}):
            return True
    return False


def tiny_plant(rng, n, j, L=6, P=3):
    m = (n - 1) // 3
    perm = list(range(n))
    rng.shuffle(perm)
    book = {(l, u): perm[3 * l + u] for l in range(m) for u in range(3)}
    spl, spu = rng.randrange(m), rng.randrange(3)
    H = [[rng.randrange(3) for _ in range(m)] for _ in range(m)]
    sig = [list(rng.choice(PERMS)) for _ in range(L)]
    xs = [[rng.randrange(m) for _ in range(L)] for _ in range(P)]
    if rng.random() < 0.5:  # shared opening of 3 letters in panels 0,1 (forced equalities)
        xs[1][:3] = xs[0][:3]
    ys = []
    for x in xs:
        y = []
        for t, l in enumerate(x):
            h = H[x[t - j]][x[t - j - 1]] if t >= j + 1 else 0
            u = sig[t][h]
            r = book[(l, u)]
            if (l, u) == (spl, spu) and rng.random() < 0.5:
                r = perm[n - 1]
            y.append(r)
        ys.append(y)
    return ys


def main():
    rng = random.Random(7690)
    rows = []
    t0 = time.time()
    agree = 0
    for n, L, P in ((4, 6, 3), (7, 6, 3), (4, 9, 4), (7, 8, 4)):
        v.setn(n)
        for j in (1, 2):
            for kind in ("plant", "random"):
                for _ in range(30):
                    if kind == "plant":
                        ys = tiny_plant(rng, n, j, L, P)
                    else:
                        ys = [[rng.randrange(n) for _ in range(L)] for _ in range(P)]
                        if rng.random() < 0.5:
                            ys[1][:3] = ys[0][:3]
                    b = brute(ys, j, n)
                    r = v.decide(ys, j, cap=10**6)
                    s = r["status"] == "FEASIBLE"
                    wok = None
                    if r.get("_witness"):
                        wok = v.check_witness(ys, j, *r["_witness"])
                    if r["how"] == "closure":
                        okc, _big = v.check_chain(ys, j, r["_steps"])
                        assert okc
                    rows.append({"n": n, "L": L, "P": P, "j": j, "kind": kind, "brute": b, "solver": r["status"], "how": r["how"],
                                 "witness_ok": wok})
                    agree += (b == s) and r["status"] != "UNKNOWN" and (wok is not False)
                    if b != s:
                        print("DISAGREE", n, j, kind, ys, b, r)
    v.setn(82)
    out = {"cases": len(rows), "agree": agree,
           "feasible": sum(r["brute"] for r in rows),
           "plants_feasible": sum(r["brute"] for r in rows if r["kind"] == "plant"),
           "closure_excluded": sum(r["how"] == "closure" for r in rows),
           "search_excluded": sum(r["how"] == "search" and r["solver"] == "EXCLUDED" for r in rows),
           "seconds": round(time.time() - t0, 1), "rows": rows}
    print({k: x for k, x in out.items() if k != "rows"})
    json.dump(out, open(os.path.join(os.environ.get("W769_OUT", "out"), "tiny.json"), "w"))


if __name__ == "__main__":
    main()
