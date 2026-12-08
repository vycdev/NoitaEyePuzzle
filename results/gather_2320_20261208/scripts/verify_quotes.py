"""Verbatim check of step 2320's alignment receipts (continuation, read-only).

For every row of docket_align.tsv and cost_alignments.tsv, split the
"source note:line" cell, read that one line of the note and test whether the
authoritative figure the receipt prints occurs in it (exact substring, and a
normalised fallback that maps en/em dashes and curly quotes). Nothing is
computed beyond string containment; no Eye file is opened.
"""
import os
import re
import sys

root = sys.argv[1]
out = []
DASH = {"\u2013": "-", "\u2014": "-", "\u2212": "-", "\u2019": "'", "\u201c": '"', "\u201d": '"'}

def norm(s):
    return "".join(DASH.get(c, c) for c in s)

def check(tag, ident, figure, src):
    m = re.match(r"(GATHER_\d+\.md):(\d+)", src.strip())
    if not m:
        out.append((tag, ident, src, "no note:line", "skip"))
        return
    path = os.path.join(root, "notes", "gather", m.group(1))
    line = int(m.group(2))
    with open(path, encoding="utf-8") as f:
        for i, l in enumerate(f, 1):
            if i == line:
                break
        else:
            out.append((tag, ident, src, "line past EOF", "FAIL"))
            return
    if figure in l:
        out.append((tag, ident, src, "exact", "pass"))
    elif norm(figure) in norm(l):
        out.append((tag, ident, src, "normalised", "pass"))
    else:
        out.append((tag, ident, src, "absent", "FAIL"))

for name in ("docket_align.tsv", "cost_alignments.tsv"):
    path = os.path.join(root, "results", "gather_2320_20261208", name)
    with open(path, encoding="utf-8") as f:
        head = f.readline().rstrip("\n").split("\t")
        idx = {h: i for i, h in enumerate(head)}
        for l in f:
            cells = l.rstrip("\n").split("\t")
            ident = cells[0]
            fig = cells[idx.get("authoritative_figure", 4)]
            src = cells[idx.get("source_note_and_row", idx.get("source_row", 3))]
            check(name, ident, fig, src)

for r in out:
    print("\t".join(r))
print("---")
from collections import Counter
print("pass", sum(1 for r in out if r[-1] == "pass"), "fail", sum(1 for r in out if r[-1] == "FAIL"),
      "skip", sum(1 for r in out if r[-1] == "skip"), "of", len(out))
print(Counter(r[0] for r in out))
