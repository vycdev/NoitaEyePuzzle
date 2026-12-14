"""W773 POST HOC (written after the fixed decision): near-class swap decks at other activity rates.
NC50 was the only family compatible under the copy premise and failed only S2 (too many same-clock coincidences).
Same plants, statistics and joint rule; activity rate pact in {0.25, 0.75, 1.0}. Not part of the decision.
Usage: python -I posthoc.py <gen>"""
import json
import os
import random
import sys
import time
from multiprocessing import Pool
from operator import itemgetter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PACTS = (0.25, 0.75, 1.0)


def nc_key(A, rng, pact):
    """verbatim logic of w767lib.make_key NC50/NC100 with a free activity rate."""
    NC = 83
    R = rng.sample(range(NC), A)
    Rset = set(R)
    comp = [p for p in range(NC) if p not in Rset]
    imgR = rng.sample(comp, A)
    used = set(imgR)
    rest_img = [p for p in range(NC) if p not in used]
    rng.shuffle(rest_img)
    S = [None] * NC
    for r, v in zip(R, imgR):
        S[r] = v
    for p, v in zip(comp, rest_img):
        S[p] = v
    U = []
    for a in range(A):
        on = rng.random() < pact
        while True:
            T = list(range(NC))
            if on:
                i, j = rng.sample(range(NC), 2)
                T[i], T[j] = T[j], T[i]
            Ua = [S[T[p]] for p in range(NC)]
            if all(Ua[r] != R[a] for r in R):
                break
        U.append(Ua)
    return {"slots": R, "U": [itemgetter(*u) for u in U]}


def cell(arg):
    version, pact, lang, n, gen = arg
    import w773lib as L
    rng = random.Random(f"773post/{version}/{pact}/{lang}")
    K = len(L.TEXT[lang][1])
    recs = []
    t0 = time.time()
    while len(recs) < n:
        texts, ks, _ = L.plaintext(rng, lang, version)
        key = nc_key(K, rng, pact)
        rows = []
        for tx in texts:
            g, _S = L.W7.encode("NC50", key, tx, list(L.D), L.D, None)
            assert not L.W7.has_double(g)
            rows.append([-1] + g)
        st = L.stats(rows)
        st["X"] = [-1 if x is None else x for x in st["X"]]
        recs.append(st)
    out = dict(cols={k: [r[k] for r in recs] for k in ("X", "S2", "S3", "S4", "S5", "S6", "lit")}, n=n,
               impossible=0, key_redraws=0, seconds=round(time.time() - t0, 1))
    name = "NC%d" % round(pact * 100)
    json.dump(out, open(os.path.join(gen, f"post_{version}_{name}_{lang}.json"), "w"))
    return version, name, lang, out["seconds"]


if __name__ == "__main__":
    gen = sys.argv[1]
    tasks = [(v, p, l, 1000, gen) for v in ("P", "N") for p in PACTS for l in ("EN", "FI")]
    with Pool(2) as pool:
        for r in pool.imap_unordered(cell, tasks):
            print(*r, flush=True)
    import analyze as A
    E = json.load(open(os.path.join(gen, "eyes.json")))["eyes"]
    res = {}
    for v in ("P", "N"):
        for p in PACTS:
            name = "NC%d" % round(p * 100)
            per = {}
            for l in ("EN", "FI"):
                d = json.load(open(os.path.join(gen, f"post_{v}_{name}_{l}.json")))
                R = A.Ref(d["cols"], A.STATS[v])
                vec = R.vector(E)
                jp, X2 = R.joint(vec)
                s2 = R.sorted["S2"]
                per[l] = dict(joint_p=jp, X2=X2, stat_p=dict(zip(R.names, R.pvals(vec))),
                              S2_range=[s2[25], s2[500], s2[974]], S6_range=[R.sorted["S6"][25], R.sorted["S6"][974]])
            res[f"{v}/{name}"] = dict(p=max(per[l]["joint_p"] for l in per), per=per)
            print(v, name, "p=%.3g" % res[f"{v}/{name}"]["p"],
                  {l: ({s: round(q, 3) for s, q in per[l]["stat_p"].items()}, per[l]["S2_range"]) for l in per})
    json.dump(res, open(os.path.join(gen, "posthoc_nc.json"), "w"), indent=1)
