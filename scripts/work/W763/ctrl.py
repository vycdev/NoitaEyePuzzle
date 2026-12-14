"""W763 controls C3 and C1, rerun separately after run.py's C3 proved too slow in frame c3 (disclosed in the note).
Loads run_{LANG}.json (eye + C2 kept), recomputes the eye stage-1 survivors, runs C3 with the variant-level join check
on an evenly spaced sample of 200 base-compatible pairs per map and tier (eye row computed the same way; base-level
counts exact), then C1 on an evenly spaced 10,000-start subsample. Usage: python -I ctrl.py OUT LANG"""
import json
import os
import random
import sys
import time

import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w763lib as V  # noqa: E402
W, L = V.W, V.L

OUT, LANG = sys.argv[1], sys.argv[2]
NC1, NC3, NS3 = 99, 20, 300
NSUB1 = int(os.environ.get("W763_NSUB1", "10000"))
VC3 = 200
t0 = time.time()


def log(*a):
    print(f"[{LANG} {time.time() - t0:7.1f}s]", *a, flush=True)


res = json.load(open(f"{OUT}/run_{LANG}.json", encoding="utf-8"))
wires = L.load_wires()
decks = L.decks()
MP = W.all_maps(140)
bk = V.Book(LANG)


def Lside(side, st):
    return V.SIDES[side][2] - st + 1


EYE = {}
for b, st in V.FRAMES:
    ys = V.ranks(decks[b], wires, st)
    masks = {s: V.fork_mask(ys, s, st) for s in V.SIDES}
    EYE[(b, st)] = (V.Engine(bk, st), masks, ys)
ctrl = L.control_decks(NC2 := 99, seed=763)
same_mask = {}
for b, st in V.FRAMES:
    key = f"{b}/c{st}"
    em = EYE[(b, st)][1]
    lst = []
    for i, cd in enumerate(ctrl):
        ys = V.ranks(cd[b], wires, st)
        if not V.opening_ok(ys, st):
            continue
        if V.fork_mask(ys, "E1", st) == em["E1"] and V.fork_mask(ys, "E4", st) == em["E4"]:
            lst.append(i)
    same_mask[key] = lst
    assert lst == res["C2_same_mask_decks"][key]


def row_of(r, tag, sides):
    s = {"deck": tag, "sides": list(sides)}
    for side in sides:
        s[f"s2_{side}_sum"] = sum(mr[side]["offsets"] for mr in r["maps"].values())
    for js in [x for x in ("E4", "E4x") if x in sides]:
        s[f"join_{js}_base_pairs_sum"] = sum(mr["join_" + js]["base_pairs"] for mr in r["maps"].values())
        s[f"join_{js}_checked"] = sum(mr["join_" + js]["variant_checked_pairs"] for mr in r["maps"].values())
        s[f"join_{js}_pairs_in_checked"] = sum(mr["join_" + js]["pairs"] for mr in r["maps"].values())
    return s


c3 = {}
for b, st in V.FRAMES:
    key = f"{b}/c{st}"
    eng, masks, ys_eye = EYE[(b, st)]
    offs = {s: [ex.o for ex in eng.stage1_side(s, [int(o) for o in bk.eligible(Lside(s, st))], masks[s])[0]]
            for s in V.SIDES}
    r3 = random.Random(7633)
    offs = {s: sorted(r3.sample(v, min(NS3, len(v)))) for s, v in offs.items()}
    rows = [row_of(eng.run(masks, ys_eye, MP, offs, check=False, vcap=VC3), "eye", V.SIDES)]
    for i in same_mask[key][:NC3]:
        ys = V.ranks(ctrl[i][b], wires, st)
        m2 = {s: V.fork_mask(ys, s, st) for s in V.SIDES}
        sides = ("E1", "E4", "E4x") if m2["E4x"] == masks["E4x"] else ("E1", "E4")
        e2 = V.Engine(bk, st, sides=sides)
        e2.s1cache, e2.excache = eng.s1cache, eng.excache
        rows.append(row_of(e2.run(m2, ys, MP, offs, check=False, vcap=VC3), i, sides))
    c3[key] = {"n_offsets": {s: len(v) for s, v in offs.items()}, "decks": rows}
    log("C3", key, len(rows) - 1, json.dumps(rows[0]))
res["C3"] = c3
res["C3_settings"] = {"sample_per_side": NS3, "variant_check_sample_per_map": VC3, "decks_max": NC3}
json.dump(res, open(f"{OUT}/run_{LANG}.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)

rng1 = random.Random(7631 + (0 if LANG == "EN27" else 1))


def shape_masks(rng, side, deckname, st, n):
    out = []
    if side == "E1":
        valid = [(a, b) for a in range(st, 50) for b in range(a + 5, 50) if b + 3 <= 49]
        for _ in range(n):
            a, b = rng.choice(valid)
            out.append(tuple(c - st for c in list(range(a, a + 4)) + list(range(b, b + 4))))
    else:
        run = 4 if deckname == "D" else 5
        valid = [(a, s) for a in range(st, 32) for s in range(a + run + 1, 32) if a + run - 1 <= 31]
        for _ in range(n):
            a, s = rng.choice(valid)
            out.append(tuple(c - st for c in list(range(a, a + run)) + [s]))
    return out


c1 = {}
for st in (1, 3):
    for side, dn in (("E1", "D"), ("E4", "D"), ("E4", "D9")):
        eng = V.Engine(bk, st, sides=(side,))
        elx = bk.eligible(Lside(side, st))
        offs = [int(elx[(i * (len(elx) - 1)) // (NSUB1 - 1)]) for i in range(NSUB1)]
        eye_mask = EYE[(dn, st)][1][side]
        e_ok, _ = eng.stage1_side(side, offs, eye_mask)
        counts = []
        for K in shape_masks(rng1, side, dn, st, NC1):
            ok, _ = eng.stage1_side(side, offs, K)
            counts.append(len(ok))
            eng.s1cache.clear()
            eng.excache.clear()
        rank = 1 + sum(c >= len(e_ok) for c in counts)
        c1[f"{side}/{dn}/c{st}"] = {"eye_ok": len(e_ok), "n_starts": len(offs), "controls": counts,
                                   "rank_ge_inclusive": rank, "control_median": float(np.median(counts)),
                                   "control_max": int(max(counts)), "control_zero": int(sum(c == 0 for c in counts))}
        log("C1", side, dn, st, len(e_ok), "rank", rank, "median", np.median(counts))
res["C1"] = c1
res["C1_settings"] = {"subsample": NSUB1, "masks": NC1}
json.dump(res, open(f"{OUT}/run_{LANG}.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
log("done")
