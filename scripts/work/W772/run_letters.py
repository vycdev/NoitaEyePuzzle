"""W772: letter-only arms d0, H1, Hb(1..4): F (forced floor) and K (random table, 82 ranks; K83 for reader-free)
per language x frame start. N plants each (default 1000). Usage: python -I run_letters.py [N]"""
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w772lib as X  # noqa: E402

N = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
ARMS = ["d0", "H1", ("Hb", 1), ("Hb", 2), ("Hb", 3), ("Hb", 4)]


def name(arm):
    return arm if isinstance(arm, str) else "Hb%d" % arm[1]


t0 = time.time()
res = {"N": N, "bands": {}}
for arm in ARMS:
    for lang in X.LANGS:
        A = len(X.L.ALPHA[lang])
        for start in (1, 3):
            rng = random.Random("W772/%s/%s/s%d" % (name(arm), lang, start))
            F, K, K83, eqx = [], [], [], []
            for _ in range(N):
                Xl = X.letters(rng, lang, start)
                H, _ = X.hist_letters(Xl, start, arm, rng, A)
                F.append(X.count_eq2(Xl, H))
                eqx.append(X.count_eq(Xl))
                Y = X.random_tables_y(rng, Xl, H, start, A)
                K.append(X.count_eq(Y))
                Y83 = X.random_tables_y(rng, Xl, H, start, A, nr=83)
                K83.append(X.count_eq(Y83))
            key = "%s/%s/s%d" % (name(arm), lang, start)
            res["bands"][key] = {"F": X.pct(F), "K": X.pct(K), "K83": X.pct(K83), "equal_letters": X.pct(eqx)}
            print(key, res["bands"][key]["F"], res["bands"][key]["K"]["5"], round(time.time() - t0, 1), flush=True)
res["rejected_trees"] = X.letters.rejected
res["seconds"] = round(time.time() - t0, 1)
json.dump(res, open(os.path.join(OUT, "letters.json"), "w"), indent=1)
