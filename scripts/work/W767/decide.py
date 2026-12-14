"""W767 decision. Usage:
  python -I decide.py pre  <out.json> main0.json main1.json      # calibration, power, controls' code checks (no eye p)
  python -I decide.py eye  <out.json> main0.json main1.json eyes.json [rand*.json ...]
"""
import json
import random
import statistics
import sys
from collections import defaultdict

import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w767lib as L  # noqa: E402

STAGE, OUT = sys.argv[1], sys.argv[2]
FILES = sys.argv[3:5]
EYEF = sys.argv[5] if STAGE == "eye" else None
RANDF = sys.argv[6:] if STAGE == "eye" else []

rows = []
for f in FILES:
    rows += json.load(open(f))["rows"]
TAB = {}
for r in rows:
    TAB[(r["law"], (r["base"], r["lang"], r["frame"]), r["k"])] = r
LAWS = L.LAWS + L.CONTROLS
CELLS = defaultdict(list)
for (law, cell, k) in TAB:
    if cell not in CELLS[law]:
        CELLS[law].append(cell)
QIDX = {3: 0, 4: 1, 13: 2}
CPC = {}


_CUM = {}


def count_le(hist, Lv):
    key = id(hist)
    if key not in _CUM:
        arr = [0] * 41
        for x, v in hist.items():
            if x != "cens":
                arr[int(x)] += v
        for i in range(1, 41):
            arr[i] += arr[i - 1]
        _CUM[key] = (hist, arr)
    return _CUM[key][1][min(Lv, 40)]


def cpu(c, n):
    key = (c, n)
    if key not in CPC:
        CPC[key] = L.cp_upper(c, n)
    return CPC[key]


def F_of(tab, law, cell, Lv, Q, bound=True):
    """max over k <= min(L, 4) of (bound on) P(X_Q <= L | k); L None = censored -> 1."""
    if Lv is None:
        return 1.0
    best = 0.0
    for k in range(1, min(Lv, 4) + 1):
        m = tab[(law, cell, k)]["main"]
        c = count_le(m["hist"][str(Q)], Lv)
        v = cpu(c, m["n"]) if bound else (c / m["n"] if m["n"] else 1.0)
        best = max(best, v)
    return best


def p_cell(tab, law, cell, pattern, bound=True):
    T = 1.0
    Fs = []
    for Lv, Q in pattern:
        F = F_of(tab, law, cell, Lv, Q, bound)
        Fs.append(F)
        T *= F
    return L.fisher_bound(T), T, Fs


def p_law(tab, law, pattern, cells=None, bound=True):
    cells = cells or CELLS[law]
    best = None
    per = {}
    for cell in cells:
        p, T, Fs = p_cell(tab, law, cell, pattern, bound)
        per["/".join(cell)] = dict(p=p, T=T, F=Fs)
        if best is None or p > best:
            best = p
    return best, per


def verdict(p):
    return "excluded" if p < 0.001 else ("compatible" if p >= 0.05 else "poorly supported")


def packets_from(tuples_by_k, n, rng):
    """planted four-fork packets: fork f gets k uniform 1..4 and the next unused trial of that k."""
    ptr = {k: 0 for k in tuples_by_k}
    wraps = 0
    out = []
    for _ in range(n):
        pat = []
        for Lf, Q in L.EYE_FORKS:
            k = rng.randint(1, 4)
            pool = tuples_by_k[k]
            if ptr[k] >= len(pool):
                ptr[k] = 0
                wraps += 1
            t = pool[ptr[k]]
            ptr[k] += 1
            pat.append((t[QIDX[Q]], Q))
        out.append(pat)
    return out, wraps


def descriptive(law):
    out = {}
    for cell in CELLS[law]:
        d = {}
        for k in (1, 2, 3, 4):
            m = TAB[(law, cell, k)]["main"]
            h4 = m["hist"]["4"]
            xs = []
            for x, v in h4.items():
                xs += [999 if x == "cens" else int(x)] * v
            med = statistics.median(xs)
            d[k] = dict(n=m["n"], attempts=m["attempts"], redraws=m["attempts"] - m["n"],
                        median_X4=("cens" if med == 999 else med),
                        le4=count_le(h4, 4) / m["n"], cens4=h4.get("cens", 0) / m["n"],
                        run13=m["run13"] / m["n"], merged=(m["merged"] / m["moved_n"] if m["moved_n"] else None),
                        moved_mean=m["moved_mean"])
        out["/".join(cell)] = d
    return out


def summary_desc(law):
    d = descriptive(law)
    def rng_of(f):
        vals = [f(v) for v in d.values()]
        vals = [v for v in vals if v is not None]
        return (min(vals), max(vals)) if vals else None
    return dict(
        le4_k1=rng_of(lambda v: v[1]["le4"]), le4_k4=rng_of(lambda v: v[4]["le4"]),
        median_X4_k1=sorted(set(str(v[1]["median_X4"]) for v in d.values())),
        median_X4_k4=sorted(set(str(v[4]["median_X4"]) for v in d.values())),
        cens_k1=rng_of(lambda v: v[1]["cens4"]), run13_k1=rng_of(lambda v: v[1]["run13"]),
        run13_k4=rng_of(lambda v: v[4]["run13"]),
        moved_k1=rng_of(lambda v: v[1]["moved_mean"]), moved_k4=rng_of(lambda v: v[4]["moved_mean"]),
        merged_k4=rng_of(lambda v: v[4]["merged"]),
        redraw_share=rng_of(lambda v: sum(v[k]["redraws"] for k in v) / sum(v[k]["attempts"] for k in v)),
        min_n=min(v[k]["n"] for v in d.values() for k in v))


def stage_pre():
    res = {"menu": {"laws": L.LAWS, "controls": L.CONTROLS, "law_cells": sum(len(CELLS[l]) for l in L.LAWS),
                    "control_cells": sum(len(CELLS[l]) for l in L.CONTROLS)}}
    # calibration (cell's own p, stricter than corrected) and corrected
    cal = {}
    tot = tot_ex = tot_ex_corr = 0
    for law in LAWS:
        for cell in CELLS[law]:
            ci = TAB[(law, cell, 1)]["cell_index"]
            pools = {k: TAB[(law, cell, k)]["calib"]["tuples"] for k in (1, 2, 3, 4)}
            pk, wraps = packets_from(pools, 200, random.Random(767900 + ci))
            ex = ex_corr = 0
            for pat in pk:
                p, _, _ = p_cell(TAB, law, cell, pat)
                ex += p < 0.001
                pc, _ = p_law(TAB, law, pat)
                ex_corr += pc < 0.001
            cal["%s|%s" % (law, "/".join(cell))] = dict(packets=200, excl_own_cell=ex, excl_corrected=ex_corr,
                                                         wraps=wraps)
            tot += 200
            tot_ex += ex
            tot_ex_corr += ex_corr
    worst = max(v["excl_own_cell"] for v in cal.values()) / 200
    res["calibration"] = dict(cells=cal, total=tot, excl_own=tot_ex, excl_corrected=tot_ex_corr,
                              worst_cell_share=worst,
                              passes=(worst <= 0.01 and tot_ex / tot <= 0.002))
    # power: truth SD0 / RT main tuples, 1,000 packets per language (base D)
    power = {}
    for truth in ("SD0", "RT"):
        for lang in ("en", "fi"):
            cell = ("D", lang, "c1")
            pools = {k: TAB[(truth, cell, k)]["main"]["tuples"] for k in (1, 2, 3, 4)}
            pk, wraps = packets_from(pools, 1000, random.Random(767950 + (truth == "RT") * 10 + (lang == "fi")))
            ex = {}
            for law in LAWS:
                n_ex = 0
                for pat in pk:
                    pc, _ = p_law(TAB, law, pat)
                    n_ex += pc < 0.001
                ex[law] = n_ex / len(pk)
            power["%s|%s" % (truth, lang)] = dict(packets=len(pk), wraps=wraps, exclusion_share=ex)
            print("power", truth, lang, {k: round(v, 3) for k, v in ex.items()}, flush=True)
    res["power"] = power
    res["threshold"] = dict(T_needed_for_p_lt_001=solve_T(0.001), geo_mean_F=solve_T(0.001) ** 0.25)
    res["descriptive"] = {law: summary_desc(law) for law in LAWS}
    res["descriptive_full"] = {law: descriptive(law) for law in LAWS}
    json.dump(res, open(OUT, "w"), indent=1)
    print("calibration", res["calibration"]["total"], res["calibration"]["excl_own"],
          res["calibration"]["excl_corrected"], res["calibration"]["worst_cell_share"],
          res["calibration"]["passes"])
    for law in LAWS:
        print(law, res["descriptive"][law])


def solve_T(target):
    lo, hi = 1e-30, 1.0
    for _ in range(200):
        mid = (lo * hi) ** 0.5
        if L.fisher_bound(mid) < target:
            lo = mid
        else:
            hi = mid
    return lo


def m18_G(tab, law, cell, m18eye, bound=True):
    best = 0.0
    for k in (1, 2, 3, 4):
        m = tab[(law, cell, k)]["main"]
        c = sum(v for x, v in m["m18_hist"].items() if int(x) >= m18eye)
        v = cpu(c, m["n"]) if bound else c / m["n"]
        best = max(best, v)
    return best


def stage_eye():
    eyes = json.load(open(EYEF))
    pattern = [tuple(x) for x in eyes["LQ"]]
    assert pattern == L.EYE_FORKS
    m18eye = eyes["m18_E4E5_c25_42"]
    res = dict(pattern=pattern, m18_eye=m18eye, laws={})
    for law in LAWS:
        pc, per = p_law(TAB, law, pattern)
        pp, perp = p_law(TAB, law, pattern, bound=False)
        g = max(m18_G(TAB, law, cell, m18eye) for cell in CELLS[law])
        gp = max(m18_G(TAB, law, cell, m18eye, bound=False) for cell in CELLS[law])
        res["laws"][law] = dict(corrected_p=pc, verdict=verdict(pc), point_corrected_p=pp, cells=per,
                                cells_point=perp, card_count_G=g, card_count_point=gp,
                                card_count_strained=(g < 0.001) if law in L.SINGLE_SWAP else None)
        print("%-10s p=%.3g (%s) point=%.3g  G=%.3g point=%.3g" % (law, pc, verdict(pc), pp, g, gp), flush=True)
    # random-deck packets
    rd = {}
    for f in RANDF:
        j = json.load(open(f))
        tab = {}
        for r in j["rows"]:
            tab[(r["law"], (r["base"], r["lang"], r["frame"]), r["k"])] = r
        cells = defaultdict(list)
        for (law, cell, k) in tab:
            if cell not in cells[law]:
                cells[law].append(cell)
        rd[j["deck"]] = {}
        for law in cells:
            pc, _ = p_law(tab, law, pattern, cells=cells[law])
            g = max(m18_G(tab, law, cell, m18eye) for cell in cells[law])
            rd[j["deck"]][law] = dict(p=pc, verdict=verdict(pc), G=g)
    res["random_deck"] = rd
    # same restricted to D-base cells for comparison
    res["D_only"] = {law: p_law(TAB, law, pattern, cells=[c for c in CELLS[law] if c[0] == "D"])[0] for law in LAWS}
    json.dump(res, open(OUT, "w"), indent=1)


if __name__ == "__main__":
    stage_pre() if STAGE == "pre" else stage_eye()
