"""W766 eyes: sigma check on the six near-copy pairs, Null B, header packets, dealt-card subtest.

Usage: python -I eyes.py <srcdir> <out.json>
"""
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1]
OUT = sys.argv[2]
sys.path.insert(0, HERE)
import w766lib as L  # noqa: E402

NDRAW = 9999
PAIRS = [("E1", "W1"), ("E1", "E2"), ("W1", "E2"), ("E4", "E5"), ("E4", "W4"), ("W4", "E5")]
WIN = {("E1", "W1"): (29, 55), ("E4", "E5"): (25, 42)}
FORKBLOCK = {("E1", "W1"): (25, 28), ("E4", "E5"): (21, 24)}
DEALT_WIN = {("E1", "W1"): (25, 55), ("E4", "E5"): (21, 42)}
AFTER_WIN = {("E1", "W1"): (29, 55), ("E4", "E5"): (25, 42)}
STRAIN_CELL = {("E1", "W1"): 36, ("E4", "E5"): 28}
ALT_STRAIN_CELL = {("E1", "W1"): 54, ("E4", "E5"): 34}


def blocks(gP, gQ):
    n = min(len(gP), len(gQ))
    out = []
    c = 1
    while c < n:
        e = gP[c] == gQ[c]
        d = c
        while d + 1 < n and (gP[d + 1] == gQ[d + 1]) == e:
            d += 1
        out.append(("eq" if e else "ne", c, d))
        c = d + 1
    return out


def sigma_report(G, packets_note=""):
    rep = {}
    for p, q in PAIRS:
        gP, gQ = G[L.IDX[p]], G[L.IDX[q]]
        rows = []
        for a in L.starts(gP, gQ):
            r = L.sigma_extent(gP, gQ, a)
            li, lc = L.iso_extent(gP, gQ, a)
            assert li == r["L"] and lc == r["conflict"], (p, q, a, li, r["L"])
            rows.append(dict(start=a, L=r["L"], conflict=r["conflict"], kind=r["kind"], sub=r["sub"],
                             pair=r["pair"], prev=r["prev"]))
        rep[p + "/" + q] = rows
    return rep


def nullB_draw(gP, gQ, rng):
    n = min(len(gP), len(gQ))
    eq = [gP[c] == gQ[c] for c in range(n)]
    h = list(gQ[:n])
    for c in range(1, n):
        if eq[c]:
            continue
        ex = {gP[c], h[c - 1]}
        if c + 1 < n and eq[c + 1]:
            ex.add(gQ[c + 1])
        while True:
            v = rng.randrange(83)
            if v not in ex:
                break
        h[c] = v
    return gP[:n], h


def dealt_counts(G, cellsets):
    S9 = set(L.DEALT)
    nb = na = 0
    for (p, q), (lo, hi) in cellsets.items():
        gP, gQ = G[L.IDX[p]], G[L.IDX[q]]
        for c in range(lo, hi + 1):
            if gP[c] != gQ[c]:
                a, b = gP[c] in S9, gQ[c] in S9
                nb += a and b
                na += a or b
    return nb, na


def dealt_null(G, rng):
    """Redraw both glyphs in every unequal cell of DEALT_WIN, no doubles, unequal to each other."""
    S9 = set(L.DEALT)
    res = {}
    for name, cellset in (("all", DEALT_WIN), ("after", AFTER_WIN)):
        res[name] = [0, 0]
    for (p, q), (lo, hi) in DEALT_WIN.items():
        gP, gQ = list(G[L.IDX[p]]), list(G[L.IDX[q]])
        U = [c for c in range(lo, hi + 1) if gP[c] != gQ[c]]
        Us = set(U)
        for c in U:
            exP = {gP[c - 1]}
            exQ = {gQ[c - 1]}
            if c + 1 not in Us:
                exP.add(gP[c + 1])
                exQ.add(gQ[c + 1])
            while True:
                a = rng.randrange(83)
                if a not in exP:
                    break
            while True:
                b = rng.randrange(83)
                if b not in exQ and b != a:
                    break
            gP[c], gQ[c] = a, b
        alo = AFTER_WIN[(p, q)][0]
        for c in U:
            x, y = gP[c] in S9, gQ[c] in S9
            res["all"][0] += x and y
            res["all"][1] += x or y
            if c >= alo:
                res["after"][0] += x and y
                res["after"][1] += x or y
    return res


def main():
    t0 = time.time()
    G = L.load_messages(os.path.join(SRC, "messages.json"))
    G2 = L.load_trigrams(os.path.join(SRC, "trigrams.csv"))
    assert G == G2, "trigram rebuild differs"
    D = L.replay_deck()
    dj = json.load(open(os.path.join(SRC, "deck.json")))
    assert dj["deck"] == D and [g[0] for g in G] == L.DEALT
    out = dict(lengths=[len(g) for g in G])

    # equality blocks and fork lengths
    out["blocks"] = {p + "/" + q: blocks(G[L.IDX[p]], G[L.IDX[q]])[:14] for p, q in PAIRS}
    fl = {}
    for (p, q), first, Q in ((("E1", "W1"), 25, 4), (("E1", "W1"), 33, 13), (("E4", "E5"), 21, 3), (("E4", "E5"), 28, 3)):
        fl["%s/%s c%d Q%d" % (p, q, first, Q)] = L.fork_length(G[L.IDX[p]], G[L.IDX[q]], first, Q)
    out["eye_fork_lengths"] = fl

    # sigma check on the eyes
    rep = sigma_report(G)
    out["sigma"] = rep

    # decision windows, fork-block fit, forced partial bijection
    dec = {}
    for (p, q), (lo, hi) in WIN.items():
        gP, gQ = G[L.IDX[p]], G[L.IDX[q]]
        r = L.sigma_extent(gP, gQ, lo)
        covers = r["L"] >= hi - lo + 1
        fb_lo, fb_hi = FORKBLOCK[(p, q)]
        fit = [dict(c=c, pair=(gP[c], gQ[c]), status=L.fits(r["fmap"], gP[c], gQ[c])) for c in range(fb_lo, fb_hi + 1)]
        win_map = L.sigma_extent(gP, gQ, lo, end=min(hi + 1, lo + r["L"]))["fmap"]
        moved = sorted((x, y) for x, y in win_map.items() if x != y)
        fixed = sorted(x for x, y in win_map.items() if x == y)
        dec[p + "/" + q] = dict(start=lo, need=hi - lo + 1, L=r["L"], conflict=r["conflict"], kind=r["kind"],
                                sub=r["sub"], pair=r["pair"], prev=r["prev"], covers=covers,
                                strain=(r["conflict"] is not None and r["conflict"] <= STRAIN_CELL[(p, q)]),
                                alt_strain=(r["conflict"] is not None and r["conflict"] <= ALT_STRAIN_CELL[(p, q)]),
                                forkblock_fit=fit, moved_in_consistent_part=moved, fixed_in_consistent_part=fixed)
    out["decision_windows"] = dec

    # Null B
    rng = random.Random(766)
    nullL = {k: {row["start"]: [] for row in v} for k, v in rep.items()}
    cover = {k: [] for k in ("E1/W1", "E4/E5")}
    for i in range(NDRAW):
        for p, q in PAIRS:
            key = p + "/" + q
            gP, h = nullB_draw(G[L.IDX[p]], G[L.IDX[q]], rng)
            for row in rep[key]:
                a = row["start"]
                rr = L.sigma_extent(gP, h, a)
                nullL[key][a].append(rr["L"])
            if (p, q) in WIN:
                lo, hi = WIN[(p, q)]
                rr = L.sigma_extent(gP, h, lo)
                cover[key].append(rr["L"] >= hi - lo + 1)
        if i == 99:
            # independent route spot check on the first 100 draws of the last pair
            for row in rep[key]:
                a = row["start"]
                li, _ = L.iso_extent(gP, h, a)
                assert li == L.sigma_extent(gP, h, a)["L"]
    pvals = {}
    for key, rows in rep.items():
        pv = []
        for row in rows:
            a = row["start"]
            arr = nullL[key][a]
            ge = sum(1 for v in arr if v >= row["L"])
            srt = sorted(arr)
            pv.append(dict(start=a, L=row["L"], p=(1 + ge) / (NDRAW + 1), null_median=srt[len(srt) // 2],
                           null_q95=srt[int(0.95 * len(srt))], null_q99=srt[int(0.99 * len(srt))]))
        pvals[key] = pv
    out["nullB"] = pvals
    both = sum(1 for a, b in zip(cover["E1/W1"], cover["E4/E5"]) if a and b)
    out["nullB_joint"] = dict(cover_E1W1=sum(cover["E1/W1"]) / NDRAW, cover_E4E5=sum(cover["E4/E5"]) / NDRAW,
                              both=both, joint_p=(1 + both) / (NDRAW + 1),
                              product=(sum(cover["E1/W1"]) / NDRAW) * (sum(cover["E4/E5"]) / NDRAW))

    # header packets: 8 relabelled + 8 random-deck, must reproduce exactly
    prng = random.Random(766)
    checks = []
    for i in range(8):
        perm = list(range(83))
        prng.shuffle(perm)
        H = [[g[0]] + [perm[v] for v in g[1:]] for g in G]
        r2 = sigma_report(H)
        same = all([(a["start"], a["L"], a["conflict"], a["kind"], a["sub"]) for a in r2[k]] ==
                   [(a["start"], a["L"], a["conflict"], a["kind"], a["sub"]) for a in rep[k]] for k in rep)
        checks.append(dict(packet="relabel%d" % i, identical=same, dealt=dealt_counts(H, DEALT_WIN)))
    for i in range(8):
        head = list(D[:74])
        prng.shuffle(head)
        Dr = head + D[74:]
        # sigma check does not use the deck; dealt set = Dr[74:] unchanged
        assert Dr[74:] == L.DEALT
        r2 = sigma_report(G)
        same = all(r2[k] == rep[k] for k in rep)
        checks.append(dict(packet="randdeck%d" % i, identical=same, dealt=dealt_counts(G, DEALT_WIN)))
    out["header_packets"] = checks

    # dealt-card subtest
    eye_all = dealt_counts(G, DEALT_WIN)
    eye_after = dealt_counts(G, AFTER_WIN)
    nU = sum(1 for (p, q), (lo, hi) in DEALT_WIN.items() for c in range(lo, hi + 1) if G[L.IDX[p]][c] != G[L.IDX[q]][c])
    nUa = sum(1 for (p, q), (lo, hi) in AFTER_WIN.items() for c in range(lo, hi + 1) if G[L.IDX[p]][c] != G[L.IDX[q]][c])
    drng = random.Random(7660)
    nb_all, na_all, nb_aft, na_aft = [], [], [], []
    for _ in range(NDRAW):
        r = dealt_null(G, drng)
        nb_all.append(r["all"][0]); na_all.append(r["all"][1])
        nb_aft.append(r["after"][0]); na_aft.append(r["after"][1])

    def up(arr, v):
        return (1 + sum(1 for x in arr if x >= v)) / (NDRAW + 1)
    rel = []
    rrng = random.Random(76601)
    for _ in range(99):
        perm = list(range(83))
        rrng.shuffle(perm)
        H = [[g[0]] + [perm[v] for v in g[1:]] for g in G]
        rel.append((dealt_counts(H, DEALT_WIN), dealt_counts(H, AFTER_WIN)))
    unequal_pairs = {}
    S9 = set(L.DEALT)
    for (p, q), (lo, hi) in DEALT_WIN.items():
        gP, gQ = G[L.IDX[p]], G[L.IDX[q]]
        unequal_pairs[p + "/" + q] = [(c, gP[c], gQ[c], gP[c] in S9, gQ[c] in S9) for c in range(lo, hi + 1) if gP[c] != gQ[c]]
    out["dealt"] = dict(
        U=nU, U_after=nUa, eye_all=eye_all, eye_after=eye_after,
        p_both_all=up(nb_all, eye_all[0]), p_any_all=up(na_all, eye_all[1]),
        p_both_after=up(nb_aft, eye_after[0]), p_any_after=up(na_aft, eye_after[1]),
        null_mean_both_all=sum(nb_all) / NDRAW, null_mean_any_all=sum(na_all) / NDRAW,
        null_mean_both_after=sum(nb_aft) / NDRAW, null_mean_any_after=sum(na_aft) / NDRAW,
        relabel99_both_all_ge=sum(1 for a, b in rel if a[0] >= eye_all[0]),
        relabel99_any_all_ge=sum(1 for a, b in rel if a[1] >= eye_all[1]),
        relabel99_both_after_ge=sum(1 for a, b in rel if b[0] >= eye_after[0]),
        relabel99_any_after_ge=sum(1 for a, b in rel if b[1] >= eye_after[1]),
        loophole_all_after_both_dealt=(eye_after[0] == nUa),
        unequal_pairs=unequal_pairs)
    out["seconds"] = round(time.time() - t0, 1)
    json.dump(out, open(OUT, "w"), indent=1, default=str)
    print("done", out["seconds"])


if __name__ == "__main__":
    main()
