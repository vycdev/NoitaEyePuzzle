"""W769 fork length on planted text (batch 47 header): Kalevala, 20 letters shared burn-in, edit of k = 1..4 letters
at offset 20 (each replaced by a different random letter), 60 shared letters after; 2,000 trials per cell.
Cipher G_j per trial: random book (82 ranks, 27 letters x 3 tags + spare; spare use decided by a shared per-clock bit),
random H on letter pairs, random sigma_t; ranks read through SD on D, frame c1 (head = [50]). Seed 7693."""
import json
import os
import random
import statistics
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w769lib as v  # noqa: E402

w = v.w
OUT = os.environ.get("W769_OUT", "out")
NTR = int(os.environ.get("W769_NTR", "2000"))


def book_idx(lang):
    txt = open(w.BOOKS[lang], encoding="utf-8").read()
    a = w.ALPHAS[lang]
    return [a.index(ch) for ch in w.normalize(txt, a)]


def trial(rng, bk, k, j, B, burn=20, cont=60):
    L = burn + k + cont
    s0 = rng.randrange(0, len(bk) - L)
    la = bk[s0:s0 + L]
    lb = list(la)
    for i in range(burn, burn + k):
        lb[i] = rng.choice([x for x in range(27) if x != la[i]])
    perm = list(range(82))
    rng.shuffle(perm)
    book = {(l, u): perm[3 * l + u] for l in range(27) for u in range(3)}
    spl, spu = rng.randrange(27), rng.randrange(3)
    e = [rng.random() < 0.5 for _ in range(L)]
    H = [[rng.randrange(3) for _ in range(27)] for _ in range(27)]
    sig = [list(rng.choice(w.PERMS)) for _ in range(L)]

    def enc(x):
        y = []
        for t, l in enumerate(x):
            h = H[x[t - j]][x[t - j - 1]] if t >= j + 1 else 0
            u = sig[t][h]
            y.append(perm[81] if (l, u) == (spl, spu) and e[t] else book[(l, u)])
        return y
    ga = w.W.enc_sd(B, enc(la), 1, [50])[1:]
    gb = w.W.enc_sd(B, enc(lb), 1, [50])[1:]
    assert ga[:burn] == gb[:burn] and ga[burn] != gb[burn]
    return {Q: v.x_q(ga, gb, Q) for Q in (3, 4, 13)}


def main():
    t0 = time.time()
    B = w.load_decks()["D"]
    rng = random.Random(7693)
    res = {}
    for lang in ("EN", "FI"):
        bk = book_idx(lang)
        for j in v.JS:
            for k in (1, 2, 3, 4):
                xs = {3: [], 4: [], 13: []}
                for _ in range(NTR):
                    r = trial(rng, bk, k, j, B)
                    for Q in xs:
                        xs[Q].append(r[Q])
                n = len(xs[4])
                res["%s/j%d/k%d" % (lang, j, k)] = {
                    "median_X4": statistics.median(xs[4]),
                    "share_X4_le4": round(sum(x <= 4 for x in xs[4]) / n, 4),
                    "share_X4_le_k": round(sum(x <= k for x in xs[4]) / n, 4),
                    "share_X4_censored": round(sum(x > 40 for x in xs[4]) / n, 4),
                    "share_X3_le1": round(sum(x <= 1 for x in xs[3]) / n, 4),
                    "share_X13_le4": round(sum(x <= 4 for x in xs[13]) / n, 4),
                    "max_X4_uncensored": max(x for x in xs[4] if x <= 40),
                }
            print(lang, j, round(time.time() - t0, 1), flush=True)
    json.dump({"trials_per_cell": NTR, "cells": res, "seconds": round(time.time() - t0, 1)},
              open(os.path.join(OUT, "fork.json"), "w"), indent=1)
    for key, r in res.items():
        print(key, r)


if __name__ == "__main__":
    main()
