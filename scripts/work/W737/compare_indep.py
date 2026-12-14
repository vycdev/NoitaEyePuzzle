"""Compare primary eye cells with the independent checker; every negative must agree."""
import json
import glob

prim = {}
for fn in ("eye_h1.jsonl", "eye_h2_83.jsonl"):
    for l in open(fn):
        r = json.loads(l)
        prim[(r["deck"], r["frame"], r["h"])] = r
ind = {}
for fn in sorted(glob.glob("ind_D*_c*.json")):
    for r in json.load(open(fn)):
        ind[(r["deck"], r["frame"], r["h"])] = r
rows = []
bad = 0
for k, p in sorted(prim.items()):
    i = ind.get(k)
    if i is None:
        bad += 1
        rows.append({"key": k, "missing": True})
        continue
    rec = {"deck": k[0], "frame": k[1], "h": k[2]}
    ok = True
    for mode in ("rel", "B"):
        same = (p[mode]["local_entries"] == i[mode]["local_entries"] and p[mode]["local_cards"] == i[mode]["local_cards"]
                and abs(p[mode]["local_savings"] - i[mode]["local_savings"]) < 1e-3)
        sup = set(p[mode]["live"]) <= set(i[mode]["live_sizes"])
        neg = i[mode]["prop_savings"] < 46 and i[mode]["local_savings"] < 46
        ok = ok and same and sup and neg
        rec[mode] = {"local_entries": i[mode]["local_entries"], "local_savings": i[mode]["local_savings"],
                     "prop_cards": i[mode]["prop_cards"], "prop_savings": i[mode]["prop_savings"],
                     "same_local": same, "superset": sup}
    rec["agree_and_excluded"] = ok
    bad += 0 if ok else 1
    rows.append(rec)
summ = {"settings_primary": len(prim), "settings_independent": len(ind), "disagreements_or_missing": bad,
        "max_indep_local_savings_rel": max(r["rel"]["local_savings"] for r in rows if "rel" in r),
        "max_indep_prop_savings_rel": max(r["rel"]["prop_savings"] for r in rows if "rel" in r),
        "max_indep_prop_cards_rel": max(r["rel"]["prop_cards"] for r in rows if "rel" in r)}
print(json.dumps(summ))
json.dump({"summary": summ, "rows": rows}, open("independent_compare.json", "w"), indent=0)
