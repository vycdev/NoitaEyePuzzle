"""W769 supplement S: W765's same-clock equal-SD-rank count (K_rank on W765's 'other' cells) for G_j plants.
Plants: W765's plant_letters (eye opening tree and copy runs reproduced), EN27 and FI27 (FI30 with Q, X, Z mapped to
space), encrypted by G_j (random book, random H on letter pairs, random sigma_t, spare by a shared per-clock bit),
read through SD on D9 / D, frame c1. Compared with the eyes' published counts (W765: 51 for D9, 56 for D).
Seed 7694. 100 packets per language x j x deck."""
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("W765_DATA", os.path.join(HERE, "w765data"))
sys.path.insert(0, os.path.join(HERE, "w765") if os.path.isdir(os.path.join(HERE, "w765")) else os.path.join(HERE, "..", "W765"))
import w769lib as v  # noqa: E402
import w765lib as L  # noqa: E402

OUT = os.environ.get("W769_OUT", "out")
NP = int(os.environ.get("W769_NSUPP", "100"))
FI30 = L.ALPHA["FI30"]
FI27 = v.w.ALPHAS["FI"]
MAPFI = [FI27.index(ch) if ch in FI27 else FI27.index(" ") for ch in FI30]


def encode_packet(rng, lang, j, B, eyes):
    panels = L.plant_letters(rng, "EN27" if lang == "EN" else "FI30", eyes, 1)
    T = max(len(m) for m in eyes)
    perm = list(range(82))
    rng.shuffle(perm)
    book = {(l, u): perm[3 * l + u] for l in range(27) for u in range(3)}
    spl, spu = rng.randrange(27), rng.randrange(3)
    e = [rng.random() < 0.5 for _ in range(T)]
    H = [[rng.randrange(3) for _ in range(27)] for _ in range(27)]
    sig = [list(rng.choice(v.w.PERMS)) for _ in range(T)]
    out = []
    for p, m in enumerate(eyes):
        x = [panels[p][c][0] for c in range(1, len(m))]
        if lang == "FI":
            x = [MAPFI[a] for a in x]
        ys = []
        for t, l in enumerate(x):
            h = H[x[t - j]][x[t - j - 1]] if t >= j + 1 else 0
            u = sig[t][h]
            ys.append(perm[81] if (l, u) == (spl, spu) and e[t] else book[(l, u)])
        out.append(v.W.enc_sd(B, ys, 1, [m[0]]))
    return out


def main():
    t0 = time.time()
    eyes = L.load_eyes()
    decks = L.decks()
    rng = random.Random(7694)
    eye_k = {}
    for dn, B in decks.items():
        res, _R = L.stats_one(B, eyes, 1)
        eye_k[dn] = res["other"]["K_rank"]
    assert eye_k == {"D9": 51, "D": 56}, eye_k   # W765's published values
    bands = {}
    for dn, B in decks.items():
        for lang in ("EN", "FI"):
            for j in v.JS:
                ks = []
                for _ in range(NP):
                    msgs = encode_packet(rng, lang, j, B, eyes)
                    assert all(a != b for mm in msgs for a, b in zip(mm[1:], mm[2:]))
                    res, _R = L.stats_one(B, msgs, 1, check_explicit=False)
                    ks.append(res["other"]["K_rank"])
                ks.sort()
                n = len(ks)
                bands["%s/%s/j%d" % (dn, lang, j)] = {"p5": ks[int(0.05 * n)], "median": ks[n // 2],
                                                      "p95": ks[int(0.95 * n) - 1], "min": ks[0],
                                                      "share_le_eye": sum(k <= eye_k[dn] for k in ks) / n}
                print(dn, lang, j, bands["%s/%s/j%d" % (dn, lang, j)], round(time.time() - t0, 1), flush=True)
    json.dump({"eye_K_rank_other": eye_k, "packets_per_band": NP, "bands": bands,
               "seconds": round(time.time() - t0, 1)}, open(os.path.join(OUT, "supp.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
