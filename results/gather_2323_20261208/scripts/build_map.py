#!/usr/bin/env python3
"""Build the 8-row paste map for step 2323. Read-only: no ledger edit.

Cells are split on ' | ' after stripping the outer pipes, so pipes inside
mathematics (|u|) do not split a cell. Each hypothesis/prediction cell is
checked with a plain verbatim substring test against its own gather row.
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
IDEAS = ROOT / "notes/IDEAS.md"
G37 = ROOT / "notes/gather/GATHER_2237.md"
G40 = ROOT / "notes/gather/GATHER_2240.md"
OUT = ROOT / "results/gather_2323_20261208/paste_map.tsv"

# id -> (docket no, IDEAS line at start, gather file, gather line)
SPEC = [
    ("I2237-4",  14, 2395, "G37", 949),
    ("I2237-9",   1, 2400, "G37", 954),
    ("I2237-10", 13, 2401, "G37", 955),
    ("I2237-11",  4, 2402, "G37", 956),
    ("I2237-15", 37, 2407, "G37", 960),
    ("I2237-18", 28, 2411, "G37", 963),
    ("I2240-12",  2, 2013, "G40", 1262),
    ("I2240-16", 33, 2041, "G40", 1266),
]


def cells(line):
    s = line.rstrip("\n")
    assert s.startswith("| ") and s.endswith(" |"), s[:40]
    return s[2:-2].split(" | ")


def main():
    ideas = IDEAS.read_text(encoding="utf-8").split("\n")
    g37 = G37.read_text(encoding="utf-8").split("\n")
    g40 = G40.read_text(encoding="utf-8").split("\n")
    rows = []
    for ident, dno, lno, gfile, glno in SPEC:
        paste = cells(ideas[lno - 1])
        grow = (g37 if gfile == "G37" else g40)[glno - 1]
        gcells = cells(grow)
        if paste[0] != f"2026-12-02 / Tier1 / {ident}":
            sys.exit(f"bad paste anchor at {lno}: {paste[0]!r}")
        gcells = [c for c in gcells if c != ident]
        ghyp, gpred, gcost = gcells[0], gcells[1], gcells[2]
        hyp = paste[1]
        pred = paste[2]
        cost = gcost
        paste_cost_agrees = "yes" if paste[-1] == cost else "no"
        rows.append({
            "id": ident,
            "docket_no": dno,
            "ideas_line_at_start": lno,
            "gather_row": f"{gfile}:{glno}",
            "hypothesis_verbatim_in_gather": "yes" if hyp in grow else "no",
            "prediction_verbatim_in_gather": "yes" if pred in grow else "no",
            "cost": cost,
            "paste_cost_agrees": paste_cost_agrees,
            "cost_printed_by_gather_row": "yes" if cost in grow else "no",
            "status": ("struck at 2237: a pooling audit of our own record, not a test of the eyes"
                       if ident == "I2237-10" else
                       "unrun; transcribed from the pasted Tier1 block of 2026-12-02 at step 2323"),
            "flag": ("cells are paste paraphrases; kept as the paste has them (task stage 1)"
                     if hyp not in grow or pred not in grow else ""),
        })
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter="\t")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r["id"], r["docket_no"], r["hypothesis_verbatim_in_gather"],
              r["prediction_verbatim_in_gather"], "|", r["cost"])


if __name__ == "__main__":
    main()
