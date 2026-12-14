"""Collect W743 eye cells, independent replays, plants and tiny controls into compact result files.
Usage (inside scripts/work/W743): python summarize743.py OUTDIR"""
import glob
import json
import sys
from pathlib import Path

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
cells = []
for f in sorted(glob.glob("eye_*.jsonl")):
    for line in open(f):
        r = json.loads(line)
        r.pop("survivors", None) if not r.get("survivors") else None
        cells.append(r)
order = ["P23-30", "P23-37", "PG-EN27", "PG-FI30", "PU-27", "PU-30", "PU-37"]
for f in sorted(glob.glob("manual_*.json")):
    cells += json.load(open(f))
cells.sort(key=lambda r: (order.index(r["profile"]), r["deck"], r["frame"]))
ind = {}
for f in sorted(glob.glob("ind_*.json")):
    r = json.load(open(f))
    ind[(r["profile"], r["deck"], r["frame"])] = r
for r in cells:
    i = ind.get((r["profile"], r["deck"], r["frame"]))
    r["independent"] = None if i is None else {k: i[k] for k in ("nodes", "capped", "leaves", "cpu_s")}
summary = {
    "cells": len(cells),
    "excluded_primary": sum(1 for r in cells if not r["capped"] and r["total"] == 0 and r["leafcapped"] == 0),
    "unknown": [(r["profile"], r["deck"], r["frame"]) for r in cells if r["capped"]],
    "capped": sum(1 for r in cells if r["capped"]),
    "survivors": sum(1 for r in cells if r["total"]),
    "independent_agree_zero": sum(1 for r in cells if r["independent"] and not r["independent"]["capped"]
                                  and r["independent"]["leaves"] == 0 and not r["capped"] and r["total"] == 0),
    "max_nodes": max(r["nodes"] or 0 for r in cells),
}
json.dump({"summary": summary, "cells": cells}, open(out / "eye_cells.json", "w"), indent=1)
pl = {"power_round_743": [json.loads(l) for l in open("plants_run.log") if l.startswith("{")],
      "soundness_sweep_7430": json.load(open("plants_sweep_7430.json")),
      "interval_sweep_7110": json.load(open("plants_contig_sweep_7110.json"))}
json.dump(pl, open(out / "plants.json", "w"), indent=1)
tiny = [json.load(open(f)) for f in sorted(glob.glob("tiny_*.json"))]
json.dump(tiny, open(out / "tiny.json", "w"), indent=1)
print(json.dumps(summary))
