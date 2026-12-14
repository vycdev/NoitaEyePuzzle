"""W769 supplement S-M: W765's same-clock equal-rank count for the W701 machine readers (M F2/F3 x U0/U1, D9/D).
Under M the trace rank is the cipher's rank y itself, so a G_j plant's M ranks are its planted ys (deck-independent);
plant bands depend only on the frame start (F2: c3, F3: c1). Eye counts recomputed with W721's y_machine on W765's
'other' cells (c >= frame start). Null: 199 head-permuted decks (D[0:74] permuted, [74:83] fixed; Random(7695))
and 99 relabelled packets (Random(7696)). Plants: 100 per language x j x start, seed 7697."""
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
import supp as S  # noqa: E402

OUT = os.environ.get("W769_OUT", "out")
NP = int(os.environ.get("W769_NSUPP", "100"))
FRAMES = ("F2U0", "F2U1", "F3U0", "F3U1")


def krank(R, cl, st):
    k = n = 0
    for p, q, c, win in cl:
        if win or c < st or c - st >= len(R[p]) or c - st >= len(R[q]):
            continue
        n += 1
        k += R[p][c - st] == R[q][c - st]
    return k, n


def m_ranks(B, msgs, frame):
    out = []
    for m in msgs:
        ys, f = v.W.y_machine(B, m, frame)
        if f is not None:
            return None
        out.append(ys)
    return out


def plant_ys(rng, lang, j, eyes, st):
    panels = L.plant_letters(rng, "EN27" if lang == "EN" else "FI30", eyes, st)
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
        x = [panels[p][c][0] for c in range(st, len(m))]
        if lang == "FI":
            x = [S.MAPFI[a] for a in x]
        ys = []
        for t, l in enumerate(x):
            h = H[x[t - j]][x[t - j - 1]] if t >= j + 1 else 0
            u = sig[t][h]
            ys.append(perm[81] if (l, u) == (spl, spu) and e[t] else book[(l, u)])
        out.append(ys)
    return out


def main():
    t0 = time.time()
    eyes = L.load_eyes()
    decks = L.decks()
    cl = L.cells(eyes)
    res = {"eye": {}, "null_head": {}, "null_relab": {}, "plants": {}}
    for dn, B in decks.items():
        for fr in FRAMES:
            st = 3 if fr.startswith("F2") else 1
            R = m_ranks(B, eyes, fr)
            res["eye"]["%s/%s" % (dn, fr)] = None if R is None else krank(R, cl, st)[0]
    rng = random.Random(7695)
    heads = []
    for _ in range(199):
        h = list(decks["D"][:74])
        rng.shuffle(h)
        heads.append(h + decks["D"][74:])
    for fr in FRAMES:
        st = 3 if fr.startswith("F2") else 1
        ks = [krank(R, cl, st)[0] for R in (m_ranks(B, eyes, fr) for B in heads) if R is not None]
        ks.sort()
        res["null_head"][fr] = {"n": len(ks), "mean": round(sum(ks) / len(ks), 2), "p2.5": ks[int(.025 * len(ks))],
                                "p97.5": ks[int(.975 * len(ks)) - 1]}
    rng = random.Random(7696)
    rel = [v.relabelled_packet(rng, eyes) for _ in range(99)]
    for dn, B in decks.items():
        for fr in FRAMES:
            st = 3 if fr.startswith("F2") else 1
            ks = [krank(R, cl, st)[0] for R in (m_ranks(B, pk, fr) for pk in rel) if R is not None]
            ks.sort()
            res["null_relab"]["%s/%s" % (dn, fr)] = {"n": len(ks), "mean": round(sum(ks) / len(ks), 2),
                                                     "p2.5": ks[int(.025 * len(ks))], "p97.5": ks[int(.975 * len(ks)) - 1]}
    print(json.dumps({k: res[k] for k in ("eye", "null_head", "null_relab")}), flush=True)
    rng = random.Random(7697)
    for st in (1, 3):
        for lang in ("EN", "FI"):
            for j in v.JS:
                ks = sorted(krank(plant_ys(rng, lang, j, eyes, st), cl, st)[0] for _ in range(NP))
                n = len(ks)
                res["plants"]["start%d/%s/j%d" % (st, lang, j)] = {"p5": ks[int(.05 * n)], "median": ks[n // 2],
                                                                    "p95": ks[int(.95 * n) - 1], "min": ks[0]}
                print(st, lang, j, res["plants"]["start%d/%s/j%d" % (st, lang, j)], round(time.time() - t0, 1), flush=True)
    res["seconds"] = round(time.time() - t0, 1)
    json.dump(res, open(os.path.join(OUT, "supp_m.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
