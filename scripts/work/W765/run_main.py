"""W765 main run: eye counts, null 1 (decks), null 2 (relabelled), plants, decision. Seeds fixed (765)."""
import json
import os
import random
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w765lib as L  # noqa: E402
import w721lib  # noqa: E402

t0 = time.time()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)
NNULL = int(os.environ.get("W765_NNULL", "9999"))
NPLANT = int(os.environ.get("W765_NPLANT", "200"))
NREL = 99

eyes = L.load_eyes()
DK = L.decks()
FRAMES = {"c1": 1, "c3": 3}
pk = L.Packet(eyes)
res = {"n_cells": {k: int(v) for k, v in (("other", (~pk.win).sum()), ("window", pk.win.sum()), ("all", len(pk.win)))}}

# ---------------------------------------------------------------- eye statistics + independent checks
eye = {}
for dn, B in DK.items():
    for fn, st in FRAMES.items():
        s, R = L.stats_one(B, eyes, st, check_explicit=True)
        Rp = [L.ranks_pos(B, m, st) for m in eyes]
        assert all(R[p] == Rp[p] for p in range(9))
        for p, m in enumerate(eyes):
            ys, _ = w721lib.y_sd(B, m, st)
            assert ys == [R[p][c] for c in range(st, len(m))]
        v = pk.stats_many(np.array([L.inv(B)]))
        for k in ("other", "window", "all"):
            assert v[k]["K_rank"][0] == s[k]["K_rank"] and v[k]["X"][0] == s[k]["X"] and v[k]["K_glyph"] == s[k]["K_glyph"]
        hist = L.class_hist(R, eyes, L.eligible_by_c(eyes))
        eye[dn + "/" + fn] = {k: {kk: s[k][kk] for kk in ("K_glyph", "K_rank", "X", "n_cells", "x_cells")} for k in s}
        eye[dn + "/" + fn]["class_hist"] = hist
# frame alias check (ranks at c>=3 identical)
for dn, B in DK.items():
    for m in eyes:
        a, b = L.ranks_explicit(B, m, 1), L.ranks_explicit(B, m, 3)
        assert all(a[c] == b[c] for c in b)
res["eye"] = eye
print("eye done", time.time() - t0, flush=True)

# ---------------------------------------------------------------- null 1
rng = np.random.default_rng(765)
D = DK["D"]
head = np.array(D[:74])
perms_h = np.empty((NNULL, 83), dtype=np.int64)
for i in range(NNULL):
    perms_h[i, :74] = rng.permutation(head)
    perms_h[i, 74:] = D[74:]
perms_u = np.empty((NNULL, 83), dtype=np.int64)
for i in range(NNULL):
    perms_u[i] = rng.permutation(83)


def posM_of(perms):
    pos = np.empty_like(perms)
    idx = np.arange(83)
    for i in range(perms.shape[0]):
        pos[i, perms[i]] = idx
    return pos


posH, posU = posM_of(perms_h), posM_of(perms_u)
# explicit check of the vectorised ranks on 200 null decks (100 of each)
for i in list(range(100)):
    for perms in (perms_h, perms_u):
        B = list(perms[i])
        s, _ = L.stats_one(B, eyes, 3, check_explicit=True)
        v = pk.stats_many(posM_of(perms[i:i + 1]))
        for k in ("other", "window", "all"):
            assert v[k]["K_rank"][0] == s[k]["K_rank"] and v[k]["X"][0] == s[k]["X"]
nullH = pk.stats_many(posH)
nullU = pk.stats_many(posU)
print("null1 done", time.time() - t0, flush=True)


def summ(a):
    a = np.asarray(a)
    q = np.percentile(a, [2.5, 5, 50, 95, 97.5, 99])
    return {"mean": float(a.mean()), "sd": float(a.std()), "q2.5": float(q[0]), "q5": float(q[1]), "median": float(q[2]),
            "q95": float(q[3]), "q97.5": float(q[4]), "q99": float(q[5]), "min": int(a.min()), "max": int(a.max())}


res["null1"] = {}
for nm, nv in (("head", nullH), ("uniform", nullU)):
    res["null1"][nm] = {k: {"K_rank": summ(nv[k]["K_rank"]), "X": summ(nv[k]["X"])} for k in nv}

# p values and Holm (8 tests per null variant), primary = other cells; also secondary arms
pv = {}
for arm in ("other", "window", "all"):
    pv[arm] = {}
    for nm, nv in (("head", nullH), ("uniform", nullU)):
        raw = {}
        for dn in DK:
            for fn in FRAMES:
                e = eye[dn + "/" + fn][arm]
                for st in ("K_rank", "X"):
                    raw[(dn, fn, st)] = (1 + int((nv[arm][st] >= e[st]).sum())) / (NNULL + 1)
        keys = sorted(raw, key=lambda k: raw[k])
        m = len(keys)
        holm, run = {}, 0.0
        for i, k in enumerate(keys):
            run = max(run, min(1.0, (m - i) * raw[k]))
            holm[k] = run
        pv[arm][nm] = {"/".join(k): {"p": raw[k], "holm": holm[k]} for k in raw}
res["pvalues"] = pv

# ---------------------------------------------------------------- null 2: relabelled packets
prng = random.Random(765)
rel = {dn: {arm: {"K_rank": [], "X": []} for arm in ("other", "window", "all")} for dn in DK}
for r in range(NREL):
    perm = list(range(83))
    prng.shuffle(perm)
    pkt = [[m[0]] + [perm[v] for v in m[1:]] for m in eyes]
    pr = L.Packet(pkt)
    assert np.array_equal(pr.win, pk.win) and len(pr.cells) == len(pk.cells)
    for dn, B in DK.items():
        v = pr.stats_many(np.array([L.inv(B)]))
        for arm in v:
            rel[dn][arm]["K_rank"].append(int(v[arm]["K_rank"][0]))
            rel[dn][arm]["X"].append(int(v[arm]["X"][0]))
res["null2"] = {dn: {arm: {st: summ(rel[dn][arm][st]) for st in ("K_rank", "X")} for arm in rel[dn]} for dn in rel}
print("null2 done", time.time() - t0, flush=True)

# ---------------------------------------------------------------- plants
plants = {}
ratio = {}
for dn, B in DK.items():
    posB = np.array([L.inv(B)])
    for fn, st in FRAMES.items():
        for lang in ("EN27", "FI30"):
            for h in (1, 2, 3):
                hh = h if not (lang == "FI30" and h == 3) else "all"
                vals = {arm: {"K_rank": [], "X": [], "K_glyph": []} for arm in ("other", "window", "all")}
                eqr, neqg = 0, 0
                for _ in range(NPLANT):
                    pkt = L.plant_packet(prng, lang, hh, B, eyes, st)
                    pp = L.Packet(pkt)
                    v = pp.stats_many(posB)
                    for arm in v:
                        vals[arm]["K_rank"].append(int(v[arm]["K_rank"][0]))
                        vals[arm]["X"].append(int(v[arm]["X"][0]))
                        vals[arm]["K_glyph"].append(int(v[arm]["K_glyph"]))
                    eqr += int(v["other"]["K_rank"][0])
                    neqg += int(v["other"]["X"][0])
                key = "%s/%s/%s/h%s" % (dn, fn, lang, hh)
                plants[key] = {arm: {s2: summ(vals[arm][s2]) for s2 in vals[arm]} for arm in vals}
                ratio[key] = neqg / max(1, eqr)
        print("plants", dn, fn, time.time() - t0, flush=True)
# explicit re-check of plant ranks on a few packets
for _ in range(5):
    pkt = L.plant_packet(prng, "EN27", 1, DK["D"], eyes, 1)
    s, _ = L.stats_one(DK["D"], pkt, 1, check_explicit=True)
    v = L.Packet(pkt).stats_many(np.array([L.inv(DK["D"])]))
    assert v["all"]["K_rank"][0] == s["all"]["K_rank"] and v["all"]["X"][0] == s["all"]["X"]
res["plants"] = plants
res["plant_unequal_glyph_share_of_equal_ranks"] = ratio

# ---------------------------------------------------------------- decision (fixed before running)
dec = {"cells": {}}
lead_any = False
nothing_all = True
for dn in DK:
    for fn in FRAMES:
        e = eye[dn + "/" + fn]["other"]
        cell = {}
        holm_ok = all(pv["other"][nm]["%s/%s/%s" % (dn, fn, st)]["holm"] <= 0.001 for nm in ("head", "uniform") for st in ("K_rank", "X"))
        x_gt_null2 = e["X"] > np.percentile(rel[dn]["other"]["X"], 99)
        bands = {lang: (plants["%s/%s/%s/h1" % (dn, fn, lang)]["other"]["K_rank"]["q5"], plants["%s/%s/%s/h1" % (dn, fn, lang)]["other"]["K_rank"]["q95"]) for lang in ("EN27", "FI30")}
        in_band = any(lo <= e["K_rank"] <= hi for lo, hi in bands.values())
        below_all = all(e["K_rank"] < lo for lo, hi in bands.values())
        in95 = all(res["null1"][nm]["other"][st]["q2.5"] <= e[st] <= res["null1"][nm]["other"][st]["q97.5"] for nm in ("head", "uniform") for st in ("K_rank", "X"))
        lead = holm_ok and x_gt_null2 and in_band
        lead_any |= lead
        nothing_all &= in95 and below_all
        cell.update(holm_ok=holm_ok, x_gt_null2_q99=bool(x_gt_null2), null2_q99=float(np.percentile(rel[dn]["other"]["X"], 99)),
                    h1_bands=bands, in_h1_band=in_band, below_all_h1_q5=below_all, inside_null1_95=in95, lead=lead)
        # smallest h whose 5-95% band reaches the eyes
        reach = None
        for h in ("1", "2", "3"):
            hit = []
            for lang in ("EN27", "FI30"):
                hh = h if not (lang == "FI30" and h == "3") else "all"
                b = plants["%s/%s/%s/h%s" % (dn, fn, lang, hh)]["other"]["K_rank"]
                hit.append((lang, b["q5"] <= e["K_rank"] <= b["q95"] or e["K_rank"] > b["q95"]))
            if any(x for _, x in hit) and reach is None:
                reach = (h, hit)
        cell["smallest_h_reaching"] = reach
        dec["cells"][dn + "/" + fn] = cell
dec["verdict"] = "LEAD" if lead_any else ("NOTHING" if nothing_all else "UNCLEAR")
res["decision"] = dec
res["seconds"] = time.time() - t0
json.dump(res, open(os.path.join(OUT, "main.json"), "w"), indent=1, default=lambda o: o if not isinstance(o, (np.integer, np.bool_)) else o.item())
print("verdict", dec["verdict"], time.time() - t0)
