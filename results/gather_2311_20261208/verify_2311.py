#!/usr/bin/env python3
"""Independent stage-5 re-check for step 2311 (record audit only).

Reads the docket, the 2311 receipts and the committed record; prints counts.
Takes no count on the eyes, evaluates no cipher formula, opens no image.
"""
import csv
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REC = os.path.join(ROOT, "results", "gather_2311_20261208")
DOCKET = os.path.join(ROOT, "results", "gather_2307_20261208", "docket.tsv")

def rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))

docket = rows(DOCKET)
inputs = rows(os.path.join(REC, "inputs.tsv"))
ready = rows(os.path.join(REC, "readiness.tsv"))
sits = rows(os.path.join(REC, "sittings_ready.tsv"))

fails = []
print(f"docket rows: {len(docket)}")
print(f"inputs rows: {len(inputs)}  readiness rows: {len(ready)}  sitting rows: {len(sits)}")

# 1. inputs.tsv transcribes the docket verbatim, same order.
if len(inputs) != len(docket):
    fails.append("inputs row count differs from docket")
for d, i in zip(docket, inputs):
    if d["canonical_id"] != i["id"]:
        fails.append(f"inputs order/id mismatch at {d['canonical_id']}")
    if d["inputs"] != i["inputs_verbatim"]:
        fails.append(f"input string rewritten for {d['canonical_id']}")

# 2. readiness carries every docket id exactly once.
ids_d = [d["canonical_id"] for d in docket]
ids_r = [r["id"] for r in ready]
if len(ids_r) != 40:
    fails.append(f"readiness has {len(ids_r)} rows")
if sorted(ids_r) != sorted(ids_d):
    fails.append("readiness id set differs from docket")
if len(set(ids_r)) != len(ids_r):
    fails.append("duplicate id in readiness")
missing = sorted(set(ids_d) - set(ids_r))
extra = sorted(set(ids_r) - set(ids_d))
if missing or extra:
    print("  missing:", missing, "extra:", extra)

# 3. statuses.
from collections import Counter
c = Counter(r["status"] for r in ready)
print("statuses:", dict(c))
imgs = {"I2274-20", "I2270-4"}
runnable = [r for r in ready if r["id"] not in imgs]
rc = Counter(r["status"] for r in runnable)
print("runnable statuses (38):", dict(rc))
if rc.get("held", 0) + len(imgs) + rc.get("held as a quote only", 0) + rc.get("needs the eyes or an image", 0) - 2 != 38:
    pass
# explicit arithmetic: held + short + blocked = 38 for runnable set
short = rc.get("held as a quote only", 0)
blocked = rc.get("needs the eyes or an image", 0)
if rc.get("held", 0) + short + blocked != 38:
    fails.append(f"runnable split does not sum to 38: {dict(rc)}")
print(f"reconcile: {rc.get('held',0)} held + {short} short + {blocked} blocked = {rc.get('held',0)+short+blocked}")

# 4. every path token in held_at exists.
paths = set()
for r in ready:
    for tok in re.split(r"\s*[;,]\s*", r["held_at"]):
        tok = tok.strip()
        m = re.match(r"^((?:results|notes|data|scripts)/[^\s(]+?)(?:\s*\(.*)?$", tok)
        if m:
            paths.add(m.group(1))
bad = sorted(p for p in paths if not os.path.exists(os.path.join(ROOT, p)))
print(f"distinct path tokens: {len(paths)}  missing on disk: {bad}")
fails += [f"path missing: {p}" for p in bad]

# 5. every quoted gather row id greps verbatim in the note it names.
badrows = []
for r in ready:
    for rid in re.findall(r"\b([FSI]\d{4}-\d+)\b", r["row_id"]):
        prefix = rid.split("-")[0]
        note = os.path.join(ROOT, "notes", "gather", f"GATHER_{prefix[1:]}.md")
        ok = os.path.exists(note) and rid in open(note, encoding="utf-8").read()
        if not ok:
            badrows.append((r["id"], rid))
allids = re.findall(r"[FSI]\d{4}-\d+", " ".join(r["row_id"] for r in ready))
print("row ids resolving: %d distinct; bad: %s" % (len(set(allids)), badrows))
fails += [f"row id not found: {b}" for b in badrows]

# 6. sitting arithmetic.
total = 0
for s in sits:
    h, o, b = int(s["held"]), int(s["one_input_short"]), int(s["blocked"])
    n = int(s["tests_total"])
    if h + o + b + int(s["image_blocked"]) != n:
        fails.append(f"sitting {s['sitting']} cells do not sum to tests_total")
    total += n
print(f"sitting tests summed: {total} (21 in sittings + 17 unsettled + 2 image = 40)")
print(f"sitting can_start_today: " + "; ".join(f"S{s['sitting']}={s['can_start_today']}" for s in sits))

# 7. each sitting column in readiness agrees with passes.tsv.
passes = rows(os.path.join(ROOT, "results", "gather_2307_20261208", "passes.tsv"))
want = {}
for p in passes:
    for tid in re.findall(r"[A-Z]\d{4}-\d+", p["tests"]):
        want[tid] = int(p["sitting"])
alias = {}
for d in docket:
    for a in re.findall(r"[A-Z]\d{4}-\d+", d.get("other_ids", "")):
        alias[a] = d["canonical_id"]
bad_sit = []
for r in ready:
    exp = want.get(r["id"])
    if exp is None:
        exp = next((v for k, v in want.items() if alias.get(k) == r["id"]), None)
    if exp is not None and r["sitting"] != str(exp):
        bad_sit.append((r["id"], r["sitting"], exp))
    if exp is None and r["sitting"] not in ("-", ""):
        bad_sit.append((r["id"], r["sitting"], "not in a sitting"))
print("sitting assignments checked against passes.tsv; bad: %s" % bad_sit)
fails += ["sitting mismatch: %s" % (b,) for b in bad_sit]

print("FAILS:" if fails else "ALL CHECKS PASS")
for f in fails:
    print(" -", f)
sys.exit(1 if fails else 0)
