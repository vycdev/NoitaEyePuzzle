"""W763 main run for one book: eye (all starts and the 512 subsample), C1 shuffled masks (stage 1), C2 random decks
(512 subsample, full pipeline), C3 eye stage-1 survivors under control decks with the eye's masks, forced decode of
any eye join. Usage: python -I run.py OUT LANG"""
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
NC1 = int(os.environ.get("W763_NC1", "99"))
NC2 = int(os.environ.get("W763_NC2", "99"))
NC3 = int(os.environ.get("W763_NC3", "20"))
NS3 = int(os.environ.get("W763_NS3", "300"))
VCAP = int(os.environ.get("W763_VCAP", "0")) or None
os.makedirs(OUT, exist_ok=True)
t0 = time.time()


def log(*a):
    print(f"[{LANG} {time.time() - t0:7.1f}s]", *a, flush=True)


wires = L.load_wires()
decks = L.decks()
MP = W.all_maps(140)
bk = V.Book(LANG)
res = {"lang": LANG, "vocab": len(bk.vocab), "word_starts": int(len(bk.starts)), "book_chars": len(bk.text)}


def Lside(side, st):
    return V.SIDES[side][2] - st + 1


def summarize(r):
    """Compact per-run summary: stage 1 per side, per map stage 2/3, totals."""
    out = {"stage1": r["stage1"], "maps": {}}
    for m, mr in r["maps"].items():
        out["maps"][m] = {k: v for k, v in mr.items() if not k.startswith("kept")}
    tot = {}
    for side in ("E1", "E4", "E4x"):
        tot[f"s2_{side}_offsets_max"] = max(mr[side]["offsets"] for mr in r["maps"].values())
        tot[f"s2_{side}_offsets_sum"] = sum(mr[side]["offsets"] for mr in r["maps"].values())
    for js in ("E4", "E4x"):
        tot[f"join_{js}_pairs_sum"] = sum(mr["join_" + js]["pairs"] for mr in r["maps"].values())
        tot[f"join_{js}_base_pairs_sum"] = sum(mr["join_" + js]["base_pairs"] for mr in r["maps"].values())
        tot[f"join_{js}_maps_with_pairs"] = sum(mr["join_" + js]["pairs"] > 0 for mr in r["maps"].values())
        tot[f"join_{js}_capped"] = sum(mr["join_" + js]["capped"] for mr in r["maps"].values())
    out["totals"] = tot
    out["checks"] = r["checks"]
    return out


# ---------------------------------------------------------------- the 512 subsample (same indices in every frame)
SUB = {}
for side in V.SIDES:
    el = bk.eligible(Lside(side, 1))
    N = len(el)
    SUB[side] = [int(el[(i * (N - 1)) // 511]) for i in range(512)]
res["subsample_N"] = {side: int(len(bk.eligible(Lside(side, 1)))) for side in V.SIDES}

# ---------------------------------------------------------------- eye
EYE = {}
eye_out = {}
eye_kept = {}
for b, st in V.FRAMES:
    ys = V.ranks(decks[b], wires, st)
    masks = {s: V.fork_mask(ys, s, st) for s in V.SIDES}
    offs = {s: [int(o) for o in bk.eligible(Lside(s, st))] for s in V.SIDES}
    if os.environ.get("W763_EYE_LIMIT"):
        offs = {s: v[:int(os.environ["W763_EYE_LIMIT"])] for s, v in offs.items()}
    eng = V.Engine(bk, st)
    log("eye start", b, st)
    r = eng.run(masks, ys, MP, offs, check=True, keep=True, check_maps=("s9/W", "U"), vcap=VCAP, log=log)
    EYE[(b, st)] = (eng, masks, ys)
    key = f"{b}/c{st}"
    eye_out[key] = summarize(r)
    eye_out[key]["masks"] = {s: list(m) for s, m in masks.items()}
    eye_kept[key] = {m: {k: v for k, v in mr.items() if k.startswith("kept")} for m, mr in r["maps"].items()}
    rs = eng.run(masks, ys, MP, SUB, check=False)
    eye_out[key]["sub512"] = summarize(rs)
    log("eye", key, json.dumps(eye_out[key]["stage1"]), json.dumps(eye_out[key]["totals"]))
res["eye"] = eye_out

# ---------------------------------------------------------------- forced decode for any eye join
A = bk.A
vow = {bk.alpha.index(c) for c in bk.vow}
dec = []
for b, st in V.FRAMES:
    key = f"{b}/c{st}"
    eng, masks, ys = EYE[(b, st)]
    for mname, kept in eye_kept[key].items():
        for js in ("E4", "E4x"):
            for o1, o4, c1, c4, n, cp in kept.get("kept_" + js, []):
                ex1 = eng.excache[("E1", o1, masks["E1"])]
                ex4 = eng.excache[(js, o4, masks[js])]
                F, Fi = MP[mname]
                z = V.zs_for(ys, Fi, range(9))
                ent = set(V.base_entries(ex1, z[V.E1][:ex1.L])) | set(V.base_entries(ex4, z[V.E4][:ex4.L]))
                ent |= set(V.partner_entries(ex1, c1, z[V.W1][:ex1.L])) | set(V.partner_entries(ex4, c4, z[V.E5][:ex4.L]))
                assert V.consistent_sorted(list(ent))
                hz = {(h, zz): x for h, x, zz in ent}
                w1 = list(ex1.x)
                for clk, cand in zip(ex1.tclk, c1):
                    for k, v in zip(clk, cand):
                        w1[k] = v
                e5 = list(ex4.x)
                for clk, cand in zip(ex4.tclk, c4):
                    for k, v in zip(clk, cand):
                        e5[k] = v
                known = {V.E1: ex1.x, V.W1: w1, V.E2: ex1.x[:24 - st + 1], V.E4: ex4.x, V.E5: e5,
                         V.W4: ex4.x[:20 - st + 1], V.W2: [], V.E3: [], V.W3: []}
                forced = {L.PANELS[p]: V.decode_forced(hz, z[p], known[p], A, vow, bk.alpha) for p in range(9)}
                forced = {k: v for k, v in forced.items() if v}
                dec.append({"frame": key, "map": mname, "tier": js, "o1": o1, "o4": o4, "joint_variants": n,
                            "capped": bool(cp), "E1": bk.text[o1:o1 + ex1.L],
                            "W1": "".join(bk.alpha[c] for c in w1), "E4": bk.text[o4:o4 + ex4.L],
                            "E5": "".join(bk.alpha[c] for c in e5), "forced_continuations": forced,
                            "forced_letters": sum(len(v) for v in forced.values())})
# aggregate (the first 100 joins per frame, map and tier were decoded) and keep the 10 longest per frame
agg = {}
for d in dec:
    a = agg.setdefault(d["frame"], {"decoded_joins": 0, "with_forced": 0, "max_forced_letters": 0,
                                    "forced_letters_hist": {}})
    a["decoded_joins"] += 1
    a["with_forced"] += d["forced_letters"] > 0
    a["max_forced_letters"] = max(a["max_forced_letters"], d["forced_letters"])
    k = str(d["forced_letters"])
    a["forced_letters_hist"][k] = a["forced_letters_hist"].get(k, 0) + 1
res["eye_forced_decode"] = agg
res["eye_join_examples"] = []
for fr in agg:
    lst = sorted([d for d in dec if d["frame"] == fr], key=lambda d: -d["forced_letters"])[:10]
    res["eye_join_examples"] += lst
log("eye joins decoded", len(dec), json.dumps(agg))
json.dump(res, open(f"{OUT}/run_{LANG}.json", "w"), indent=1)

# ---------------------------------------------------------------- C2 random decks on the 512 subsample
ctrl = L.control_decks(NC2, seed=763)
c2 = {f"{b}/c{st}": [] for b, st in V.FRAMES}
same_mask = {f"{b}/c{st}": [] for b, st in V.FRAMES}
for i, cd in enumerate(ctrl):
    for b, st in V.FRAMES:
        B = cd[b]
        ys = V.ranks(B, wires, st)
        key = f"{b}/c{st}"
        if not V.opening_ok(ys, st):
            c2[key].append({"deck": i, "opening_ok": False})
            continue
        masks = {s: V.fork_mask(ys, s, st) for s in V.SIDES}
        eng = V.Engine(bk, st)
        r = eng.run(masks, ys, MP, SUB, check=(i < 3))
        s = summarize(r)
        c2[key].append({"deck": i, "opening_ok": True, "masks": {k: list(v) for k, v in masks.items()},
                        "stage1": s["stage1"], "totals": s["totals"],
                        "per_map": {m: {"E1": mr["E1"]["offsets"], "E4": mr["E4"]["offsets"],
                                        "E4x": mr["E4x"]["offsets"], "J4": mr["join_E4"]["pairs"],
                                        "J4x": mr["join_E4x"]["pairs"]} for m, mr in s["maps"].items()}})
        eye_masks = EYE[(b, st)][1]
        if masks["E1"] == eye_masks["E1"] and masks["E4"] == eye_masks["E4"]:
            same_mask[key].append(i)
    if i % 10 == 0:
        log("C2 deck", i)
res["C2"] = c2
res["C2_same_mask_decks"] = same_mask
json.dump(res, open(f"{OUT}/run_{LANG}.json", "w"), indent=1)

# ---------------------------------------------------------------- C3 eye stage-1 survivors under same-mask decks
c3 = {}
for b, st in V.FRAMES:
    key = f"{b}/c{st}"
    eng, masks, ys_eye = EYE[(b, st)]
    offs = {s: [ex.o for ex in eng.stage1_side(s, [int(o) for o in bk.eligible(Lside(s, st))], masks[s])[0]]
            for s in V.SIDES}
    r3 = random.Random(7633)
    offs = {s: sorted(r3.sample(v, min(NS3, len(v)))) for s, v in offs.items()}
    re = eng.run(masks, ys_eye, MP, offs, check=False)
    eye_row = {"deck": "eye"}
    for side in V.SIDES:
        eye_row[f"s2_{side}_sum"] = sum(mr[side]["offsets"] for mr in re["maps"].values())
    for js in ("E4", "E4x"):
        eye_row[f"join_{js}_pairs_sum"] = sum(mr["join_" + js]["pairs"] for mr in re["maps"].values())
        eye_row[f"join_{js}_base_pairs_sum"] = sum(mr["join_" + js]["base_pairs"] for mr in re["maps"].values())
    rows = [eye_row]
    for i in same_mask[key][:NC3]:
        B = ctrl[i][b]
        ys = V.ranks(B, wires, st)
        m2 = {s: V.fork_mask(ys, s, st) for s in V.SIDES}
        sides = ("E1", "E4", "E4x") if m2["E4x"] == masks["E4x"] else ("E1", "E4")
        e2 = V.Engine(bk, st, sides=sides)
        e2.s1cache, e2.excache = eng.s1cache, eng.excache
        r = e2.run(m2, ys, MP, offs, check=False)
        s = {"deck": i, "sides": list(sides)}
        for side in sides:
            s[f"s2_{side}_sum"] = sum(mr[side]["offsets"] for mr in r["maps"].values())
        for js in [x for x in ("E4", "E4x") if x in sides]:
            s[f"join_{js}_pairs_sum"] = sum(mr["join_" + js]["pairs"] for mr in r["maps"].values())
            s[f"join_{js}_base_pairs_sum"] = sum(mr["join_" + js]["base_pairs"] for mr in r["maps"].values())
        rows.append(s)
    c3[key] = {"n_offsets": {s: len(v) for s, v in offs.items()}, "decks": rows}
    log("C3", key, len(rows))
res["C3"] = c3
# ---------------------------------------------------------------- C1 shuffled masks (stage 1 only, all starts)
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


NSUB1 = int(os.environ.get("W763_NSUB1", "20000"))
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
json.dump(res, open(f"{OUT}/run_{LANG}.json", "w"), indent=1)

res["seconds"] = round(time.time() - t0, 1)
json.dump(res, open(f"{OUT}/run_{LANG}.json", "w"), indent=1)
log("done")
