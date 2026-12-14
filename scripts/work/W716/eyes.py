"""W716 eye run: scattered-alphabet union obstruction over 48 machines x L = 1..41 x limits 37 / 30 / 27.

Run only after controls.py passes. Writes eye_cells.json (every cell) and eye_summary.json.
"""
import json
import sys
import time

import numpy as np

from w701lib import (FRAMES, SHORT, decode, encrypt, load_messages, load_trigrams, payload, shuffle, start_deck,
                     y_stream, y_stream_inv)
from w716lib import (M, _bits, minimal_options, options_affine, options_direct, pick_fix, popcount, pres_to_int_masks,
                     search_A, search_B, translation_symmetric)

t0 = time.time()
msgs = load_messages("messages.json")
assert msgs == load_trigrams("trigrams.csv")
D9, _ = shuffle(9)
D, _ = shuffle(82)
assert D9[74:] == [m[0] for m in msgs] == D[74:]
DECKS = {"D9": D9, "D": D}
MACHINES = [(b, f, u, sg, k) for b in ("D9", "D") for f in ("F2", "F3") for u in (0, 1)
            for sg in (1, -1) for k in ("KX", "KY", "KXY")]
LIMITS = (37, 30, 27)
CPU_BUDGET = 25 * 60  # seconds per implementation
cpu = {"A": 0.0, "B": 0.0}


def mname(mc):
    b, f, u, sg, k = mc
    return f"{b}/{f}/U{u}/{'+' if sg == 1 else '-'}/{k}"


def pair_exclusion(masks, A, m=M):
    """True if some pair of chains alone has no jointly legal choice (only options <= A)."""
    fams = []
    for row in masks:
        kept, _ = minimal_options(row, A)
        if not kept:
            return None
        fams.append(_bits(kept, m))
    cnt = [f.sum(axis=1) for f in fams]
    for a in range(len(fams)):
        for b in range(a + 1, len(fams)):
            inter = fams[a] @ fams[b].T
            if not ((cnt[a][:, None] + cnt[b][None, :] - inter) <= A).any():
                return [a, b]
    return False


def subset_pass(masks, A, sym):
    """Second pass for capped cells: a contradiction on a subset of chains closes the cell."""
    L = len(masks)
    if L <= 12:
        return None
    mins = [min(popcount(v) for v in row) for row in masks]
    subsets = [sorted(sorted(range(L), key=lambda j: (-mins[j], j))[:12])]
    subsets += [list(range(s0, s0 + 12)) for s0 in range(L - 11)]
    tried = 0
    for sub in subsets:
        tried += 1
        sm = [masks[j] for j in sub]
        ra = search_A(sm, A, fix=pick_fix(sm, A) if sym else None)
        if ra.verdict == "REJECT":
            rb = search_B(sm, A, fix=0 if sym else None)
            return {"subset": sub, "tried": tried, "reason_A": ra.reason, "ext_A": ra.ext, "verdict_B": rb.verdict,
                    "ext_B": rb.ext}
    return {"subset": None, "tried": tried}


ystreams = {}
opening = {}
for bname, B in DECKS.items():
    for frame in ("F2", "F3"):
        for rot in (0, 1):
            ys_all = []
            for msg in msgs:
                deck = start_deck(B, msg, frame)
                c = payload(msg, frame)
                ys, f = y_stream(deck, c, rot)
                ys2, f2 = y_stream_inv(deck, c, rot)
                assert ys == ys2 and f is None and f2 is None, "top read"
                ys_all.append(ys)
            pays = [payload(mm, frame) for mm in msgs]
            bad = 0
            for a in range(9):
                for b in range(a + 1, 9):
                    n = 0
                    while n < min(len(pays[a]), len(pays[b])) and pays[a][n] == pays[b][n]:
                        n += 1
                    bad += ys_all[a][:n] != ys_all[b][:n]
            opening[f"{bname}/{frame}/U{rot}"] = {"opening_disagreements": bad}
            ystreams[bname, frame, rot] = ys_all
print("y streams ok", opening, round(time.time() - t0, 1), flush=True)

cells = []
feasible = []
for mc in MACHINES:
    bname, frame, rot, sign, key = mc
    ys_all = ystreams[bname, frame, rot]
    for L in range(1, 42):
        pres = options_direct(ys_all, L, sign, key)
        masks = pres_to_int_masks(pres)
        assert masks == options_affine(ys_all, L, sign, key), "masks differ"
        sizes = np.array([[popcount(v) for v in row] for row in masks])
        rec = {"machine": mname(mc), "L": L,
               "chain_min_size": sizes.min(axis=1).tolist(),
               "best_single_bound": int(sizes.min(axis=1).max())}
        inherited = None
        for A in LIMITS:
            single = int((sizes.min(axis=1) > A).sum())
            r = {"single_excluded_chains": single}
            if inherited is not None:
                r.update({"verdict": "REJECT", "reason": f"inherited from {inherited}"})
                rec[str(A)] = r
                continue
            if cpu["A"] > CPU_BUDGET:
                r.update({"verdict": "UNKNOWN", "reason": "cpu budget A"})
                rec[str(A)] = r
                continue
            ta = time.process_time()
            sym = translation_symmetric(sign, key)
            ra = search_A(masks, A, fix=pick_fix(masks, A) if sym else None)
            cpu["A"] += time.process_time() - ta
            r.update({"pinned": sym, "verdict": ra.verdict, "reason": ra.reason, "ext_A": ra.ext, "pair_entries": ra.pair_entries,
                      "depth_A": ra.depth})
            if cpu["B"] <= CPU_BUDGET:
                tb = time.process_time()
                rb = search_B(masks, A, fix=0 if sym else None)
                cpu["B"] += time.process_time() - tb
                r.update({"verdict_B": rb.verdict, "reason_B": rb.reason, "ext_B": rb.ext, "depth_B": rb.depth})
                if rb.verdict != "UNKNOWN" and ra.verdict != "UNKNOWN" and rb.verdict != ra.verdict:
                    print("DISAGREEMENT", mname(mc), L, A, ra.as_dict(), rb.as_dict(), flush=True)
                    json.dump(cells, open("eye_cells_partial.json", "w"))
                    sys.exit(2)
            else:
                r.update({"verdict_B": "UNKNOWN", "reason_B": "cpu budget B"})
            if ra.verdict == "UNKNOWN":
                ta = time.process_time()
                sp = subset_pass(masks, A, sym)
                cpu["A"] += time.process_time() - ta
                r["subset_pass"] = sp
                if sp and sp["subset"] is not None:
                    r["verdict"] = "REJECT"
                    r["reason"] = "subset" if sp["verdict_B"] == "REJECT" else "subset (A only)"
            if r["verdict"] == "REJECT" and single == 0:
                r["pair_exclusion"] = pair_exclusion(masks, A)
            if ra.verdict == "FEASIBLE":
                primer = [masks[j].index(s) for j, s in enumerate(ra.solution)]
                r["primer"] = primer
                feasible.append((mc, L, A, primer))
            rec[str(A)] = r
            if r["verdict"] == "REJECT":
                inherited = A
        cells.append(rec)
    v37 = [c["37"]["verdict"] for c in cells if c["machine"] == mname(mc)]
    print(mname(mc), "37:", {v: v37.count(v) for v in set(v37)}, "cpuA", round(cpu["A"]), "cpuB", round(cpu["B"]),
          round(time.time() - t0, 1), flush=True)

# ---------- feasible cells (if any): decode, re-encrypt, display ----------
feas_out = []
for mc, L, A, primer in feasible:
    bname, frame, rot, sign, key = mc
    ys_all = ystreams[bname, frame, rot]
    xs_all = [decode(ys, primer, sign, key) for ys in ys_all]
    ok = all(encrypt(start_deck(DECKS[bname], msgs[i], frame), xs, primer, sign, key, rot) == payload(msgs[i], frame)
             for i, xs in enumerate(xs_all))
    used = sorted(set(x for xs in xs_all for x in xs))
    feas_out.append({"machine": mname(mc), "L": L, "A": A, "primer": primer, "reencrypt": ok, "ranks_used": used,
                     "xs": xs_all})

summary = {"cells": len(cells), "machines": len(MACHINES), "lengths": "1..41",
           "cpu_seconds": {k: round(v, 1) for k, v in cpu.items()}, "seconds": round(time.time() - t0, 1),
           "feasible": len(feasible), "opening": opening}
for A in LIMITS:
    vs = [c[str(A)]["verdict"] for c in cells]
    summary[f"verdicts_{A}"] = {v: vs.count(v) for v in sorted(set(vs))}
    vb = [c[str(A)].get("verdict_B", "inherited") for c in cells]
    summary[f"verdicts_B_{A}"] = {v: vb.count(v) for v in sorted(set(vb))}
    rs = [c[str(A)]["reason"] for c in cells]
    summary[f"reasons_{A}"] = {v: rs.count(v) for v in sorted(set(rs))}
json.dump(cells, open("eye_cells.json", "w"))
json.dump({"summary": summary, "feasible": feas_out}, open("eye_summary.json", "w"), indent=1)
print(json.dumps(summary, indent=1))
