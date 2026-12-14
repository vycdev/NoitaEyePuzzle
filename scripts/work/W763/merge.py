"""W763: merge both books into summary.json and print the tables used in the note. Usage: python -I merge.py OUT"""
import json
import sys

import numpy as np

OUT = sys.argv[1]
R = {lang: json.load(open(f"{OUT}/run_{lang}.json", encoding="utf-8")) for lang in ("EN27", "FI30")}
FR = ["D9/c1", "D9/c3", "D/c1", "D/c3"]
S = {}
print("== stage 1 (all eligible word starts, eye masks)")
for lang, r in R.items():
    for fr in FR:
        s1 = r["eye"][fr]["stage1"]
        row = {side: {"ok": v["ok"], "n": v["n_offsets"], "pct": round(100 * v["ok"] / v["n_offsets"], 2),
                      "space": v["space"], "noword": v["noword"], "variants": v["variants"]} for side, v in s1.items()}
        S[f"{lang}/{fr}/stage1"] = row
        print(lang, fr, {k: (v["ok"], v["pct"], v["variants"]) for k, v in row.items()})
print("== stage 2/3 per map (eye, all starts): min-max over 13 maps")
for lang, r in R.items():
    for fr in FR:
        mp = r["eye"][fr]["maps"]
        d = {}
        for side in ("E1", "E4", "E4x"):
            v = [m[side]["offsets"] for m in mp.values()]
            d[f"s2_{side}"] = (min(v), max(v))
        for js in ("E4", "E4x"):
            v = [m["join_" + js]["pairs"] for m in mp.values()]
            vb = [m["join_" + js]["base_pairs"] for m in mp.values()]
            vv = [m["join_" + js]["variant_pairs"] for m in mp.values()]
            d[f"join_{js}"] = (min(v), max(v), sum(v))
            d[f"join_{js}_base"] = (min(vb), max(vb))
            d[f"join_{js}_variant_pairs_sum"] = sum(vv)
            d[f"join_{js}_capped"] = sum(m["join_" + js]["capped"] for m in mp.values())
            n1 = [m["E1"]["offsets"] for m in mp.values()]
            n4 = [m[js]["offsets"] for m in mp.values()]
            d[f"join_{js}_base_frac_of_offset_pairs"] = round(sum(vb) / max(1, sum(a * b for a, b in zip(n1, n4))), 5)
            vc = [m["join_" + js].get("variant_checked_pairs", m["join_" + js]["base_pairs"]) for m in mp.values()]
            d[f"join_{js}_variant_ok_frac_of_checked"] = round(sum(v) / max(1, sum(vc)), 4)
        S[f"{lang}/{fr}/eye_maps"] = d
        print(lang, fr, d)
print("== C1 shuffled masks (stage 1 on 10,000 evenly spaced starts)")
for lang, r in R.items():
    for k, v in r.get("C1", {}).items():
        S[f"{lang}/C1/{k}"] = {x: v[x] for x in ("eye_ok", "n_starts", "rank_ge_inclusive", "control_median",
                                                  "control_max", "control_zero")}
        print(lang, k, S[f"{lang}/C1/{k}"])
print("== C2 random decks, 512 subsample: join pairs summed over 13 maps")
for lang, r in R.items():
    for fr in FR:
        eye = r["eye"][fr]["sub512"]["totals"]
        e1 = r["eye"][fr]["sub512"]["stage1"]
        rows = [x for x in r.get("C2", {}).get(fr, []) if x.get("opening_ok")]
        out = {"decks_ok": len(rows), "decks_opening_fail": len(r.get("C2", {}).get(fr, [])) - len(rows)}
        for key in ("join_E4_pairs_sum", "join_E4x_pairs_sum", "s2_E1_offsets_sum", "s2_E4_offsets_sum"):
            cv = np.array([x["totals"][key] for x in rows])
            out[key] = {"eye": eye[key], "ctrl_median": float(np.median(cv)) if len(cv) else None,
                        "ctrl_min": int(cv.min()) if len(cv) else None, "ctrl_max": int(cv.max()) if len(cv) else None,
                        "rank_ge_inclusive": int(1 + (cv >= eye[key]).sum())}
        for side in ("E1", "E4", "E4x"):
            cv = np.array([x["stage1"][side]["ok"] for x in rows])
            out[f"s1_{side}"] = {"eye": e1[side]["ok"], "ctrl_median": float(np.median(cv)) if len(cv) else None,
                                 "ctrl_max": int(cv.max()) if len(cv) else None}
        S[f"{lang}/{fr}/C2"] = out
        print(lang, fr, json.dumps(out))
print("== C3 same texts (<=300 eye stage-1 survivors per side), decks with the eye's masks")
for lang, r in R.items():
    for fr in FR:
        c = r.get("C3", {}).get(fr)
        if not c:
            continue
        rows = c["decks"]
        eye = rows[0]
        ctrl = rows[1:]
        out = {"n_decks": len(ctrl), "n_offsets": c["n_offsets"]}
        for key in ("s2_E1_sum", "s2_E4_sum", "s2_E4x_sum", "join_E4_base_pairs_sum", "join_E4x_base_pairs_sum",
                    "join_E4_pairs_in_checked", "join_E4_checked"):
            cv = np.array([x[key] for x in ctrl if key in x])
            out[key] = {"eye": eye[key], "ctrl_median": float(np.median(cv)) if len(cv) else None,
                        "ctrl_min": int(cv.min()) if len(cv) else None, "ctrl_max": int(cv.max()) if len(cv) else None}
        S[f"{lang}/{fr}/C3"] = out
        print(lang, fr, json.dumps(out))
print("== forced decode")
for lang, r in R.items():
    S[f"{lang}/forced"] = r.get("eye_forced_decode")
    print(lang, json.dumps(r.get("eye_forced_decode")))
json.dump(S, open(f"{OUT}/summary.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
