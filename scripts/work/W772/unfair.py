"""W772 validity check: a deliberately unfair kappa found by local search to minimise one plant's F (SD D c1).
20 plants per c (10 EN27, 10 FI30); tables fixed per plant (deterministic per key); up to 1,500 re-encodings.
Usage: python -I unfair.py c,c,..."""
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w772lib as X  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
EVALS = 1500


class DetTables:
    def __init__(self, seed, A):
        self.seed, self.A, self.t = seed, A, {}

    def __call__(self, c, k):
        t = self.t.get((c, k))
        if t is None:
            t = self.t[(c, k)] = random.Random("%s/%d/%d" % (self.seed, c, k)).sample(range(82), self.A)
        return t


def run(c):
    B = X.DK["D"]
    out = []
    for lang in X.LANGS:
        A = len(X.L.ALPHA[lang])
        for i in range(10):
            seed = "W772/unfair/c%d/%s/%d" % (c, lang, i)
            rng = random.Random(seed)
            Xl = X.letters(rng, lang, 1)
            tabs = DetTables(seed, A)
            kap = X.kappa_random(rng, c)

            def score(kp):
                Y, Hk, _ = X.enc_G_sd(B, Xl, 1, kp, tabs)
                return X.count_eq2(Xl, Hk), X.count_eq(Y)

            f0, k0 = score(kap)
            fc, kc = f0, k0
            for _ in range(EVALS):
                g = rng.randrange(83)
                old = kap[g]
                if kap.count(old) == 1:
                    continue
                new = rng.randrange(c - 1)
                new = new if new < old else new + 1
                kap[g] = new
                f, k = score(kap)
                if f <= fc:
                    fc, kc = f, k
                else:
                    kap[g] = old
            sizes = sorted((kap.count(j) for j in range(c)), reverse=True)
            out.append({"lang": lang, "F0": f0, "K0": k0, "F": fc, "K": kc, "sizes": sizes})
            print(c, lang, i, f0, k0, "->", fc, kc, sizes, flush=True)
    return out


if __name__ == "__main__":
    cs = [int(v) for v in sys.argv[1].split(",")]
    t0 = time.time()
    res = {"evals": EVALS, "c": {}}
    for c in cs:
        res["c"][str(c)] = run(c)
    res["seconds"] = round(time.time() - t0, 1)
    json.dump(res, open(os.path.join(OUT, "unfair.json"), "w"), indent=1)
