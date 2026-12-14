"""W720 Part C: direct rejoin tests for the general letter-addressed deletion family F.

C1: deletion-index check at the five aligned body rejoins (D, D9, 199 control decks).
C2: shifted identical glyph runs (length >= 3) on the eyes vs Kalevala plants under clock-free F.
"""
import json
import os
import random
import sys
import time
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from w720lib import ALPHA, C0, PANELS, Setting, book, control_decks, decks, encode, load_wires

OUT = sys.argv[2] if len(sys.argv) > 2 else "out"
REJOINS = (("E1", "W1", 29), ("E1", "W1", 37), ("E4", "E5", 25), ("E4", "E5", 29), ("E4", "E5", 38))


def aligned_rejoins(wires, minrun=2, minstart=3):
    out = []
    for a in range(9):
        for b in range(a + 1, 9):
            L = min(len(wires[a]), len(wires[b]))
            t = minstart
            while t < L:
                if wires[a][t] == wires[b][t] and wires[a][t - 1] != wires[b][t - 1]:
                    k = 0
                    while t + k < L and wires[a][t + k] == wires[b][t + k]:
                        k += 1
                    if k >= minrun:
                        out.append((PANELS[a], PANELS[b], t, k))
                    t += k
                else:
                    t += 1
    return out


def c1_checks(B, wires):
    pos = {c: k for k, c in enumerate(B)}
    res = []
    for pa, pb, t in REJOINS:
        wa, wb = wires[PANELS.index(pa)], wires[PANELS.index(pb)]
        g1, g2, h = wa[t - 1], wb[t - 1], wa[t]
        assert wb[t] == h and g1 != g2
        ia = pos[h] - (pos[g1] < pos[h])
        ib = pos[h] - (pos[g2] < pos[h])
        res.append({"pair": f"{pa}/{pb}", "c": t, "g1": g1, "g2": g2, "h": h, "pos": [pos[g1], pos[g2], pos[h]],
                    "index": [ia, ib], "pass": ia == ib})
    return res


def shifted_runs(wires, minlen=3):
    """maximal identical runs of length >= minlen at unequal positions (payload positions >= 1)."""
    runs = []
    n = len(wires)
    for a in range(n):
        for b in range(a, n):
            wa, wb = wires[a], wires[b]
            for u in range(1, len(wa)):
                for v in range(1, len(wb)):
                    if a == b and v <= u:
                        continue
                    if a != b and u == v:
                        continue
                    if wa[u] != wb[v]:
                        continue
                    if u > 1 and v > 1 and wa[u - 1] == wb[v - 1]:
                        continue
                    k = 0
                    while u + k < len(wa) and v + k < len(wb) and wa[u + k] == wb[v + k]:
                        k += 1
                    if k >= minlen:
                        runs.append((a, u, b, v, k))
    return runs


def shifted_runs_fast(wires, minlen=3):
    """same statistic via hashing of minlen-grams (count of maximal runs)."""
    idx = {}
    for a, w in enumerate(wires):
        for u in range(1, len(w) - minlen + 1):
            idx.setdefault(tuple(w[u:u + minlen]), []).append((a, u))
    cnt = 0
    for occ in idx.values():
        if len(occ) < 2:
            continue
        for i in range(len(occ)):
            for j in range(i + 1, len(occ)):
                (a, u), (b, v) = occ[i], occ[j]
                if a != b and u == v:
                    continue
                wa, wb = wires[a], wires[b]
                if u > 1 and v > 1 and wa[u - 1] == wb[v - 1]:
                    continue  # not maximal at its start
                cnt += 1
    return cnt


def letter_repeats(texts, n=4):
    """number of repeated letter n-gram occurrences at unequal positions (descriptive)."""
    c = Counter()
    for t in texts:
        for k in range(len(t) - n + 1):
            c[t[k:k + n]] += 1
    return sum(v * (v - 1) // 2 for v in c.values())


def plant_packet(rng, lang, table_kind, lengths):
    bk = book(lang)
    a = ALPHA[lang]
    A = len(a)
    B = decks()["D"]
    texts = []
    for L in lengths:
        o = rng.randrange(0, len(bk) - L)
        texts.append(bk[o:o + L - 1])
    if table_kind == "random":
        T = {p: rng.sample(range(82), A) for p in list(range(A)) + ["S"]}
        wires = []
        for k, txt in enumerate(texts):
            prev, row, out = B[0], "S", [C0[k]]
            for ch in txt:
                x = a.index(ch)
                Lst = [c for c in B if c != prev]
                g = Lst[T[row][x]]
                out.append(g)
                prev, row = g, x
            wires.append(out)
    else:
        st = Setting(1, "row", lang, "NOITA", "id", 1)
        wires = [[C0[k]] + encode(st, txt) for k, txt in enumerate(texts)]
    assert all(x != y for w in wires for x, y in zip(w[1:], w[2:]))
    return wires, texts


def plant_periodic(rng, lang, m, lengths):
    bk = book(lang)
    a = ALPHA[lang]
    A = len(a)
    B = decks()["D"]
    pos = {c: k for k, c in enumerate(B)}
    T = [{p: rng.sample(range(82), A) for p in list(range(A)) + ["S"]} for _ in range(m)]
    wires = []
    for k, L in enumerate(lengths):
        o = rng.randrange(0, len(bk) - L)
        txt = bk[o:o + L - 1]
        prev, row, out = B[0], "S", [C0[k]]
        for t, ch in enumerate(txt):
            x = a.index(ch)
            i = T[t % m][row][x]
            g = B[i] if i < pos[prev] else B[i + 1]
            out.append(g)
            prev, row = g, x
        wires.append(out)
    return wires


def runs_mod(wires, m, minlen=3):
    """maximal identical runs (>= minlen) at unequal positions with congruent payload clocks mod m."""
    idx = {}
    for a, w in enumerate(wires):
        for u in range(1, len(w) - minlen + 1):
            idx.setdefault(tuple(w[u:u + minlen]), []).append((a, u))
    cnt = 0
    for occ in idx.values():
        for i in range(len(occ)):
            for j in range(i + 1, len(occ)):
                (a, u), (b, v) = occ[i], occ[j]
                if (a != b and u == v) or (u - v) % m:
                    continue
                if u > 1 and v > 1 and wires[a][u - 1] == wires[b][v - 1]:
                    continue
                cnt += 1
    return cnt


def main():
    mode = sys.argv[1]
    t0 = time.time()
    wires = load_wires()
    if mode == "c1":
        found = aligned_rejoins(wires)
        assert [(p, q, t) for p, q, t, k in found] == list(REJOINS), found
        r = {"rejoins": found}
        for name in ("D9", "D"):
            ch = c1_checks(decks()[name], wires)
            r[name] = ch
            r[name + "_passes"] = sum(x["pass"] for x in ch)
        ctrl = []
        for rep in control_decks():
            ctrl.append([sum(x["pass"] for x in c1_checks(rep[nm], wires)) for nm in ("D9", "D")])
        r["control_passes_D9"] = dict(sorted(Counter(c[0] for c in ctrl).items()))
        r["control_passes_D"] = dict(sorted(Counter(c[1] for c in ctrl).items()))
        print(json.dumps({k: v for k, v in r.items()}, default=int))
    elif mode == "c2":
        lengths = [len(w) for w in wires]
        eye = shifted_runs(wires)
        assert len(eye) == shifted_runs_fast(wires)
        eye2 = shifted_runs(wires, 2)
        r = {"eye_runs3": len(eye), "eye_runs3_list": eye, "eye_runs2": len(eye2)}
        rng = random.Random(720)
        for lang in ("EN27", "FI30"):
            for kind, nrep in (("random", 200), ("literal", 50)):
                stats, stats2, lrep = [], [], []
                for rep in range(nrep):
                    w, texts = plant_packet(rng, lang, kind, lengths)
                    s = shifted_runs_fast(w)
                    if rep < 5:
                        assert s == len(shifted_runs(w))
                    stats.append(s)
                    stats2.append(shifted_runs_fast(w, 2))
                    lrep.append(letter_repeats(texts, 4))
                zero = sum(1 for s in stats if s <= len(eye))
                r[f"{lang}_{kind}"] = {"n": nrep, "runs3_min": min(stats), "runs3_median": sorted(stats)[nrep // 2],
                                       "runs3_max": max(stats), "plants_le_eye": zero,
                                       "p": (1 + zero) / (1 + nrep),
                                       "runs2_median": sorted(stats2)[nrep // 2],
                                       "letter4_repeat_pairs_median": sorted(lrep)[nrep // 2],
                                       "hist": dict(sorted(Counter(stats).items()))}
        print(json.dumps({k: v for k, v in r.items() if k != "eye_runs3_list"}, default=int))
    elif mode == "d":
        lengths = [len(w) for w in wires]
        ms = list(range(2, 41)) + list(range(45, 141, 5))
        rng = random.Random(7201)
        r = {"eye_S": {m: runs_mod(wires, m) for m in ms}, "rows": {}}
        # check runs_mod at m=1 equals the C2 statistic on a plant
        wtest = plant_periodic(rng, "EN27", 1, lengths)
        assert runs_mod(wtest, 1) == shifted_runs_fast(wtest)
        wtest = plant_periodic(rng, "FI30", 7, lengths)
        brute = sum(1 for (a, u, b, v, k) in shifted_runs(wtest) if (u - v) % 7 == 0)
        assert runs_mod(wtest, 7) == brute
        for m in ms:
            row = {}
            for lang in ("EN27", "FI30"):
                st = [runs_mod(plant_periodic(rng, lang, m, lengths), m) for _ in range(200)]
                z = sum(1 for v in st if v == 0)
                row[lang] = {"median": sorted(st)[100], "min": min(st), "zeros": z, "p": (1 + z) / 201}
            row["excluded"] = all(row[l]["p"] <= .01 for l in ("EN27", "FI30"))
            r["rows"][m] = row
            print(m, row, flush=True)
        M = 0
        for m in ms:
            if r["rows"][m]["excluded"]:
                M = m
            else:
                break
        r["largest_M_all_excluded"] = M
        print("M", M)
    else:
        raise SystemExit(mode)
    r["seconds"] = round(time.time() - t0, 1)
    json.dump(r, open(f"{OUT}/partC_{mode}.json", "w", encoding="utf-8"), ensure_ascii=False, default=int)
    print("seconds", r["seconds"])


if __name__ == "__main__":
    main()
