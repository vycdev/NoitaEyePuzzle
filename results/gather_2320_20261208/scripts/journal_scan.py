"""Continuation screen for step 2320, lane 1, 2026-12-08.

For every one of the forty docketed ids, list the journal headings and lines that
name it, so a strike that lives only in a journal entry cannot hide behind a
ledger row or a docket cell that still reads live. Record work only: no statistic,
no test, no Eye file.

Usage: python journal_scan.py <journal.md> <ids.txt> <out.tsv>
"""
import re
import sys

journal, ids_path, out_path = sys.argv[1:4]
ids = [l.strip() for l in open(ids_path) if l.strip()]
text = open(journal, encoding="utf-8", errors="replace").read().splitlines()

# Headings are lines that start with '## '; remember the nearest one above a hit.
headings = [(i, l.strip()) for i, l in enumerate(text) if l.startswith("## ")]

def heading_for(n):
    last = ""
    for i, h in headings:
        if i > n:
            break
        last = h
    return last

rows = []
for ident in ids:
    pat = re.compile(re.escape(ident) + r"(?![0-9])")
    hits = [(n, l) for n, l in enumerate(text) if pat.search(l)]
    for n, line in hits:
        rows.append((ident, n + 1, heading_for(n), line.strip()[:400]))

with open(out_path, "w", encoding="utf-8") as f:
    f.write("id\tline\theading\ttext\n")
    for r in rows:
        f.write("\t".join(str(x) for x in r) + "\n")

for ident in ids:
    print(ident, sum(1 for r in rows if r[0] == ident))
