"""Added after the main run: unrotated machines (U0) over every common initial deck. Under U0 a relabelling of the
82 non-top slots only renames ranks (W713 follow-up 3), and Arm X is invariant under renaming ranks, so one deck per
top card covers every common initial deck: F3 (c1 start) with each of the 83 tops; F2 (5 swapped on top at c3)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, random
import w736lib as w
wires = w.load_wires()
rows = []
rng = random.Random(736)
for frame in ("F3U0", "F2U0"):
    tops = range(83) if frame == "F3U0" else [5]
    for top in tops:
        B = [top] + [c for c in range(83) if c != top]
        ys = w.trace(B, wires, ("M", frame))
        if ys is None:
            rows.append({"frame": frame, "top": top, "status": "topread"}); continue
        # conjugacy check: a random relabelling of the non-top slots renames ranks consistently
        B2 = [top] + rng.sample(B[1:], 82)
        ys2 = w.trace(B2, wires, ("M", frame))
        ren = {}
        ok = all(ren.setdefault(a, b) == b for p in range(9) for a, b in zip(ys[p], ys2[p])) and len(set(ren.values())) == len(ren)
        res = []
        for d in range(1, 13):
            _, _, steps, f = w.closure(w.constraints(ys, d))
            v = f is not None and w.check_chain(ys, d, steps)[0]
            res.append(bool(v))
        rows.append({"frame": frame, "top": top, "relabel_ok": ok, "excluded_d1_12": res})
json.dump(rows, open(os.environ.get("W736_OUT", "out") + "/tops.json", "w"), separators=(",", ":"))
from collections import Counter
print(Counter(r.get("status", "ok") for r in rows), "all excluded:", sum(all(r["excluded_d1_12"]) for r in rows if "excluded_d1_12" in r),
      "relabel ok:", sum(r.get("relabel_ok", False) for r in rows))
print([r["top"] for r in rows if r.get("status") == "topread"])
