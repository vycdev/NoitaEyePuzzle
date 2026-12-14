"""W720 Part B: any bijection from preceding letters to rows 0..A-1; Kalevala excerpt joins at E1/E4.

Modes: tiny | plants | eyes | restricted | indep
"""
import itertools
import json
import os
import random
import sys
import time
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

from w720lib import (ALPHA, C0, LANGS, Setting, all_settings, book, control_decks, decks, encode, index_seq,
                     load_wires)

OUT = sys.argv[2] if len(sys.argv) > 2 else "out"
LMAX = 64
TIERS = ((24, 20), (40, 40), (64, 64))
JOIN_CAP = 2_000_000


# ------------------------------------------------------------------ book windows
_cache = {}


def word_starts(lang):
    key = ("ws", lang)
    if key not in _cache:
        bk = book(lang)
        n = len(bk)
        o = [k for k in range(n - LMAX + 1) if bk[k] != " " and (k == 0 or bk[k - 1] == " ")]
        _cache[key] = np.array(o, dtype=np.int64)
    return _cache[key]


def natural_codes(lang):
    key = ("nc", lang)
    if key not in _cache:
        a = ALPHA[lang]
        _cache[key] = np.array([a.index(c) for c in book(lang)], dtype=np.int16)
    return _cache[key]


def windows(lang, offsets, alpha_keyed):
    """keyed-rank windows (n, LMAX) for the given offsets."""
    a = ALPHA[lang]
    lut = np.array([alpha_keyed.index(c) for c in a], dtype=np.int16)
    nc = natural_codes(lang)
    idx = offsets[:, None] + np.arange(LMAX)[None, :]
    return lut[nc[idx]]


# ------------------------------------------------------------------ setting tables
def tables(st):
    """masks[c, i] = bitmask of rows r < A with Q[r][c] == i; sent[c] = Q[A][c]."""
    A = st.A
    Qa = np.array(st.Q, dtype=np.int64)  # (A+1, 82)
    masks = np.zeros((82, 82), dtype=np.int64)
    for r in range(A):
        for c in range(82):
            masks[c, Qa[r, c]] |= (1 << r)
    colof = np.array(st.C, dtype=np.int64)
    return masks, Qa[A], colof


def run_panel(st, tabs, W, I, checkpoints):
    """Vectorized domain propagation. W (n, LMAX) keyed ranks; I index sequence (>= LMAX).
    Returns depth (n,) = number of leading symbols with nonempty domains, and dom snapshots {L: (rows_idx, dom)}."""
    masks, sent, colof = tabs
    A = st.A
    n = W.shape[0]
    depth = np.zeros(n, dtype=np.int16)
    snaps = {}
    alive = np.flatnonzero(sent[colof[W[:, 0]]] == I[0])
    depth[alive] = 1
    full = (1 << A) - 1
    dom = np.full((len(alive), A), full, dtype=np.int64)
    for t in range(1, LMAX):
        if len(alive) == 0:
            break
        p = W[alive, t - 1].astype(np.int64)
        x = W[alive, t].astype(np.int64)
        S = masks[colof[x], I[t]]
        ri = np.arange(len(alive))
        dom[ri, p] &= S
        ok = dom[ri, p] != 0
        alive = alive[ok]
        dom = dom[ok]
        depth[alive] = t + 1
        if (t + 1) in checkpoints:
            snaps[t + 1] = (alive.copy(), dom.copy())
    return depth, snaps


def perfect_matching(dom_row, A):
    """dom_row: A bitmasks (letter -> allowed rows). True iff a perfect matching exists."""
    match_row = [-1] * A

    def try_letter(x, seen):
        m = int(dom_row[x])
        while m:
            r = (m & -m).bit_length() - 1
            m &= m - 1
            if seen[r]:
                continue
            seen[r] = True
            if match_row[r] == -1 or try_letter(match_row[r], seen):
                match_row[r] = x
                return True
        return False

    # most constrained letters first
    order = sorted(range(A), key=lambda x: bin(int(dom_row[x])).count("1"))
    for x in order:
        if not try_letter(x, [False] * A):
            return False
    return True


def survivors(snap, A):
    rows, dom = snap
    keep = [k for k in range(len(rows)) if perfect_matching(dom[k], A)]
    return rows[keep], dom[keep]


def cell(st, panels_I, lang, offsets, want_detail=False):
    """Run E1 and E4 for one setting over the given offsets. Returns dict with tier and counts."""
    A = st.A
    W = windows(lang, offsets, st.alpha)
    tabs = tables(st)
    I1, I4 = panels_I
    d1, s1 = run_panel(st, tabs, W, I1, {24, 40, 64})
    d4, s4 = run_panel(st, tabs, W, I4, {20, 40, 64})
    res = {"maxdepth_E1": int(d1.max()) if len(d1) else 0, "maxdepth_E4": int(d4.max()) if len(d4) else 0,
           "tier": 0, "unknown": 0}
    surv = {}
    for L, snaps in ((24, s1), (40, s1), (64, s1)):
        surv[("E1", L)] = survivors(snaps[L], A) if L in snaps else (np.zeros(0, int), np.zeros((0, A), np.int64))
    for L, snaps in ((20, s4), (40, s4), (64, s4)):
        surv[("E4", L)] = survivors(snaps[L], A) if L in snaps else (np.zeros(0, int), np.zeros((0, A), np.int64))
    res["n_E1_24"] = len(surv[("E1", 24)][0])
    res["n_E4_20"] = len(surv[("E4", 20)][0])
    res["n_E1_64"] = len(surv[("E1", 64)][0])
    res["n_E4_64"] = len(surv[("E4", 64)][0])
    pairs = []
    for tier, (L1, L4) in enumerate(TIERS, start=1):
        r1, dm1 = surv[("E1", L1)]
        r4, dm4 = surv[("E4", L4)]
        if tier == 1:
            if len(r1) * len(r4) > JOIN_CAP:
                res["unknown"] = 1
                break
            cand = [(a, b) for a in range(len(r1)) for b in range(len(r4))]
        else:
            pos1 = {int(v): k for k, v in enumerate(r1)}
            pos4 = {int(v): k for k, v in enumerate(r4)}
            cand = [(pos1[o1], pos4[o4]) for (o1, o4) in pairs if o1 in pos1 and o4 in pos4]
        new = []
        for a, b in cand:
            dj = dm1[a] & dm4[b]
            if (dj != 0).all() and perfect_matching(dj, A):
                new.append((int(r1[a]), int(r4[b])))
        pairs = new
        if not pairs:
            break
        res["tier"] = tier
        res[f"pairs_tier{tier}"] = len(pairs)
        if want_detail:
            res[f"pairs_tier{tier}_offsets"] = [(int(offsets[a]), int(offsets[b])) for a, b in pairs[:20]]
    if want_detail:
        res["depth_E1"] = d1
        res["depth_E4"] = d4
    return res


def panel_I(st, wire):
    pay = wire[st.frame:]
    return index_seq(st.B, pay, st.initial_prev())


# ------------------------------------------------------------------ brute / independent reference
def brute_feasible(st_like, word, wire_idx_fn):
    raise NotImplementedError


def indep_depth(st, panel_wire, text):
    """Second decider: physical deletion lists, inverse rows, recursive bijection search. Returns depth."""
    A = st.A
    Qinv = st.Qinv
    prev = st.initial_prev()
    pay = panel_wire[st.frame:]
    trans = []  # (pred keyed rank or 'S', column needed, observed index)
    for t, ch in enumerate(text):
        L = list(st.B)
        L.remove(prev)
        i = L.index(pay[t])
        x = st.alpha.index(ch)
        trans.append(("S" if t == 0 else st.alpha.index(text[t - 1]), st.C[x], i))
        prev = pay[t]

    def feasible(k):
        # sentinel
        allowed = {}
        for pred, c, i in trans[:k]:
            if pred == "S":
                if Qinv[A][i] != c:
                    return False
                continue
            rows_ok = {r for r in range(A) if Qinv[r][i] == c}
            allowed[pred] = allowed.get(pred, set(range(A))) & rows_ok
            if not allowed[pred]:
                return False
        preds = sorted(allowed, key=lambda p: len(allowed[p]))
        used = set()

        def rec(j):
            if j == len(preds):
                return True
            for r in sorted(allowed[preds[j]]):
                if r not in used:
                    used.add(r)
                    if rec(j + 1):
                        return True
                    used.discard(r)
            return False
        return rec(0)

    d = 0
    for k in range(1, len(text) + 1):
        if feasible(k):
            d = k
        else:
            break
    return d


def indep_dom_depth(st, panel_wire, text):
    """Domain-only depth by direct physical lists (no matching), for comparison with the vectorized depth."""
    A = st.A
    prev = st.initial_prev()
    pay = panel_wire[st.frame:]
    allowed = {}
    for t, ch in enumerate(text):
        L = list(st.B)
        L.remove(prev)
        i = L.index(pay[t])
        x = st.alpha.index(ch)
        if t == 0:
            if st.Qinv[A][i] != st.C[x]:
                return 0
        else:
            p = st.alpha.index(text[t - 1])
            allowed[p] = allowed.get(p, set(range(A))) & {r for r in range(A) if st.Q[r][st.C[x]] == i}
            if not allowed[p]:
                return t
        prev = pay[t]
    return len(text)


# ------------------------------------------------------------------ modes
def tiny():
    """Exhaustive tiny analogue: small decks/alphabets, every bijection, every word up to length 6."""
    rng = random.Random(720)
    checked = feas = 0
    for case in range(6):
        A = 3 if case < 4 else 4
        ncard = 7 + case % 3
        nl = ncard - 1
        Q = []
        for _ in range(A + 1):
            r = list(range(nl))
            rng.shuffle(r)
            Q.append(r)
        crule = "id" if case % 2 == 0 else "spread"
        C = [x if crule == "id" else (nl * x) // A for x in range(A)]
        B = list(range(ncard))
        rng.shuffle(B)
        first_prev = B[0]
        perms = list(itertools.permutations(range(A)))

        def enc(word, pi):
            prev, row, out = first_prev, A, []
            for x in word:
                L = [c for c in B if c != prev]
                g = L[Q[row][C[x]]]
                out.append(g)
                prev, row = g, pi[x]
            return tuple(out)

        # decider (same logic as vectorized: domains + perfect matching)
        Qa = np.array(Q)
        masks = np.zeros((nl, nl), dtype=np.int64)
        for r in range(A):
            for c in range(nl):
                masks[c, Qa[r, c]] |= 1 << r
        pos = {c: k for k, c in enumerate(B)}

        def decide(word, wire):
            idx = []
            prev = first_prev
            for g in wire:
                if g == prev:
                    return False
                idx.append(pos[g] - (1 if pos[prev] < pos[g] else 0))
                prev = g
            if Qa[A, C[word[0]]] != idx[0]:
                return False
            dom = [(1 << A) - 1] * A
            for t in range(1, len(word)):
                dom[word[t - 1]] &= int(masks[C[word[t]], idx[t]])
                if dom[word[t - 1]] == 0:
                    return False
            return perfect_matching(dom, A)

        maxlen = 6 if A == 3 else 5
        for L in range(1, maxlen + 1):
            words = list(itertools.product(range(A), repeat=L))
            wires = set()
            for wd in words:
                for pi in perms:
                    wires.add(enc(wd, pi))
            wires = sorted(wires)
            for wd in words:
                encs = {enc(wd, pi) for pi in perms}
                sample = wires if len(wires) <= 60 else rng.sample(wires, 60) + sorted(encs)
                for wr in sample:
                    truth = wr in encs
                    got = decide(wd, wr)
                    assert truth == got, (case, wd, wr)
                    checked += 1
                    feas += truth
    return {"word_wire_checks": checked, "feasible": feas}


def eligible_first(lang, k=512):
    return word_starts(lang)[:k]


def plants():
    """Bilingual plants per setting: random bijection, excerpts at E1/E4 shape; planted pair reaches tier 3.
    Conflict: E4 re-encrypted with one shared predecessor moved -> join must fail."""
    rng = random.Random(720)
    out = {"plants": 0, "tier3": 0, "conflicts": 0, "conflict_join_fail": 0, "conflict_alone_pass": 0,
           "indep_agree": 0}
    for st in all_settings():
        lang = st.lang
        ws = word_starts(lang)
        bk = book(lang)
        A = st.A
        while True:
            o1, o4 = int(ws[rng.randrange(len(ws))]), int(ws[rng.randrange(len(ws))])
            t1, t4 = bk[o1:o1 + LMAX], bk[o4:o4 + LMAX]
            pairs1 = Counter(zip(t1, t1[1:]))
            preds = {}
            for a, b in zip(t1, t1[1:]):
                preds.setdefault(b, set()).add(a)
            shared = set(t1[:-1]) & set(t4[:-1])
            if max(pairs1.values()) >= 2 and max(len(v) for v in preds.values()) >= 2 and shared:
                break
        perm = list(range(A))
        rng.shuffle(perm)
        pi = {x: perm[x] for x in range(A)}
        frame = st.frame
        e1 = [C0[0], 66, 5][:frame] + encode(st, t1, pi)
        e4 = [C0[6], 66, 5][:frame] + encode(st, t4, pi)
        # pad to eye-like lengths with more text so index_seq has >= LMAX
        offs = np.unique(np.concatenate([eligible_first(lang, 256), [o1, o4]]))
        I1 = panel_I(st, e1)
        I4 = panel_I(st, e4)
        res = cell(st, (I1, I4), lang, offs, want_detail=True)
        out["plants"] += 1
        got = res.get("pairs_tier3_offsets", [])
        if res["tier"] == 3 and (o1, o4) in [tuple(p) for p in got]:
            out["tier3"] += 1
        else:
            raise AssertionError(("plant miss", st.label(), res["tier"], o1, o4))
        # independent decider on the planted excerpts
        assert indep_depth(st, e1, t1) == LMAX and indep_depth(st, e4, t4) == LMAX
        k1 = int(np.flatnonzero(offs == o1)[0])
        assert int(res["depth_E1"][k1]) == LMAX
        out["indep_agree"] += 1
        # conflict: move the most frequent shared predecessor to another row in E4
        cnt = Counter(c for c in t1[:-1] if c in shared) + Counter(c for c in t4[:-1] if c in shared)
        a = st.alpha.index(cnt.most_common(1)[0][0])
        b = rng.choice([y for y in range(A) if y != a])
        pi2 = dict(pi)
        pi2[a], pi2[b] = pi[b], pi[a]
        e4c = [C0[6], 66, 5][:frame] + encode(st, t4, pi2)
        I4c = panel_I(st, e4c)
        rc = cell(st, (I1, I4c), lang, np.array(sorted({o1, o4})), want_detail=True)
        out["conflicts"] += 1
        d4 = dict(zip(sorted({o1, o4}), rc["depth_E4"]))
        if d4[o4] == LMAX:
            out["conflict_alone_pass"] += 1
        pairs3 = [tuple(p) for p in rc.get("pairs_tier3_offsets", [])]
        if (o1, o4) not in pairs3:
            out["conflict_join_fail"] += 1
    return out


def eyes(full=True):
    wires = load_wires()
    E1, E4 = wires[0], wires[6]
    cells = []
    for st in all_settings():
        offs = word_starts(st.lang) if full else eligible_first(st.lang)
        r = cell(st, (panel_I(st, E1), panel_I(st, E4)), st.lang, offs, want_detail=True)
        d1, d4 = r.pop("depth_E1"), r.pop("depth_E4")
        r["setting"] = st.label()
        r["n_offsets"] = len(offs)
        r["hist_E1"] = dict(sorted(Counter(int(v) for v in d1).items()))
        r["hist_E4"] = dict(sorted(Counter(int(v) for v in d4).items()))
        # deepest offsets for the independent check
        r["deep_E1"] = [int(offs[k]) for k in np.argsort(-d1, kind="stable")[:5]]
        r["deep_E4"] = [int(offs[k]) for k in np.argsort(-d4, kind="stable")[:5]]
        r["deep_E1_depth"] = [int(d1[k]) for k in np.argsort(-d1, kind="stable")[:5]]
        r["deep_E4_depth"] = [int(d4[k]) for k in np.argsort(-d4, kind="stable")[:5]]
        cells.append(r)
    return cells


def restricted_null():
    wires = load_wires()
    E1, E4 = wires[0], wires[6]
    scores = []
    for rep in control_decks():
        best = 0
        mx = (0, 0)
        for st in all_settings(rep):
            r = cell(st, (panel_I(st, E1), panel_I(st, E4)), st.lang, eligible_first(st.lang))
            best = max(best, r["tier"])
            mx = (max(mx[0], r["maxdepth_E1"]), max(mx[1], r["maxdepth_E4"]))
        scores.append({"score": best, "maxdepth_E1": mx[0], "maxdepth_E4": mx[1]})
    return scores


def main():
    mode = sys.argv[1]
    t0 = time.time()
    if mode == "tiny":
        r = tiny()
    elif mode == "plants":
        r = plants()
    elif mode in ("eyes", "restricted"):
        cells = eyes(full=(mode == "eyes"))
        r = {"cells": len(cells), "score": max(c["tier"] for c in cells),
             "unknown": sum(c["unknown"] for c in cells),
             "maxdepth_E1": max(c["maxdepth_E1"] for c in cells), "maxdepth_E4": max(c["maxdepth_E4"] for c in cells),
             "n_E1_24_total": sum(c["n_E1_24"] for c in cells), "n_E4_20_total": sum(c["n_E4_20"] for c in cells),
             "offsets_tested": sum(2 * c["n_offsets"] for c in cells), "cells_detail": cells}
    elif mode == "null":
        sc = restricted_null()
        r = {"replicates": len(sc), "score_hist": dict(Counter(s["score"] for s in sc)),
             "maxdepth_E1_hist": dict(sorted(Counter(s["maxdepth_E1"] for s in sc).items())),
             "maxdepth_E4_hist": dict(sorted(Counter(s["maxdepth_E4"] for s in sc).items())), "values": sc}
    elif mode == "indep":
        # compare vectorized depth vs independent decider on the deepest eye offsets of every cell
        cells = json.load(open(f"{OUT}/partB_eyes.json", encoding="utf-8"))["cells_detail"]
        wires = load_wires()
        agree = total = match_cut = 0
        for st, c in zip(all_settings(), cells):
            assert st.label() == c["setting"]
            bk = book(st.lang)
            for pan, key in ((wires[0], "E1"), (wires[6], "E4")):
                for o, d in zip(c[f"deep_{key}"], c[f"deep_{key}_depth"]):
                    di = indep_dom_depth(st, pan, bk[o:o + LMAX])
                    dm = indep_depth(st, pan, bk[o:o + LMAX])
                    total += 1
                    agree += (di == d)
                    match_cut += (dm < di)
                    if di != d:
                        print("DISAGREE", st.label(), key, o, d, di)
        r = {"compared": total, "agree": agree, "matching_shortens": match_cut}
    else:
        raise SystemExit(mode)
    r["seconds"] = round(time.time() - t0, 1)
    json.dump(r, open(f"{OUT}/partB_{mode}.json", "w", encoding="utf-8"), ensure_ascii=False, default=int)
    print(json.dumps({k: v for k, v in r.items() if k not in ("cells_detail", "values")}, default=int))


if __name__ == "__main__":
    main()
