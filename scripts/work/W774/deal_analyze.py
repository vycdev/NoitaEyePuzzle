"""W774 arm (c) analysis: eye m* against 99 random-deck and 99 shuffled-alignment null m* per cell."""
import json
import os
import sys
from collections import defaultdict

OUT = os.environ.get("W774_OUT", "generated/work_W774")
E = json.load(open(os.path.join(OUT, "deal_eyes.json")))["cells"]
ND = json.load(open(os.path.join(OUT, "deal_null_decks.json")))
NSH = json.load(open(os.path.join(OUT, "deal_null_shuffle.json")))
rows = []
surv = []
pct = []
for k, v in sorted(E.items()):
    deck, rule, km, hy = k.split("|")
    nd = [x for x in ND["%s|%s|%s" % (rule, km, hy)] if isinstance(x, int)]
    ns = [x for x in NSH[k] if isinstance(x, int)]
    nulls = nd + ns
    ms, ch = v["mstar"], v["checks"]
    below = sum(1 for x in nulls if x < ms) + 0.5 * sum(1 for x in nulls if x == ms)
    pct.append(below / len(nulls))
    beats = ch >= 3 and all(ms < x for x in nulls)
    if beats:
        surv.append(k)
    rows.append({"cell": k, "mstar": ms, "checks": ch, "null_decks_min": min(nd) if nd else None,
                 "null_decks_med": sorted(nd)[len(nd) // 2] if nd else None, "null_shuf_min": min(ns) if ns else None,
                 "null_shuf_med": sorted(ns)[len(ns) // 2] if ns else None, "n_null": len(nulls),
                 "null_rejected": 198 - len(nulls), "eye_percentile": round(below / len(nulls), 3)})
agg = defaultdict(list)
for r in rows:
    d, rule, km, hy = r["cell"].split("|")
    agg[(km, hy)].append(r)
summary = []
for (km, hy), rs in sorted(agg.items()):
    summary.append({"kmode": km, "hyp": hy, "eye_mstar": [min(r["mstar"] for r in rs), max(r["mstar"] for r in rs)],
                    "checks_at_mstar": [min(r["checks"] for r in rs), max(r["checks"] for r in rs)],
                    "null_decks_range": [min(r["null_decks_min"] for r in rs if r["null_decks_min"] is not None),
                                         max(r["null_decks_med"] for r in rs if r["null_decks_med"] is not None)],
                    "null_shuf_min": min(r["null_shuf_min"] for r in rs if r["null_shuf_min"] is not None),
                    "median_eye_percentile": sorted(r["eye_percentile"] for r in rs)[len(rs) // 2]})
res = {"cells": len(rows), "survivors_not_shared": surv, "rows": rows, "summary": summary}
json.dump(res, open(os.path.join(OUT, "deal_analysis.json"), "w"), indent=0)
print("cells", len(rows), "survivors", surv)
for s in summary:
    print(s)
