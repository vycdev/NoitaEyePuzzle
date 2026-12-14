"""Stage-1 scanner self-tests on synthetic (non-eye) event sets: small prime cycles exhaustively, real-p windows."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, random, time
import scanrun as S

rng = random.Random(76400)
def rand_cons(T, nent=82, per=12):
    cons = {}
    for e in range(nent):
        k = rng.randint(1, 2 * per)
        cons[e] = sorted({(rng.randrange(82), rng.randrange(T)) for _ in range(k)})
    return cons
out = {"small_prime": [], "real_window": []}
for p in (8191, 65537, 1000003):
    g = S.primitive_root(p)
    T = 137
    cons = rand_cons(T)
    res = {}
    for d in (0, 1):
        res[d] = S.run(cons, T, direction=d, k0=0, k1=p - 1, thr=83, chunk=1024, p=p, g=g)
    assert res[0]["hist"] == res[1]["hist"] and res[0]["kept"] == res[1]["kept"]
    assert len(res[0]["kept"]) == p - 1
    # scalar on every phase (8191) or a sample (larger)
    ks = range(p - 1) if p < 10000 else rng.sample(range(p - 1), 3000) + list(range(0, 2048)) + list(range(p - 2049, p - 1))
    bad = 0
    for k in ks:
        kk, sig, c = res[0]["kept"][k]
        assert kk == k and sig == pow(g, k, p)
        bad += (S.scalar_fq(cons, sig, p, g, T) != c)
    assert bad == 0, bad
    out["small_prime"].append({"p": p, "g": g, "phases": p - 1, "scalar_checked": len(ks), "mismatch": bad,
                               "hist_equal_fwd_rev": True})
    print("prime", p, "ok", len(ks))
# real p windows with small chunks (many seams), including the orbit end
for (k0, n) in ((rng.randrange(S.P - 70000), 65536), (S.P - 1 - 9000, 9000), (0, 9000)):
    T = 137
    cons = rand_cons(T)
    r0 = S.run(cons, T, 0, k0, k0 + n, 83, 4096)
    r1 = S.run(cons, T, 1, k0, k0 + n, 83, 4096)
    assert r0["hist"] == r1["hist"] and r0["kept"] == r1["kept"] and len(r0["kept"]) == n
    ks = rng.sample(range(n), 1500) + list(range(0, 200)) + list(range(n - 200, n)) + [i for i in range(n) if i % 4096 in (0, 4095)]
    bad = 0
    for i in ks:
        kk, sig, c = r0["kept"][i]
        assert kk == k0 + i and sig == pow(S.G, kk, S.P)
        bad += (S.scalar_fq(cons, sig, T=T) != c)
    assert bad == 0
    out["real_window"].append({"k0": k0, "n": n, "chunk": 4096, "scalar_checked": len(ks), "mismatch": bad})
    print("window", k0, n, "ok")
json.dump(out, open(os.path.join(os.environ.get("W764_OUT", "."), "scantest.json"), "w"), indent=1)
print("ALL OK")
