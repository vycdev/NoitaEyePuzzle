#!/usr/bin/env python3
"""Step 2314 pack builder and audit (record work only).

Joins the per-test annotations to the committed docket (verbatim question and
statistic cells) and the 2311 readiness table (verbatim held_at), and writes
protocols.tsv. Then audits the pack: 21 in-sitting tests once each, sitting
order equal to passes.tsv, every path on disk, every row id grepping in its own
gather note.

It evaluates no cipher formula, takes no count on the eyes and runs no test.
The only arithmetic is the sitting tally 6+5+6+1+2+1 required by the task.
"""
import csv
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REC = os.path.join(ROOT, "results", "gather_2314_20261208")
DOCKET = os.path.join(ROOT, "results", "gather_2307_20261208", "docket.tsv")
READY = os.path.join(ROOT, "results", "gather_2311_20261208", "readiness.tsv")
PASSES = os.path.join(ROOT, "results", "gather_2307_20261208", "passes.tsv")
SHEET = os.path.join(ROOT, "results", "gather_2311_20261208", "sittings_ready.tsv")


def rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


docket = {r["canonical_id"]: r for r in rows(DOCKET)}
ready = {r["id"]: r for r in rows(READY)}
ann = rows(os.path.join(REC, "annotations_2314.tsv"))
passes = rows(PASSES)

sitting_of, order_in_sitting = {}, {}
for p in passes:
    for n, tid in enumerate(re.findall(r"[A-Z]\d{4}-\d+", p["tests"]), 1):
        sitting_of[tid] = int(p["sitting"])
        order_in_sitting[tid] = n

ids = [a["id"] for a in ann]
out = []
for a in ann:
    rid = a["id"]
    d, r = docket[rid], ready[rid]
    out.append({
        "id": rid,
        "sitting": str(sitting_of[rid]),
        "docket_no": d["no"],
        "printed_cost": d["cost"],
        "readiness_status": r["status"],
        "held_at_verbatim": r["held_at"],
        "row_id": r["row_id"],
        "open_this": a["open_this"],
        "operation_plain": a["operation_plain"],
        "row_question_verbatim": d["question"],
        "row_statistic_verbatim": d["statistic_and_null"],
        "formula_verbatim": a["formula_verbatim"],
        "control_required": a["control_required"],
        "sitter_records": a["sitter_records"],
        "pass_means": a["pass_means"],
        "pass_settles": a["pass_settles"],
        "fail_settles": a["fail_settles"],
        "settles_row": d["settles"],
        "source_row": d["source"],
    })
out.sort(key=lambda x: (int(x["sitting"]), order_in_sitting[x["id"]]))

cols = list(out[0].keys())
with open(os.path.join(REC, "protocols.tsv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(out)

# ---- audit ----------------------------------------------------------------
fails = []
per_sitting = {}
for o in out:
    per_sitting.setdefault(int(o["sitting"]), []).append(o["id"])
counts = {k: len(v) for k, v in sorted(per_sitting.items())}
print("per-sitting counts:", counts)
if [counts.get(i, 0) for i in range(1, 7)] != [6, 5, 6, 1, 2, 1]:
    fails.append("sitting counts are not 6,5,6,1,2,1")
if sum(counts.values()) != 21:
    fails.append("in-sitting total is not 21")
if len(ids) != len(set(ids)):
    fails.append("duplicate id in annotations")
if len(out) != 21:
    fails.append("protocols rows != 21")
if per_sitting.get(1, [])[:1] != ["I2237-9"] and "I2234-1" not in per_sitting.get(1, []):
    fails.append("sitting 1 does not include I2234-1")

# every path token named in open_this exists
missing = []
for o in out:
    for tok in re.findall(r"(?:results|notes|data|scripts)/[^\s;,()]+", o["open_this"]):
        tok = tok.rstrip(".")
        if not os.path.exists(os.path.join(ROOT, tok)):
            missing.append((o["id"], tok))
print("path tokens missing on disk:", missing)
fails += [f"path missing for {i}: {p}" for i, p in missing]

# every row id greps verbatim in its own gather note
badrows = []
for o in out:
    for rid in re.findall(r"[FSI]\d{4}-\d+", o["row_id"] + " " + o["open_this"]):
        prefix = rid.split("-")[0][1:]
        note = os.path.join(ROOT, "notes", "gather", f"GATHER_{prefix}.md")
        ok = os.path.exists(note) and rid in open(note, encoding="utf-8").read()
        if not ok:
            badrows.append((o["id"], rid))
print("row ids not grepping in their own note:", badrows)
fails += [f"row id {r} not in GATHER_{r.split('-')[0][1:]}.md" for _, r in badrows]

# held_at copied verbatim from readiness.tsv
for o in out:
    if o["held_at_verbatim"] != ready[o["id"]]["held_at"]:
        fails.append(f"held_at not verbatim for {o['id']}")

# sitting assignment agrees with passes.tsv and with the sheet
sheet = {r["sitting"]: r for r in rows(SHEET)}
for s, r in sheet.items():
    want = re.findall(r"[A-Z]\d{4}-\d+", r["tests"])
    if per_sitting.get(int(s), []) != want:
        fails.append(f"sitting {s} order/content differs from the sheet")

# every id appears exactly once in the sheet
sheet_ids = re.findall(r"[A-Z]\d{4}-\d+", " ".join(r["tests"] for r in sheet.values()))
if sorted(sheet_ids) != sorted(ids):
    fails.append("sheet id set differs from the pack")

print("FAILS:", fails if fails else "none")
sys.exit(1 if fails else 0)
