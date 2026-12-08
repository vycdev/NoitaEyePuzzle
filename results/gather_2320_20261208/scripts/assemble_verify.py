"""Assemble the continuation's verification receipt (read-only).

Runs the three checks and writes one TSV with a section column:
  pointer  - the cited gather line carries the id (after fix_align.py)
  quote    - the figure the receipt prints occurs on the cited line
  pasted   - a pasted cost cell quoted in docket_align matches the ledger text
Nothing is computed beyond string containment.
"""
import re
import subprocess

root = "."
rows = [("section", "id", "where", "check", "value")]

# pointers
out = subprocess.run(["python3", "results/gather_2320_20261208/scripts/check_pointers.py", root],
                     capture_output=True, text=True).stdout.strip().splitlines()
for l in out:
    c = l.split("\t")
    rows.append(("pointer", c[1], c[2], c[3], c[4]))

# quotes
out = subprocess.run(["python3", "results/gather_2320_20261208/scripts/verify_quotes.py", root],
                     capture_output=True, text=True).stdout.strip().splitlines()
for l in out:
    if l.startswith("---"):
        break
    c = l.split("\t")
    rows.append(("quote", c[1], c[2], c[3], ""))
rows.append(("quote_summary", "", "", "pass/fail/skip",
             next(x for x in out if x.startswith("pass "))))

# pasted cells
out = subprocess.run(["python3", "results/gather_2320_20261208/scripts/check_pasted.py", root],
                     capture_output=True, text=True).stdout.strip().splitlines()
for l in out:
    c = l.split("\t")
    rows.append(("pasted", c[0], f"IDEAS.md:{c[1]}", c[2], c[3][:80]))

open("results/gather_2320_20261208/continuation/verify.tsv", "w", encoding="utf-8").write(
    "\n".join("\t".join(r) for r in rows) + "\n")
print("rows", len(rows) - 1)
from collections import Counter
print(Counter(r[0] for r in rows[1:]))
print("pointer non-first-cell:", sum(1 for r in rows[1:] if r[0] == "pointer" and r[3] != "first_cell"))
