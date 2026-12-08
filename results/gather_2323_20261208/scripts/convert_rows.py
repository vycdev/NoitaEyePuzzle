#!/usr/bin/env python3
"""Convert 8 pasted docketed rows to id-anchored five-cell rows, plus 2 repairs.

Reads notes/IDEAS.md, rewrites only the named lines, writes converted_rows.tsv.
Every replacement is anchored on the exact old line (asserted) so no other line
can change. Run once; it refuses a second run because the anchors vanish.
"""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
IDEAS = ROOT / "notes/IDEAS.md"
OUT = ROOT / "results/gather_2323_20261208/converted_rows.tsv"

UNRUN = "unrun; transcribed from the pasted Tier1 block of 2026-12-02 at step 2323"
STRUCK = "struck at 2237: a pooling audit of our own record, not a test of the eyes"

# id, original line, cost from its own gather row (paste_map.tsv), status
CONVERT = [
    ("I2237-4",  2395, "20–30 min, bookkeeping", UNRUN),
    ("I2237-9",  2400, "20–30 min plus a shuffled-label null", UNRUN),
    ("I2237-10", 2401, "30–45 min, bookkeeping only", STRUCK),
    ("I2237-11", 2402, "15–20 min, no solver", UNRUN),
    ("I2237-15", 2407, "30 min, no solver", UNRUN),
    ("I2237-18", 2411, "20–30 min, bookkeeping; no solver, no fit", UNRUN),
    ("I2240-12", 2013, "20 min, literature comparison", UNRUN),
    ("I2240-16", 2041, "30 min, linear", UNRUN),
]
REPAIR = [("I2258-1", 1378)]


def cells(line):
    s = line.rstrip("\n")
    assert s.startswith("| ") and s.endswith(" |"), s[:50]
    return s[2:-2].split(" | ")


def main():
    lines = IDEAS.read_text(encoding="utf-8").split("\n")
    receipt = []
    work = [(lno, "convert", ident, cost, status) for ident, lno, cost, status in CONVERT]
    work += [(lno, "repair", ident, "", "") for ident, lno in REPAIR]
    for lno, kind, ident, cost, status in sorted(work, reverse=True):
        old = lines[lno - 1]
        if kind == "convert":
            cs = cells(old)
            assert cs[0] == f"2026-12-02 / Tier1 / {ident}", (lno, cs[0])
            assert len(cs) == 4, (ident, len(cs))
            hyp, pred = cs[1], cs[2]
            if ident == "I2237-18":
                # stage 4: escape the pipes in the mathematics clause
                before = hyp
                hyp = hyp.replace("|u| = |v| = h", r"\|u\| = \|v\| = h")
                assert hyp != before, "I2237-18 math clause not found"
            new = f"| {ident} | {hyp} | {pred} | {cost} | {status} |"
        else:
            assert old.startswith("| I2258-1 |"), (lno, old[:30])
            assert old.rstrip().endswith("| 15 min |"), (lno, old[-40:])
            new = old.rstrip() + " unrun |"
        lines[lno - 1] = new
        receipt.append({"id": ident, "ideas_line_at_start": lno, "change": kind,
                        "old_line": old, "new_line": new})
    IDEAS.write_text("\n".join(lines), encoding="utf-8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(receipt[0]), delimiter="\t")
        w.writeheader()
        for r in sorted(receipt, key=lambda r: r["ideas_line_at_start"]):
            w.writerow(r)
    print(f"wrote {len(receipt)} replacements")


if __name__ == "__main__":
    main()
