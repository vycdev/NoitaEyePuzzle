#!/usr/bin/env python3
"""Stage 5-6 audit for step 2323. Read-only; writes audit.tsv and counts.txt."""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
IDEAS = ROOT / "notes/IDEAS.md"
OUTDIR = ROOT / "results/gather_2323_20261208"
IDS = ["I2237-4", "I2237-9", "I2237-10", "I2237-11", "I2237-15",
       "I2237-18", "I2240-12", "I2240-16", "I2258-1"]


def cells(line):
    s = line.rstrip("\n")
    # unescape escaped pipes before splitting so they do not split a cell
    s = s.replace(r"\|", "\x01")
    assert s.startswith("| ") and s.endswith(" |"), s[:50]
    return [c.replace("\x01", r"\|") for c in s[2:-2].split(" | ")]


def main():
    lines = IDEAS.read_text(encoding="utf-8").split("\n")
    rows = []
    counts = []
    for ident in IDS:
        anchored = [i + 1 for i, l in enumerate(lines) if re.match(rf"^\|\s*{re.escape(ident)}\s*\|", l)]
        rowwise = [i + 1 for i, l in enumerate(lines) if l.startswith("|") and ident in l]
        assert len(anchored) == 1, (ident, anchored)
        cs = cells(lines[anchored[0] - 1])
        assert len(cs) == 5, (ident, len(cs), cs)
        status = cs[4]
        ok = ("struck at 2237" in status) if ident == "I2237-10" else True
        assert ok, (ident, status)
        rows.append({"id": ident, "line_now": anchored[0], "cells": len(cs),
                     "anchored_rows": len(anchored), "row_shaped_only": len(rowwise),
                     "status_cell": status, "pass": "yes"})
    total = sum(1 for l in lines if re.match(r"^\|\s*I[0-9]", l))
    counts.append(("id_anchored_rows", total))
    diff = subprocess.run(["git", "diff", "--numstat", "notes/IDEAS.md"],
                          cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    counts.append(("numstat", diff))
    (OUTDIR / "audit.tsv").write_text(
        "\t".join(rows[0]) + "\n" + "\n".join("\t".join(str(r[k]) for k in r) for r in rows) + "\n",
        encoding="utf-8")
    (OUTDIR / "counts.txt").write_text(
        "count_before = 605\ncount_after = %d\n%s\n" % (total, diff), encoding="utf-8")
    for r in rows:
        print(r["id"], r["line_now"], r["cells"], r["status_cell"][:60])
    print("total", total, "| numstat", diff)


if __name__ == "__main__":
    main()
