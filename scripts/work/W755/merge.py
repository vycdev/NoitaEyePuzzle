"""W755: merge the two language runs and apply the fixed rule. Usage: python -I merge.py OUT"""
import json
import sys

import numpy as np

OUT = sys.argv[1]
RULES = ("VC", "VC2", "SUF", "L2D")
DEPTHS = (4, 6, 8, 12)
R = {lg: json.load(open(f"{OUT}/run_{lg}.json")) for lg in ("EN27", "FI30")}
summary = {}
for rule in RULES:
    for d in DEPTHS:
        key = f"{rule}/d{d}"
        cells = {f"{lg}/{k}": v for lg in R for k, v in R[lg]["eye_cells"].items() if k.startswith(key + "/")}
        assert len(cells) == 16
        joints = [v["joint"] for v in cells.values()]
        plants = R["EN27"]["plants"][key] + R["FI30"]["plants"][key]
        assert len(plants) == 40
        pj = np.array([p["joint"] for p in plants])
        eye_clause = max(joints) <= .001
        low_plants = int((pj <= .001).sum())
        if eye_clause and low_plants <= 1:
            verdict = "poorly supported"
        elif eye_clause:
            verdict = "UNCLEAR (plants also low)"
        else:
            verdict = "fits cheaply in some cell"
        nulls = {}
        for nm in ("random_decks", "shuffled_glyphs"):
            reps = np.maximum(np.array(R["EN27"]["null_rep_max"][nm][key]), np.array(R["FI30"]["null_rep_max"][nm][key]))
            nulls[nm] = {"n_meet_eye_clause": int((reps <= .001).sum()), "of": len(reps),
                         "median_max_joint": float(np.median(reps)), "max_max_joint": float(reps.max())}
        best = max(cells, key=lambda k: cells[k]["joint"])
        summary[key] = {
            "verdict": verdict,
            "eye_max_joint": max(joints), "eye_max_cell": best, "eye_min_joint": min(joints),
            "eye_max_repeat_alone": max(v["repeat_alone"] for v in cells.values()),
            "eye_max_fork_alone": max(v["fork_alone"] for v in cells.values()),
            "eye_max_zero_merge": max(v["zero_merge"] for v in cells.values()),
            "eye_max_zero_merge_and_repeat_pass": max(v["zero_merge_and_repeat_pass"] for v in cells.values()),
            "eye_min_merges": min((v["merges_min"] for v in cells.values() if v["merges_min"] is not None), default=None),
            "eye_max_reject": max(v["reject"] for v in cells.values()),
            "plants_low": low_plants, "plants_n": 40,
            "plants_joint_median": float(np.median(pj)), "plants_joint_min": float(pj.min()),
            "plants_le_eye_max": int((pj <= max(joints)).sum()),
            "plants_repeat_alone_median": float(np.median([p["repeat_alone"] for p in plants])),
            "plants_fork_alone_median": float(np.median([p["fork_alone"] for p in plants])),
            "plants_E_median": float(np.median([p["E"] for p in plants])),
            "plants_R_true_median": float(np.median([p["R_true"] for p in plants])),
            "nulls": nulls,
        }
json.dump(summary, open(f"{OUT}/summary.json", "w"), indent=1)
hdr = ("rule", "verdict", "eyeMaxJ", "eyeMaxRep", "eyeMaxFork", "eyeMax0m", "minMrg", "plLow", "plMedJ", "plMedRep",
       "plMedFork", "nullA", "nullB")
print("\t".join(hdr))
for k, v in summary.items():
    print("\t".join(str(x) for x in (k, v["verdict"], f"{v['eye_max_joint']:.2e}", f"{v['eye_max_repeat_alone']:.4f}",
                                      f"{v['eye_max_fork_alone']:.2e}", f"{v['eye_max_zero_merge']:.4f}",
                                      v["eye_min_merges"], v["plants_low"], f"{v['plants_joint_median']:.2e}",
                                      f"{v['plants_repeat_alone_median']:.3f}", f"{v['plants_fork_alone_median']:.2e}",
                                      v["nulls"]["random_decks"]["n_meet_eye_clause"],
                                      v["nulls"]["shuffled_glyphs"]["n_meet_eye_clause"])))
