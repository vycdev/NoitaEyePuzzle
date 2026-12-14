"""W759 merge: eye cells vs 99 random-deck nulls. Usage: python -I merge.py OUTDIR"""
import json
import statistics
import sys
from pathlib import Path


def main():
    out = Path(sys.argv[1])
    eye = json.loads((out / "eye_cells.json").read_text())
    null = json.loads((out / "null_0_99.json").read_text())
    decks = sorted(null, key=int)
    nd = len(decks)
    summ = {"cells": len(eye), "null_decks": nd, "eye_status": {}, "null_status": {}, "null_cells_with_survivors": 0,
            "eye_deepest": {}, "rank_hist": {}, "extreme": []}
    ranks = []
    for i, r in enumerate(eye):
        summ["eye_status"][r["status"]] = summ["eye_status"].get(r["status"], 0) + 1
        nds = [null[k][i][1] for k in decks]
        for k in decks:
            s = null[k][i][0]
            summ["null_status"][s] = summ["null_status"].get(s, 0) + 1
        if any(null[k][i][3] for k in decks):
            summ["null_cells_with_survivors"] += 1
        ge = sum(1 for x in nds if x >= r["deepest"])
        rank = (1 + ge) / (nd + 1)   # upper-tail rank of the eye's deepest decode
        ranks.append((rank, i, r["deepest"], max(nds), statistics.median(nds)))
    (out / "null_cells.json").write_text(json.dumps(
        {"columns": ["cell", "variant", "eye_deepest", "null_max_deepest", "null_median_deepest",
                     "null_decks_at_or_above_eye", "null_empty_decks"],
         "rows": [[eye[i]["cell"], eye[i]["variant"], d, m, med, round(rk * (nd + 1) - 1),
                   sum(1 for k in decks if null[k][i][0] == "E")] for rk, i, d, m, med in ranks]},
        separators=(",", ":")))
    ranks.sort()
    summ["extreme"] = [{"cell": eye[i]["cell"], "variant": eye[i]["variant"], "eye_deepest": d, "null_max": m,
                        "null_median": med, "upper_rank": round(rk, 4)} for rk, i, d, m, med in ranks[:12]]
    for lo, hi in ((0, .011), (.011, .051), (.051, .25), (.25, .5), (.5, 1.01)):
        summ["rank_hist"][f"{lo}-{hi}"] = sum(1 for x in ranks if lo <= x[0] < hi)
    ed = [r["deepest"] for r in eye]
    summ["eye_deepest"] = {"min": min(ed), "median": statistics.median(ed), "max": max(ed)}
    alln = [null[k][i][1] for k in decks for i in range(len(eye))]
    summ["null_deepest"] = {"min": min(alln), "median": statistics.median(alln), "max": max(alln)}
    # per arm: eye max deepest vs null max deepest
    arms = {}
    for i, r in enumerate(eye):
        num = r["cell"].split("/")[6]
        key = num + "/" + r["variant"]
        a = arms.setdefault(key, [0, 0])
        a[0] = max(a[0], r["deepest"])
        a[1] = max(a[1], max(null[k][i][1] for k in decks))
    summ["arm_max_deepest_eye_vs_null"] = arms
    (out / "summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
