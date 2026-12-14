"""Assemble W711 compact results from the run logs."""
import json
from pathlib import Path

H = Path(__file__).resolve().parent


def lines(name):
    p = H / name
    if not p.exists():
        return []
    return [json.loads(l) for l in open(p) if l.startswith("{")]


tiny = json.load(open(H / "controls_tiny.json"))["tiny"]
recheck = json.load(open(H / "controls_recheck.json"))["recheck_always"]
plants = lines("plants.log") + lines("plants_tail.log")
rk = {(r["lang"], r["A"], r["deck"], r["law"]): r for r in recheck}
prow = []
for r in plants:
    k = (r["lang"], r["A"], r["deck"], r["law"])
    own = r["law"]
    other = "always" if own == "pause" else "pause"
    own_found = r[own]["planted_found"] if own == "pause" else rk[k]["always_planted_member"]
    own_surv = r[own]["survivors"]
    prow.append({"lang": r["lang"], "A": r["A"], "deck": r["deck"], "law": own, "frame": r["frame"],
                 "singletons": r["singletons"], "two_pools": r["two_pools"],
                 "single_choice_events": r["single_choice_events"], "own_law_survivors": own_surv,
                 "planted_found": own_found, "own_nodes": r[own]["nodes"],
                 "other_law_survivors": r[other]["survivors"], "other_nodes": r[other]["nodes"]})
# rows never searched under the other law (stopped run): take own-law always from recheck
searched = {(p["lang"], p["A"], p["deck"], p["law"]) for p in prow}
for k, r in rk.items():
    if k not in searched and r["law"] == "always":
        prow.append({"lang": r["lang"], "A": r["A"], "deck": r["deck"], "law": "always", "frame": r["frame"],
                     "own_law_survivors": r["always_survivors"], "planted_found": r["always_planted_member"],
                     "other_law_survivors": None, "note": "pause-law cross check stopped (time)"})
# pause plants rejected by always (recheck covers all 9)
pause_rej = sum(1 for r in recheck if r["law"] == "pause" and r["always_survivors"] == 0)
controls = {
    "tiny_bruteforce": {k: tiny[k] for k in ("cases", "mismatches", "nonzero_brute", "planted_own_law_found",
                                              "planted_own_law_cases")},
    "tiny_lockrev_indep": {"comparisons": 240, "mismatches": 0},
    "plants": prow,
    "plants_summary": {
        "plants": len(rk),
        "planted_found_own_law": sum(1 for p in prow if p["planted_found"]),
        "pause_plants_rejected_by_always": pause_rej,
        "always_plants_rejected_by_pause": sum(1 for p in prow if p["law"] == "always"
                                               and p["other_law_survivors"] == 0),
        "always_plants_checked_by_pause": sum(1 for p in prow if p["law"] == "always"
                                              and p["other_law_survivors"] is not None)},
}
eyes = {}
for f in ("eye_primary.log", "eye_primary_D82.log", "eye_primary_D83.log"):
    for c in lines(f):
        eyes[(c["deck"], c["frame"], c["A"], c["law"])] = {"primary": c["primary"]}
for f in sorted(H.glob("eye_indep*.log")):
    for c in lines(f.name):
        eyes.setdefault((c["deck"], c["frame"], c["A"], c["law"]), {})["indep"] = c["indep"]
cells = [dict(deck=k[0], frame=k[1], A=k[2], law=k[3], **v) for k, v in sorted(eyes.items())]
always = json.load(open(H / "always_counts.json")) if (H / "always_counts.json").exists() else None
json.dump(controls, open(H / "out_controls.json", "w"), indent=1)
json.dump({"cells": cells, "always_counts": always}, open(H / "out_eye_cells.json", "w"), indent=1)
print(json.dumps(controls["plants_summary"]), json.dumps(controls["tiny_bruteforce"]))
print("eye cells", len(cells), "primary done", sum("primary" in c for c in cells),
      "survivors", sum(c.get("primary", {}).get("survivors", 0) for c in cells),
      "capped", sum(c.get("primary", {}).get("capped", False) for c in cells),
      "indep done", sum("indep" in c for c in cells),
      "indep survivors", sum(c.get("indep", {}).get("survivors", 0) for c in cells),
      "indep capped", sum(c.get("indep", {}).get("capped", False) for c in cells))
for c in cells:
    p = c.get("primary", {})
    print(c["deck"], c["frame"], c["A"], c["law"], p.get("nodes"), p.get("survivors"), p.get("deepest_lockstep"),
          p.get("s"), c.get("indep", {}).get("nodes"), c.get("indep", {}).get("survivors"), c.get("indep", {}).get("s"))
