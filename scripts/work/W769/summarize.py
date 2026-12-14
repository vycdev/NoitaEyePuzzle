"""W769 summary: eye status per cell vs the 16 header null packets (generic / eye-specific), fixpoint class sizes."""
import json
import os
import statistics
import sys

OUT = os.environ.get("W769_OUT", "out")


def load(name):
    p = os.path.join(OUT, name + ".json")
    return json.load(open(p)) if os.path.exists(p) else []


def key(r):
    return (r["deck"], r["rule"], r.get("j"), r.get("arm"))


def main():
    eye = load("eye")
    nulls = load("relab") + load("rdeck")
    rhead = load("rhead")
    by = {}
    for r in nulls:
        by.setdefault(key(r), []).append(r)
    byh = {}
    for r in rhead:
        byh.setdefault(key(r), []).append(r)
    cells = []
    for r in eye:
        if r["status"] == "topread":
            continue
        ns = by.get(key(r), [])
        same = sum(1 for x in ns if x["status"] != "topread" and (x["status"] == "EXCLUDED") == (r["status"] == "EXCLUDED"))
        ok = len([x for x in ns if x["status"] != "topread"])
        excl_n = sum(1 for x in ns if x["status"] == "EXCLUDED")
        hs = byh.get(key(r), [])
        cells.append({"deck": r["deck"], "rule": r["rule"], "j": r["j"], "arm": r["arm"], "eye": r["status"],
                      "how": r["how"], "eye_fixpoint_max": r["fixpoint_max_tclass"],
                      "eye_big_at_fail": r.get("big_tclass"),
                      "chain_verified": r.get("chain_verified"), "closure2_agrees": r.get("closure2_agrees"),
                      "witness_ok": r.get("witness_ok"),
                      "null16_n": ok, "null16_excluded": excl_n, "null16_same_status": same,
                      "null16_topread": len(ns) - ok,
                      "null16_fixpoint_max": sorted(x["fixpoint_max_tclass"] for x in ns if "fixpoint_max_tclass" in x),
                      "rhead_n": len([x for x in hs if x["status"] != "topread"]),
                      "rhead_excluded": sum(1 for x in hs if x["status"] == "EXCLUDED"),
                      "label": ("generic" if same >= 14 else "eye-specific" if same <= 2 else "mixed")})
    out = {"cells": cells}
    for arm in ("full", "late"):
        cs = [c for c in cells if c["arm"] == arm]
        out[arm] = {
            "cells": len(cs),
            "eye_excluded": sum(c["eye"] == "EXCLUDED" for c in cs),
            "eye_feasible": sum(c["eye"] == "FEASIBLE" for c in cs),
            "eye_unknown": sum(c["eye"] == "UNKNOWN" for c in cs),
            "labels": {lab: sum(c["label"] == lab for c in cs) for lab in ("generic", "mixed", "eye-specific")},
            "by_j": {j: {"eye_excluded": sum(c["eye"] == "EXCLUDED" for c in cs if c["j"] == j),
                         "null_excluded": sum(c["null16_excluded"] for c in cs if c["j"] == j),
                         "null_runs": sum(c["null16_n"] for c in cs if c["j"] == j),
                         "rhead_excluded": sum(c["rhead_excluded"] for c in cs if c["j"] == j),
                         "rhead_runs": sum(c["rhead_n"] for c in cs if c["j"] == j)}
                     for j in range(1, 7)},
            "all_closure_verified": all(c["chain_verified"] and c["closure2_agrees"]
                                        for c in cs if c["how"] == "closure"),
            "all_witness_ok": all(c["witness_ok"] for c in cs if c["eye"] == "FEASIBLE"),
        }
    json.dump(out, open(os.path.join(OUT, "summary.json"), "w"), indent=1)
    for arm in ("full", "late"):
        print(arm, json.dumps(out[arm], indent=1))
    for c in cells:
        print(c["deck"], c["rule"], c["j"], c["arm"], c["eye"], c["how"], c["eye_fixpoint_max"],
              "null exc %d/%d" % (c["null16_excluded"], c["null16_n"]), "rhead exc %d/%d" % (c["rhead_excluded"], c["rhead_n"]),
              c["label"], "nullmax", c["null16_fixpoint_max"][:1], c["null16_fixpoint_max"][-1:])


if __name__ == "__main__":
    main()
