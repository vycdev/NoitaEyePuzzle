"""Check docket_align's claimed ledger cell against the line it cites.

Read-only. For each row whose ledger_cell_after ends in "(IDEAS.md:N)", read line
N of notes/IDEAS.md, take its last-but-one pipe cell (the pasted cost cell) and
report whether the claimed text occurs in the line at all.
"""
import re
import sys

root = sys.argv[1]
rows = open(f"{root}/results/gather_2320_20261208/docket_align.tsv", encoding="utf-8").read().splitlines()[1:]
ideas = open(f"{root}/notes/IDEAS.md", encoding="utf-8").read().splitlines()
for l in rows:
    c = l.split("\t")
    ident, claimed = c[0], c[2]
    m = re.search(r"\(IDEAS\.md:(\d+)\)", claimed)
    if not m:
        continue
    n = int(m.group(1))
    line = ideas[n - 1]
    core = re.sub(r"\s*\(IDEAS\.md:\d+\)\s*$", "", claimed)
    verdict = "exact" if core in line else "ABSENT"
    print(f"{ident}\t{n}\t{verdict}\tclaimed={core[:70]}\tactual_last_cell={line.strip().strip('|').split('|')[-1].strip()[:70]}")
