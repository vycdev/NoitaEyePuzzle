"""W772 POST-HOC (written after the LEAD result; descriptive only, no decision). For the reader-free LEAD arms (H1, Hb3,
tables into 83 glyphs), count R2 = other cells (p, q, c) with equal glyphs at c AND c+1 ((p, q, c+1) also an other
cell), and the number of distinct coincidence events (equal-glyph classes at one clock). Eyes vs N3 (999 packets)
vs plants (500 per language and arm, frame c3). Usage: python -I posthoc.py"""
import json
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w772lib as X  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
OSET = set(X.OTHER)
NEXT = np.array([(p, q, c + 1) in OSET for p, q, c in X.OTHER])


def stats(G):
    eq = G[X.OP, X.OC] == G[X.OQ, X.OC]
    eqn = np.zeros_like(eq)
    idx = {o: i for i, o in enumerate(X.OTHER)}
    for i, (p, q, c) in enumerate(X.OTHER):
        if NEXT[i]:
            eqn[i] = eq[idx[(p, q, c + 1)]]
    ev = set()
    for i in np.nonzero(eq)[0]:
        p, q, c = X.OTHER[i]
        ev.add((c, int(G[p, c])))
    return {"K": int(eq.sum()), "R2": int((eq & eqn).sum()), "events": len(ev)}


def arr(msgs):
    G = np.full((9, X.CMAX), -1, dtype=np.int64)
    for p in range(9):
        G[p, :len(msgs[p])] = msgs[p]
    return G


res = {"eye": stats(arr(X.EYES))}
rng = random.Random(77201)
n3 = [stats(arr(X.n3_packet(rng))) for _ in range(999)]
res["N3"] = {k: X.pct([d[k] for d in n3], (1, 5, 50, 95, 99)) for k in ("K", "R2", "events")}
res["N3_p_ge_eye"] = {k: (1 + sum(d[k] >= res["eye"][k] for d in n3)) / 1000 for k in ("K", "R2", "events")}
for arm in ("H1", ("Hb", 3)):
    for lang in X.LANGS:
        A = len(X.L.ALPHA[lang])
        rng = random.Random("W772/posthoc/%s/%s" % (arm, lang))
        out = []
        for _ in range(500):
            Xl = X.letters(rng, lang, 3)
            H, _ = X.hist_letters(Xl, 3, arm, rng, A)
            Y = X.random_tables_y(rng, Xl, H, 3, A, nr=83)
            out.append(stats(Y))
        key = "%s/%s" % (arm if isinstance(arm, str) else "Hb3", lang)
        res[key] = {k: X.pct([d[k] for d in out], (1, 5, 50, 95, 99)) for k in ("K", "R2", "events")}
        res[key + "_p_le_eye"] = {k: (1 + sum(d[k] <= res["eye"][k] for d in out)) / 501 for k in ("K", "R2", "events")}
json.dump(res, open(os.path.join(OUT, "posthoc.json"), "w"), indent=1)
print(json.dumps(res, indent=0))
