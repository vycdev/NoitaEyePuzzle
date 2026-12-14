"""W755 post-hoc supplement: class-preserving run edits (descriptive). Usage: python -I supp.py OUT LANG"""
import json
import os
import random
import sys

import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w755lib as Y  # noqa: E402
X, W, L = Y.X, Y.W, Y.L
OUT, LANG = sys.argv[1], sys.argv[2]
NPK = 1999
wires = L.load_wires()
decks = L.decks()
MP = W.all_maps(140)
FR = list(W.FRAMES)
rng = random.Random(755)
OFFS = {}
for lang in L.LANGS:
    codes, alpha = W.book_codes(lang)
    A = len(alpha)
    for st in (1, 3):
        lengths = W.eye_lengths(wires, st)
        offs, pk = X.make_packets(rng, codes, A, lengths, st, NPK)
        if lang == LANG:
            OFFS[st] = (offs, pk)
A, vow = Y.lang_params(LANG)
codes, alpha = W.book_codes(LANG)
cl = Y.class_table(A, vow)
members = {c: [x for x in range(A) if cl[x] == c] for c in (0, 1, 2)}
erng = random.Random(7556)
EYE_E = {f"{b}/c{st}": max(X.frame_E(decks[b], st, wires, MP).values()) for b, st in FR}
EYE_EQ = {f"{b}/c{st}": X.eq_pattern(decks[b], wires, st) for b, st in FR}
res = {"lang": LANG, "cells": {}, "n_space_sites": 0, "n_sites": 0}
for st in (1, 3):
    offs, pk = OFFS[st]
    lengths = W.eye_lengths(wires, st)
    base = [codes[offs[:, p][:, None] + np.arange(lengths[p])[None, :]] for p in range(9)]
    for src, dst, last in X.COPIES:
        m = last - st + 1
        base[dst][:, :m] = base[src][:, :m]
    # same base as the main packets: unedited positions agree with the run-law packets
    for p in range(9):
        same = base[p] == pk["run"][p]
        assert same.sum() >= same.size - NPK * 13
    pan = [b.copy() for b in base]
    for k in range(NPK):
        for p, cs in X.SITES["run"]:
            for c in cs:
                t = c - st
                o = int(pan[p][k, t])
                pool = [x for x in members[int(cl[o])] if x != o]
                res["n_sites"] += 1
                if not pool:
                    res["n_space_sites"] += 1
                    pool = [x for x in range(A) if x != o]
                pan[p][k, t] = erng.choice(pool)
    comps = X.comparisons(st)
    for rule in Y.RULES:
        for d in Y.DEPTHS:
            cds = Y.input_codes(rule, pan, d, A, vow)
            r = Y.triple_repeats(cds)
            a, b = Y.comp_codes(cds, comps)
            for bk, st2 in FR:
                if st2 != st:
                    continue
                fk = f"{bk}/c{st}"
                m = X.fork_costs(a, b, EYE_EQ[fk], A)
                bnd = X.bound(m, A)
                rep = r <= EYE_E[fk]
                res["cells"][f"{rule}/d{d}/{fk}/run-preserve"] = {
                    "joint": float(np.mean(bnd * rep)), "repeat_alone": float(np.mean(rep)),
                    "fork_alone": float(np.mean(bnd)), "zero_merge": float(np.mean(m == 0)),
                    "reject": float(np.mean(m < 0)), "R_median": float(np.median(r))}
    print(LANG, st, flush=True)
json.dump(res, open(f"{OUT}/supp_{LANG}.json", "w"), indent=1)
