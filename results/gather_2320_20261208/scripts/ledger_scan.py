"""Ledger-side screen for step 2320's forty docketed ids (continuation).

Prints, for each id, every ledger line that carries it as a cell, with the line
number and the last two pipe cells (cost and status for a canonical five-cell
row; hypothesis/cost for a pasted pending-row block). Read-only.
"""
import re
import sys

ideas = sys.argv[1]
ids = [l.strip() for l in open(sys.argv[2]) if l.strip()]
lines = open(ideas, encoding="utf-8").read().splitlines()

for ident in ids:
    pat = re.compile(r"\|\s*" + re.escape(ident) + r"\s*\|")
    hits = [(i + 1, l) for i, l in enumerate(lines) if ident in l and pat.search(l)]
    for n, l in hits:
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        tail = cells[-2:]
        print(f"{ident}\t{n}\t{len(cells)} cells\t{tail[0][:90]}\t{tail[1][:70]}")
    if not hits:
        # also report loose mentions, which are not rows
        loose = [i + 1 for i, l in enumerate(lines) if ident in l]
        print(f"{ident}\t-\tno row\tloose mentions at {loose[:6]}")
