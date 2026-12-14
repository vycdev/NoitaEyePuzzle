"""Tiny exhaustive checks: brute force over all T,H on 4- and 7-rank books vs both solvers + constructive triples."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import itertools, json, random, sys, time
import numpy as np
import w736lib as w

def brute(ys, d, n):
    cons = w.constraints(ys, d)
    allc = np.array(list(itertools.product(range(3), repeat=n)), dtype=np.int8)  # (3^n, n)
    ok = np.ones((len(allc), len(allc)), dtype=bool)  # [T, H]
    for a, b, a2, b2 in cons:
        eT = allc[:, a] == allc[:, b]
        eH = allc[:, a2] == allc[:, b2]
        ok &= (eT[:, None] == eH[None, :])
    idx = np.argwhere(ok)
    for ti, hi in idx:
        Tc, Hc = list(map(int, allc[ti])), list(map(int, allc[hi]))
        if w.grouping_ok(Tc, Hc, n) is not None:
            return True, (Tc, Hc)
    return False, None

def plant(rng, n, panels, length, d, legal=True):
    m = (n - 1) // 3
    perm = list(range(n)); rng.shuffle(perm)
    rk = {(l, u): perm[3 * l + u] for l in range(m) for u in range(3)}
    spl, spu = rng.randrange(m), rng.randrange(3)
    H = [rng.randrange(3) for _ in range(m)]
    sig = [list(rng.choice(w.PERMS)) for _ in range(length)]
    base = [rng.randrange(m) for _ in range(length)]
    ys = []
    for p in range(panels):
        xs = list(base)
        k = rng.randrange(length)  # shared prefix then random
        for t in range(k, length):
            xs[t] = rng.randrange(m)
        ln = length - rng.randrange(2)
        y = []
        for t in range(ln):
            h = H[xs[t - d]] if t >= d else rng.randrange(3)
            u = sig[t][h]
            r = rk[(xs[t], u)]
            if (xs[t], u) == (spl, spu) and rng.random() < 0.5:
                r = perm[n - 1]
            y.append(r)
        ys.append(y)
    if not legal:
        ys = [[rng.randrange(n) for _ in range(len(y))] for y in ys]
    return ys

def run():
    rng = random.Random(736)
    rows = []
    agree = 0
    t0 = time.time()
    for n in (4, 7):
        w.NRANK[0] = n
        for i in range(120):
            d = rng.choice([1, 2, 3])
            ys = plant(rng, n, rng.choice([2, 3, 4]), rng.choice([4, 6, 8]), d, legal=(i % 2 == 0))
            bf, wit = brute(ys, d, n)
            dec = w.decide(ys, d)
            sg = w.sigma_solver(ys, d, cap=300000)
            s1 = dec["status"] == "FEASIBLE"
            s2 = sg["status"] == "FEASIBLE"
            assert dec["status"] != "UNKNOWN"
            good = (bf == s1) and (sg["status"] == "UNKNOWN" or bf == s2)
            cons_ok = True
            if bf:
                cons_ok = w.build_cipher(ys, d, *wit)
                if s1:
                    cons_ok &= w.check_witness(ys, d, *dec["_witness"]) and w.build_cipher(ys, d, *dec["_witness"])
            if dec["status"] == "EXCLUDED" and dec["how"] == "closure":
                ok, big = w.check_chain(ys, d, dec["_steps"])
                cons_ok &= ok
            agree += good and cons_ok
            rows.append({"n": n, "d": d, "legal": i % 2 == 0, "brute": bf, "primary": dec["status"], "how": dec["how"],
                         "sigma": sg["status"], "constructed": cons_ok, "sigma_nodes": sg["nodes"]})
            if not (good and cons_ok):
                print("MISMATCH", n, d, bf, dec["status"], sg["status"], cons_ok, ys)
    w.NRANK[0] = 82
    summ = {"cases": len(rows), "agree": agree,
            "feasible": sum(r["brute"] for r in rows),
            "excluded_by_closure": sum(r["how"] == "closure" for r in rows),
            "legal_plants_feasible": sum(r["brute"] for r in rows if r["legal"]),
            "legal_plants": sum(r["legal"] for r in rows), "sigma_unknown": sum(r["sigma"] == "UNKNOWN" for r in rows), "seconds": round(time.time() - t0, 2)}
    print(summ)
    json.dump({"summary": summ, "rows": rows}, open(os.environ.get("W736_OUT", "out") + "/tiny.json", "w"))

if __name__ == "__main__":
    run()
