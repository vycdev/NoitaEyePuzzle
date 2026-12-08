#!/usr/bin/env python3
"""Seventh-session audits for step 2320: row order, status preservation,
alignment-receipt integrity, receipt presence and the daily summary shape.

Reads the repository's own record only. No Eye-derived file, no statistic,
no test, no network.
"""
import re, subprocess, sys, os, json

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "continuation6"))
os.makedirs(OUT, exist_ok=True)

def git(*args):
    return subprocess.run(["git"] + list(args), cwd=ROOT, capture_output=True, text=True).stdout

base = "fd6de37a6^"
before = git("show", f"{base}:notes/IDEAS.md").splitlines()
after = open(os.path.join(ROOT, "notes/IDEAS.md"), encoding="utf-8").read().splitlines()

ROW = re.compile(r"^\|\s*(I[0-9]+-[0-9]+[a-z]?)\s*\|")

def rows(lines):
    out = []
    for i, ln in enumerate(lines, 1):
        m = ROW.match(ln)
        if m:
            out.append((m.group(1), ln))
    return out

rb, ra = rows(before), rows(after)
seq_b = [i for i, _ in rb]
seq_a = [i for i, _ in ra]

# --- Check AC: row order preserved, one insertion -------------------------
ac = []
ac.append(["check", "value"])
ac.append(["rows before", str(len(seq_b))])
ac.append(["rows after", str(len(seq_a))])
# longest common subsequence via difflib for the id sequences
import difflib
sm = difflib.SequenceMatcher(a=seq_b, b=seq_a, autojunk=False)
inserted, deleted, moved = [], [], []
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "insert":
        inserted += seq_a[j1:j2]
    elif tag == "delete":
        deleted += seq_b[i1:i2]
    elif tag == "replace":
        deleted += seq_b[i1:i2]
        inserted += seq_a[j1:j2]
ac.append(["ids inserted", " ".join(inserted) or "none"])
ac.append(["ids deleted", " ".join(deleted) or "none"])
ac.append(["ids reordered", "none" if not (inserted or deleted) else "see insert/delete"])
_dockids = []
for _ln in open(os.path.join(ROOT, "results/gather_2307_20261208/docket.tsv"), encoding="utf-8").read().splitlines()[1:]:
    _f = _ln.split("\t")
    if len(_f) >= 2 and _f[1].strip():
        _dockids.append(_f[1].strip())
ac.append(["docketed ids with two rows after", " ".join(sorted(i for i in _dockids if seq_a.count(i) > 1)) or "none"])
ac.append(["max id multiplicity after (all numeric ids)", str(max(seq_a.count(x) for x in set(seq_a)))])
from collections import Counter
dup_b = sorted(i for i, n in Counter(seq_b).items() if n > 1)
dup_a = sorted(i for i, n in Counter(seq_a).items() if n > 1)
ac.append(["ids with two rows before", " ".join(dup_b) or "none"])
ac.append(["ids with two rows after", " ".join(dup_a) or "none"])
open(os.path.join(OUT, "row_order.tsv"), "w", encoding="utf-8").write(
    "\n".join("\t".join(r) for r in ac) + "\n")

# --- Check AD: every pre-existing row's fields except cost unchanged ------
mb = {i: ln for i, ln in rb}
ma = {i: ln for i, ln in ra}
changed = []
for i in seq_b:
    if i in ma and mb[i] != ma[i]:
        cb = [c.strip() for c in mb[i].strip().strip("|").split("|")]
        ca = [c.strip() for c in ma[i].strip().strip("|").split("|")]
        diffs = [k for k in range(min(len(cb), len(ca))) if cb[k] != ca[k]]
        changed.append((i, len(cb), len(ca), diffs))
ad = [["id", "cells_before", "cells_after", "changed_indexes_0based"]]
for row in changed:
    ad.append([row[0], str(row[1]), str(row[2]), ",".join(map(str, row[3]))])
ad.append(["changed lines", str(len(changed)), "", ""])
ad.append(["all changed indexes are 3 (cost)", str(all(r[3] == [3] for r in changed)), "", ""])
open(os.path.join(OUT, "status_preserved.tsv"), "w", encoding="utf-8").write(
    "\n".join("\t".join(r) for r in ad) + "\n")

# --- Check AE: docket_align integrity -------------------------------------
docket = open(os.path.join(ROOT, "results/gather_2307_20261208/docket.tsv"), encoding="utf-8").read().splitlines()
did = []
for ln in docket[1:]:
    f = ln.split("\t")
    if len(f) >= 2 and f[1].strip():
        did.append(f[1].strip())
align = open(os.path.join(ROOT, "results/gather_2320_20261208/docket_align.tsv"), encoding="utf-8").read().splitlines()
ahdr = align[0].split("\t")
arows = [ln.split("\t") for ln in align[1:] if ln.strip()]
aid = [r[0].strip() for r in arows]
ae = [["check", "value"],
      ["docket data rows", str(len(did))],
      ["align data rows", str(len(arows))],
      ["align column counts", ",".join(map(str, sorted({len(r) for r in arows})))],
      ["align id set equals docket id set", str(set(aid) == set(did))],
      ["align ids unique", str(len(set(aid)) == len(aid))],
      ["empty action cells", str(sum(1 for r in arows if len(r) < 6 or not r[5].strip()))],
      ["empty authoritative cells", str(sum(1 for r in arows if len(r) < 4 or not r[3].strip()))]]
open(os.path.join(OUT, "align_integrity.tsv"), "w", encoding="utf-8").write(
    "\n".join("\t".join(r) for r in ae) + "\n")

# --- Check AF: the declared receipt set is present and non-empty ----------
receipts = ["recon.tsv", "orphans.tsv", "cost_alignments.tsv", "new_rows.tsv",
            "docket_align.tsv", "audit.tsv", "COUNTS.txt"]
af = [["file", "bytes", "lines", "present"]]
for name in receipts:
    p = os.path.join(ROOT, "results/gather_2320_20261208", name)
    if os.path.exists(p):
        data = open(p, "rb").read()
        af.append([name, str(len(data)), str(data.count(b"\n")), "yes"])
    else:
        af.append([name, "0", "0", "NO"])
open(os.path.join(OUT, "receipts_present.tsv"), "w", encoding="utf-8").write(
    "\n".join("\t".join(r) for r in af) + "\n")

# --- Check AG: the 2320 daily summary is one paragraph of five sentences --
summary = None
for i, ln in enumerate(after):
    if ln.startswith("**Daily summary, 2026-12-08 (step 2320"):
        summary = ln
        break
if summary:
    body = re.sub(r"^\*\*Daily summary[^*]*\*\*\s*", "", summary)
    # sentence terminators: period/question/exclamation followed by space or end,
    # excluding common abbreviations and decimals
    parts = re.split(r"(?<=[.?!])\s+(?=[A-Z(])", body)
    ag = [["check", "value"],
          ["found", "yes"],
          ["paragraphs", "1"],
          ["rough sentence count", str(len(parts))],
          ["chars", str(len(body))]]
    for n, p in enumerate(parts, 1):
        ag.append([f"sentence {n} first words", " ".join(p.split()[:12])])
else:
    ag = [["check", "value"], ["found", "NO"]]
open(os.path.join(OUT, "summary_shape.tsv"), "w", encoding="utf-8").write(
    "\n".join("\t".join(r) for r in ag) + "\n")

# --- Check AH: controls (a)-(e) at close ----------------------------------
ideas = after
controls = [["control", "expected", "observed", "pass"]]
n_dock = len(did)
controls.append(["a docket rows", "40", str(n_dock), str(n_dock == 40)])
dc = open(os.path.join(ROOT, "results/gather_2318_20261208/docket_costs.tsv"), encoding="utf-8").read().splitlines()
verd = {}
for ln in dc[1:]:
    f = ln.split("\t")
    if len(f) >= 2:
        v = f[-1]
        verdict = "identical" if "identical" in v else "differ" if "differ" in v else "no row" if "no ledger" in v else v
        verd[verdict] = verd.get(verdict, 0) + 1
obs_b = "/".join(str(verd.get(k, 0)) for k in ["identical", "differ", "no row"])
controls.append(["b docket_costs", "3/25/12", obs_b, str(obs_b == "3/25/12")])
n_rows = sum(1 for ln in after if re.match(r"^\| *I[0-9]", ln))
n_strict = len(ra)
controls.append(["c ledger rows (control regex)", "605", str(n_rows), str(n_rows == 605)])
controls.append(["c ledger rows (numeric id shape)", "595", str(n_strict), str(n_strict == 595)])
controls.append(["d pending dir", "absent", "absent" if not os.path.exists(os.path.join(ROOT, "notes/pending")) else "present",
                 str(not os.path.exists(os.path.join(ROOT, "notes/pending")))])
def cost_cell(id_):
    for i, ln in ra:
        if i == id_:
            f = [c.strip() for c in ln.strip().strip("|").split("|")]
            return f[3] if len(f) > 3 else ""
    return ""
c8, c4 = cost_cell("I2298-8"), cost_cell("I2298-4")
controls.append(["e I2298-8 begins 1 h", "yes", c8[:20], str(c8.startswith("1 h"))])
controls.append(["e I2298-4 begins 2 h", "yes", c4[:20], str(c4.startswith("2 h"))])
open(os.path.join(OUT, "controls_close.tsv"), "w", encoding="utf-8").write(
    "\n".join("\t".join(r) for r in controls) + "\n")

print(open(os.path.join(OUT, "row_order.tsv")).read())
print(open(os.path.join(OUT, "status_preserved.tsv")).read())
print(open(os.path.join(OUT, "align_integrity.tsv")).read())
print(open(os.path.join(OUT, "summary_shape.tsv")).read())
print(open(os.path.join(OUT, "controls_close.tsv")).read())
