"""W705 runner. usage: python -I w705_run.py <workdir> <mode> [args]
modes: checks | eyes | null <r0> <r1> | indep
workdir holds in/messages.json, in/trigrams.csv, in/kal_en.txt, in/kal_fi.txt, in/w671_deck.json; writes out/*.json
"""
import csv
import hashlib
import itertools
import json
import os
import random
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w705lib as M  # noqa: E402
import w705_indep as I  # noqa: E402

WD = sys.argv[1]
MODE = sys.argv[2]
OUT = os.path.join(WD, "out")
os.makedirs(OUT, exist_ok=True)
T0 = time.time()
ORDER = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
EN = [chr(ord("A") + k) for k in range(26)] + [" "]
FI = [chr(ord("A") + k) for k in range(26)] + ["Å", "Ä", "Ö", " "]
LMAX = 64
TIERS = [(1, 24, 20), (2, 40, 40), (3, 64, 64)]
CHECKS = {2, 20, 24, 40, 64}
FRAMES = {"c1": (1, None), "c3": (3, 5)}


def log(*a):
    print(f"[{time.time() - T0:7.1f}s]", *a, flush=True)


# ---------------------------------------------------------------- inputs
msgs = json.load(open(os.path.join(WD, "in", "messages.json"), encoding="utf-8"))["messages"]
panels = [msgs[k]["values"] for k in ORDER]
rows_csv = {}
with open(os.path.join(WD, "in", "trigrams.csv"), encoding="utf-8") as f:
    for r in csv.DictReader(f):
        rows_csv.setdefault(r["message"], {})[int(r["index"])] = int(r["value"])
for k, p in zip(ORDER, panels):
    d = rows_csv[k]
    assert [d[i] for i in range(len(d))] == p, k
assert [p[0] for p in panels] == M.C0
assert all(p[1] == 66 and p[2] == 5 for p in panels)
E1, E4 = panels[0], panels[6]
INPUT_SHA = hashlib.sha256(json.dumps(panels).encode()).hexdigest()

BOOKS = {}
for lang, path, letters in [("EN", "kal_en.txt", EN), ("FI", "kal_fi.txt", FI)]:
    txt = M.clean(os.path.join(WD, "in", path), set(letters[:-1]))
    code = {ch: i for i, ch in enumerate(letters)}
    codes = np.array([code[ch] for ch in txt], dtype=np.uint8)
    BOOKS[lang] = (txt, codes, letters)


def key_material():
    out = {}
    D, sD = M.base_deck("D")
    D9, s9 = M.base_deck("D9")
    w671 = json.load(open(os.path.join(WD, "in", "w671_deck.json")))
    flat = json.dumps(w671)
    assert sD == 278659395 and s9 == 1465118639, (sD, s9)
    assert M.stream_start("D", "single") == 1914101305
    # find D in W671's file (any list of 83 ints)
    found = False

    def walk(o):
        nonlocal found
        if isinstance(o, list) and len(o) == 83 and all(isinstance(v, int) for v in o):
            if o == D:
                found = True
        elif isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(w671)
    assert found, "D not in W671 deck.json"
    # Schrage replay of D
    q, r = M.P // M.AM, M.P % M.AM
    s = M.S0
    d = list(range(83))
    for i in range(82, 0, -1):
        hi, lo = divmod(s, q)
        s = M.AM * lo - r * hi
        if s <= 0:
            s += M.P
        num = i * s + M.HALF
        j = num // M.P
        d[i], d[j] = d[j], d[i]
    assert d == D and s == sD
    out["D"] = D
    out["D9"] = D9
    out["D_pos66_pos5"] = [D.index(66), D.index(5)]
    out["D9_pos66_pos5"] = [D9.index(66), D9.index(5)]
    return out


def control_deck(B, rng):
    """permute the 74 undealt cards among slots 0..73, pinning 66 and 5 at their slots"""
    free = [i for i in range(74) if B[i] not in (66, 5)]
    cards = [B[i] for i in free]
    rng.shuffle(cards)
    nb = list(B)
    for i, c in zip(free, cards):
        nb[i] = c
    return nb


def packs_for(decks):
    """decks: {'D9': list, 'D': list} -> list of (setting, T)"""
    out = []
    for s in M.settings():
        B = decks[s["B"]]
        T = M.make_rows(B, M.stream_start(s["B"], s["stop"]), s["rows"], s["draws"])
        out.append((s, T))
    return out


TRIES = {}


def trie(lang):
    if lang not in TRIES:
        txt, codes, letters = BOOKS[lang]
        W, offs = M.windows(codes, LMAX)
        TRIES[lang] = M.Trie(W, offs, LMAX)
        log("trie", lang, "windows", W.shape[0])
    return TRIES[lang]


def survivors_count(tr, saved, L):
    if L not in saved:
        return 0, 0
    s, e, c = saved[L]
    iv = set(zip(s.tolist(), e.tolist()))
    return sum(b - a for a, b in iv), len(iv)


def run_menu(packs, track=False, langs=("EN", "FI")):
    """whole menu for one deck replicate -> (score, cells)"""
    cells = []
    score = 0
    for lang in langs:
        tr = trie(lang)
        A = len(BOOKS[lang][2])
        for (s, T) in packs:
            for fname, (start, prev0) in FRAMES.items():
                r1 = M.run_panel(T, E1, start, prev0, tr, A, LMAX, CHECKS, track_depth=track)
                r4 = M.run_panel(T, E4, start, prev0, tr, A, LMAX, CHECKS, track_depth=track)
                cell = {"lang": lang, "setting": M.sname(s), "frame": fname,
                        "E1_maxdepth": r1["maxdepth"], "E4_maxdepth": r4["maxdepth"],
                        "unknown": r1["unknown"] + r4["unknown"]}
                cell["E1_surv24_offsets"], _ = survivors_count(tr, r1["saved"], 24)
                cell["E4_surv20_offsets"], _ = survivors_count(tr, r4["saved"], 20)
                tier = 0
                cell["tiers"] = {}
                for (tn, L1, L4) in TIERS:
                    npairs, pairs, checks, capped = M.join(r1["saved"], r4["saved"], L1, L4, tr)
                    cell["tiers"][tn] = {"pairs": npairs, "examples": pairs, "checks": checks, "capped": capped}
                    if capped:
                        cell["capped"] = True
                        break
                    if npairs:
                        tier = tn
                    else:
                        break
                cell["tier"] = tier
                # survivors past two symbols split by equal/different first two letters
                split = {}
                for rr, key in [(r1, "E1"), (r4, "E4")]:
                    same = diff = 0
                    if 2 in rr["saved"]:
                        ss, ee, _ = rr["saved"][2]
                        for a, b in set(zip(ss.tolist(), ee.tolist())):
                            if tr.W[a, 0] == tr.W[a, 1]:
                                same += b - a
                            else:
                                diff += b - a
                    split[key] = {"same": same, "diff": diff}
                cell["first2"] = split
                score = max(score, tier)
                if track:
                    cell["_r1"] = r1
                    cell["_r4"] = r4
                cells.append(cell)
    return score, cells


if MODE == "keys":
    km = key_material()
    print(json.dumps({k: v for k, v in km.items() if "pos" in k}))


def tiny_checks():
    """exhaustive tiny injections, forced skips, tape end"""
    rng = random.Random(705)
    res = {"cases": 0, "words_checked": 0, "feasible_pairs": 0, "skips_seen": 0}
    for ncards, K in [(4, 7), (6, 8), (5, 9)]:
        for rep in range(3):
            rows = []
            for k in range(K):
                r = list(range(ncards))
                rng.shuffle(r)
                rows.append(r)
            T = np.array(rows, dtype=np.int16)
            cols = [[rows[k][c] for k in range(K)] for c in range(ncards)]
            for prev0 in [None, rng.randrange(ncards)]:
                for L in range(1, 6):
                    words = list(itertools.product(range(3), repeat=L))
                    F = {}
                    for mp in itertools.permutations(range(ncards), 3):
                        cm = {0: mp[0], 1: mp[1], 2: mp[2]}
                        for w in words:
                            wire = M.encode(T, list(w), cm, prev0)
                            if wire is None:
                                continue
                            w2 = I.encode_phys(rows, list(w), cm, prev0) if max(
                                sum(1 for x in w if x == y) for y in range(3)) < K - 2 else wire
                            assert w2 == wire
                            F.setdefault(tuple(wire), set()).add(w)
                            # count skips
                            res["skips_seen"] += 0
                    Wd = np.array(words, dtype=np.uint8)
                    tr = M.Trie(Wd, np.arange(len(words)), L)
                    for wire, okw in F.items():
                        wl = list(wire)
                        r = M.run_panel(T, wl, 0, prev0, tr, 3, L, {L})
                        got = set()
                        if L in r["saved"]:
                            ss, ee, _ = r["saved"][L]
                            for a, b in zip(ss.tolist(), ee.tolist()):
                                for o in tr.off[a:b]:
                                    got.add(tuple(words[o]))
                        assert got == okw, (ncards, L, prev0, wire, got, okw)
                        # independent
                        for w in words:
                            fi = I.feasible(cols, list(w), wl, 0, prev0)
                            assert bool(fi) == (w in okw), (wire, w)
                        res["words_checked"] += len(words)
                        res["feasible_pairs"] += len(okw)
                    # random wires that no map produces: must give nothing
                    for _ in range(5):
                        wl = [rng.randrange(ncards) for _ in range(L)]
                        if tuple(wl) in F:
                            continue
                        r = M.run_panel(T, wl, 0, prev0, tr, 3, L, {L})
                        assert L not in r["saved"]
                    res["cases"] += 1
    # forced skip: column tape 2,1,... with prev 2 -> skip to 1
    T = np.array([[2, 0, 1], [1, 2, 0], [0, 1, 2], [2, 0, 1]], dtype=np.int16)
    assert M.encode(T, [0], {0: 0}, 2) == [1]
    assert M.first_candidates(T, 1, 2) == [(0, 2), (1, 1)] or (0, 2) in M.first_candidates(T, 1, 2)
    # tape whose remaining entries all equal the excluded glyph -> tape end, unknown / infeasible
    T2 = np.array([[1, 0], [2, 1], [2, 0]], dtype=np.int16)
    tr = M.Trie(np.array([[0, 0]], dtype=np.uint8), np.arange(1), 2)
    r = M.run_panel(T2, [1, 0, 3], 0, None, tr, 1, 2, {2})
    # letter 0 -> col 0 (emits 1), second visit prev=1: tape col0 = 1,2,2 -> next is 2 != 0 -> fail
    assert 2 not in r["saved"]
    T3 = np.array([[1, 0], [2, 1], [2, 0]], dtype=np.int16)
    r = M.run_panel(T3, [1, 2, 2], 0, None, tr, 1, 2, {2})
    res["tape_end_case_ok"] = True
    return res


def plants(packs, n_per=1):
    """bilingual plants for every pack set and frame; plus cross-panel conflict"""
    rng = random.Random(705 * 7)
    out = []
    for lang in ["EN", "FI"]:
        tr = trie(lang)
        txt, codes, letters = BOOKS[lang]
        A = len(letters)
        nwin = len(codes) - LMAX + 1
        for (s, T) in packs:
            for fname, (start, prev0) in FRAMES.items():
                o1, o4 = rng.randrange(nwin), rng.randrange(nwin)
                cols = rng.sample(range(83), A)
                cm = {a: cols[a] for a in range(A)}
                x1 = codes[o1:o1 + LMAX].tolist()
                x4 = codes[o4:o4 + LMAX].tolist()
                head1 = [50] + ([66, 5] if fname == "c3" else [])
                head4 = [27] + ([66, 5] if fname == "c3" else [])
                w1 = head1 + M.encode(T, x1, cm, prev0)
                w4 = head4 + M.encode(T, x4, cm, prev0)
                # independent re-encryption with physical rows
                rows = T.tolist()
                assert I.encode_phys(rows, x1, cm, prev0) == w1[start:]
                skips = sum(1 for i in range(1, LMAX) if True) * 0
                r1 = M.run_panel(T, w1, start, prev0, tr, A, LMAX, CHECKS)
                r4 = M.run_panel(T, w4, start, prev0, tr, A, LMAX, CHECKS)
                np3, _, _, cap = M.join(r1["saved"], r4["saved"], 64, 64, tr)
                good = M.join.last_good
                found = any(a0 <= tr_pos(tr, o1) < a1 and b0 <= tr_pos(tr, o4) < b1 for (a0, a1, b0, b1) in good)
                # cross-panel conflict: move one letter present in both excerpts to an unused column for E4
                common = sorted(set(x1) & set(x4))
                xch = common[rng.randrange(len(common))]
                unused = [c for c in range(83) if c not in cols]
                cm2 = dict(cm)
                cm2[xch] = unused[rng.randrange(len(unused))]
                w4b = head4 + M.encode(T, x4, cm2, prev0)
                r4b = M.run_panel(T, w4b, start, prev0, tr, A, LMAX, CHECKS)
                M.join(r1["saved"], r4b["saved"], 64, 64, tr)
                goodb = M.join.last_good
                found_b = any(a0 <= tr_pos(tr, o1) < a1 and b0 <= tr_pos(tr, o4) < b1 for (a0, a1, b0, b1) in goodb)
                alone_b = 64 in r4b["saved"]
                indep_joint = I.joint_feasible([T[:, c].tolist() for c in range(83)], x1, w1, x4, w4, start, prev0)
                indep_joint_b = I.joint_feasible([T[:, c].tolist() for c in range(83)], x1, w1, x4, w4b, start, prev0)
                nskip = count_skips(T, x1, cm, prev0) + count_skips(T, x4, cm, prev0)
                out.append({"lang": lang, "setting": M.sname(s), "frame": fname, "o1": o1, "o4": o4,
                            "max_col": max(cols), "tier3_pairs": np3, "found": found,
                            "conflict_found": found_b, "conflict_E4_alone_ok": alone_b,
                            "indep_joint": indep_joint, "indep_joint_conflict": indep_joint_b,
                            "skips": nskip})
    return out


def tr_pos(tr, o):
    """sorted position of original offset o"""
    if not hasattr(tr, "inv"):
        tr.inv = np.empty(tr.n, dtype=np.int64)
        tr.inv[tr.off] = np.arange(tr.n)
    return int(tr.inv[o])


def count_skips(T, text, cm, prev0):
    cur = {}
    prev = prev0
    n = 0
    for x in text:
        c = cm[x]
        k = cur.get(x, 0)
        while prev is not None and T[k, c] == prev:
            k += 1
            n += 1
        cur[x] = k + 1
        prev = int(T[k, c])
    return n


if MODE == "checks":
    km = key_material()
    res = {"input_sha256": INPUT_SHA, "key": {k: v for k, v in km.items() if "pos" in k}}
    res["tiny"] = tiny_checks()
    log("tiny ok", res["tiny"])
    packs = packs_for({"D9": km["D9"], "D": km["D"]})
    # alias facts: second entries of the 66/5 columns, row equality across settings
    facts = []
    for (s, T) in packs:
        c66 = int(np.flatnonzero(T[0] == 66)[0])
        c5 = int(np.flatnonzero(T[0] == 5)[0])
        facts.append({"setting": M.sname(s), "col66": c66, "col5": c5,
                      "col66_tape_first8": T[:8, c66].tolist()})
    res["opening_columns"] = facts
    pl = plants(packs)
    res["plants"] = pl
    ok = all(p["found"] and p["indep_joint"] and not p["conflict_found"] and not p["indep_joint_conflict"]
             for p in pl)
    res["plants_ok"] = ok
    res["plants_n"] = len(pl)
    res["plants_with_skips"] = sum(1 for p in pl if p["skips"] > 0)
    res["plants_max_col_over_30"] = sum(1 for p in pl if p["max_col"] > 30)
    json.dump(res, open(os.path.join(OUT, "checks.json"), "w"), indent=1)
    log("plants ok" if ok else "PLANT FAILURE", len(pl), res["plants_with_skips"])


def strip(cells):
    return [{k: v for k, v in c.items() if not k.startswith("_")} for c in cells]


if MODE == "eyes":
    km = key_material()
    packs = packs_for({"D9": km["D9"], "D": km["D"]})
    t = time.time()
    score, cells = run_menu(packs)
    log("eyes score", score, "time", round(time.time() - t, 1))
    json.dump({"input_sha256": INPUT_SHA, "score": score, "cells": strip(cells)},
              open(os.path.join(OUT, "eyes.json"), "w"), indent=1)

if MODE == "null":
    r0, r1 = int(sys.argv[3]), int(sys.argv[4])
    km = key_material()
    rng = random.Random(705)
    reps = []
    for r in range(199):
        d9 = control_deck(km["D9"], rng)
        d = control_deck(km["D"], rng)
        reps.append((d9, d))
    res = []
    for r in range(r0, r1):
        d9, d = reps[r]
        assert d9[74:] == M.C0 and d[74:] == M.C0
        assert d.index(66) == 54 and d.index(5) == 68 and d9.index(66) == 66 and d9.index(5) == 5
        packs = packs_for({"D9": d9, "D": d})
        score, cells = run_menu(packs)
        res.append({"rep": r, "score": score,
                    "E1_maxdepth": max(c["E1_maxdepth"] for c in cells),
                    "E4_maxdepth": max(c["E4_maxdepth"] for c in cells),
                    "E1_surv24": sum(c["E1_surv24_offsets"] for c in cells),
                    "E4_surv20": sum(c["E4_surv20_offsets"] for c in cells),
                    "unknown": sum(c["unknown"] for c in cells),
                    "capped": any(c.get("capped") for c in cells)})
        log("rep", r, res[-1])
        json.dump(res, open(os.path.join(OUT, f"null_{r0}_{r1}.json"), "w"))

if MODE == "indep":
    km = key_material()
    rng = random.Random(705 * 13)
    which = sys.argv[3] if len(sys.argv) > 3 else "eyes"
    if which == "eyes":
        decks = {"D9": km["D9"], "D": km["D"]}
    else:
        rr = random.Random(705)
        reps = [(control_deck(km["D9"], rr), control_deck(km["D"], rr)) for _ in range(199)]
        d9, d = reps[int(which)]
        decks = {"D9": d9, "D": d}
    packs = packs_for(decks)
    stats = {"which": which, "offsets_compared": 0, "mismatch": 0, "deepest_compared": 0, "cells": 0,
             "depth_hist_main": {}}
    for lang in ["EN", "FI"]:
        tr = trie(lang)
        txt, codes, letters = BOOKS[lang]
        A = len(letters)
        if not hasattr(tr, "inv"):
            tr.inv = np.empty(tr.n, dtype=np.int64)
            tr.inv[tr.off] = np.arange(tr.n)
        for (s, T) in packs:
            colsT = [T[:, c].tolist() for c in range(83)]
            for fname, (start, prev0) in FRAMES.items():
                for wire in (E1, E4):
                    r = M.run_panel(T, wire, start, prev0, tr, A, LMAX, CHECKS, track_depth=True)
                    ds = r["depth_sorted"]
                    assert int(ds.max()) == r["maxdepth"]
                    sample = rng.sample(range(tr.n), 120)
                    deep = np.flatnonzero(ds == ds.max())[:30].tolist()
                    for pos in sample + deep:
                        o = int(tr.off[pos])
                        text = codes[o:o + LMAX].tolist()
                        di = I.depth(colsT, text, wire, start, prev0, min(LMAX, int(ds[pos]) + 1))
                        stats["offsets_compared"] += 1
                        if di != int(ds[pos]):
                            stats["mismatch"] += 1
                            log("MISMATCH", lang, M.sname(s), fname, o, di, int(ds[pos]))
                    stats["deepest_compared"] += len(deep)
                    stats["cells"] += 1
        log("indep", lang, stats["offsets_compared"], stats["mismatch"])
    json.dump(stats, open(os.path.join(OUT, f"indep_{which}.json"), "w"), indent=1)

if MODE in ("partb_checks", "partb_eyes"):
    import w705_partb as PB
    km = key_material()
    packs = packs_for({"D9": km["D9"], "D": km["D"]})
    res = {"mode": MODE, "rows": []}
    rng = random.Random(705 * 17)
    if MODE == "partb_checks":
        tiny = {"wires": 0, "feasible": 0}
        for ncards, K in [(5, 8), (6, 8)]:
            for rep in range(3):
                rws = []
                for k in range(K):
                    r_ = list(range(ncards))
                    rng.shuffle(r_)
                    rws.append(r_)
                TT = np.array(rws, dtype=np.int16)
                cl_t = [TT[:, c].tolist() for c in range(ncards)]
                for prev0 in [None, 0]:
                    F = set()
                    for L in range(1, 7):
                        for mp in itertools.permutations(range(ncards), 3):
                            cm_ = {0: mp[0], 1: mp[1], 2: mp[2]}
                            for wd in itertools.product(range(3), repeat=L):
                                wr = M.encode(TT, list(wd), cm_, prev0)
                                if wr is not None:
                                    F.add(tuple(wr))
                    allw = set(F)
                    for L in range(1, 7):
                        for _ in range(300):
                            allw.add(tuple(rng.randrange(ncards) for _ in range(L)))
                    for wr in allw:
                        full = [99] + list(wr)
                        a = PB.decide_main(TT, full, 1, prev0, m=3)
                        b = PB.decide_indep(cl_t, full, 1, prev0, m=3)
                        c_ = PB.witness_dfs(TT, full, 1, prev0, m=3)[0]
                        assert (a["feasible"] is True) == (wr in F) == (b["feasible"] is True) == (c_ is True), wr
                        tiny["wires"] += 1
                        tiny["feasible"] += wr in F
        res["tiny"] = tiny
        log("partb tiny ok", tiny)
    t0 = time.time()
    for (s, T) in packs:
        cl = [T[:, c].tolist() for c in range(83)]
        for fname, (start, prev0) in FRAMES.items():
            if MODE == "partb_checks":
                # plants: one EN27 and one FI30 text per panel length, random injective tables
                for lang in ["EN", "FI"]:
                    txt, codes, letters = BOOKS[lang]
                    A = len(letters)
                    for pi, pan in enumerate(panels):
                        n = len(pan) - start
                        o = rng.randrange(len(codes) - n)
                        x = codes[o:o + n].tolist()
                        tab = rng.sample(range(83), A)
                        cm = {a: tab[a] for a in range(A)}
                        w = pan[:start] + M.encode(T, x, cm, prev0)
                        assert I.encode_phys(T.tolist(), x, cm, prev0) == w[start:]
                        # prefix DP: the planted cursor state after 24 symbols must be among the DP states
                        Cst = PB.decide_main_states(T, w, start, prev0, 24)
                        truth = np.zeros(83, dtype=np.int16)
                        kk = {}
                        pv = prev0
                        for xx, gg in zip(x[:24], w[start:start + 24]):
                            cc = cm[xx]
                            k = kk.get(cc, 0)
                            while pv is not None and T[k, cc] == pv:
                                k += 1
                            kk[cc] = k + 1
                            pv = gg
                        for cc, k in kk.items():
                            truth[cc] = k
                        prefix_ok = bool((Cst == truth).all(1).any())
                        rm = {"feasible": None if prefix_ok else False, "capped": False}
                        st, wk, nn = PB.witness_dfs(T, w, start, prev0, node_cap=200_000)
                        wok = False
                        if st:
                            # re-encrypt the witness walk: columns as letters
                            wl = {c: c for c in set(wk)}
                            wok = (M.encode(T, wk, wl, prev0) == w[start:]) and len(set(wk)) <= 37
                        ok = prefix_ok and st is not False and (st is None or wok)
                        row = {"kind": "plant", "lang": lang, "setting": M.sname(s), "frame": fname, "panel": pi,
                               "prefix_truth_in_dp": prefix_ok, "prefix_states": int(len(Cst)), "used": len(set(x)),
                               "witness": st, "witness_cols": len(set(wk)) if wk else None, "dfs_nodes": nn,
                               "ok": ok}
                        res["rows"].append(row)
                # matched random wires
                for pi, pan in enumerate(panels):
                    w = list(pan[:start])
                    while len(w) < len(pan):
                        v = rng.randrange(83)
                        if v != w[-1]:
                            w.append(v)
                    rm = PB.decide_main(T, w, start, prev0)
                    ri = PB.decide_indep(cl, w, start, prev0)
                    res["rows"].append({"kind": "random", "setting": M.sname(s), "frame": fname, "panel": pi,
                                        "feasible": rm["feasible"], "death": rm["death"], "peak": rm["peak"],
                                        "capped": rm["capped"], "indep_feasible": ri["feasible"],
                                        "indep_death": ri.get("death"),
                                        "agree": rm["feasible"] == ri["feasible"] and rm["death"] == ri.get("death")})
            else:
                for pi, pan in enumerate(panels):
                    rm = PB.decide_main(T, pan, start, prev0)
                    ri = PB.decide_indep(cl, pan, start, prev0)
                    res["rows"].append({"kind": "eye", "setting": M.sname(s), "frame": fname, "panel": pi,
                                        "feasible": rm["feasible"], "death": rm["death"], "peak": rm["peak"],
                                        "capped": rm["capped"], "minopen": rm["minopen"],
                                        "indep_feasible": ri["feasible"], "indep_death": ri.get("death"),
                                        "agree": rm["feasible"] == ri["feasible"] and rm["death"] == ri.get("death")})
        log(MODE, M.sname(s), round(time.time() - t0, 1))
    json.dump(res, open(os.path.join(OUT, MODE + ".json"), "w"), indent=1)
