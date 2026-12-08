"""Continuation of step 2320: correct five cells of this step's own docket_align.tsv.

Read-only elsewhere. Every change is inside results/gather_2320_20261208/, this
step's own receipt; the docket, the ledger and every other lane's note are not
touched. Each change is named in the continuation section of DOCKET_2320.md.
"""
import sys

path = "results/gather_2320_20261208/docket_align.tsv"
rows = open(path, encoding="utf-8").read().splitlines()
head, body = rows[0], rows[1:]

FIX = {
    "I2240-12": {
        2: "20 min, arithmetic on published numbers (IDEAS.md:2013)",
        3: "20 min, literature comparison (GATHER_2240.md:1262)",
        5: "keep, resolved by pointer; the paste and the note agree on 20 min and differ in wording",
    },
    "I2237-4": {
        4: "GATHER_2237.md:949",
        5: "update docket cell to 20–30 min, bookkeeping (source pointer corrected 953→949: 953 is I2237-8's row)",
    },
    "I2244-17": {
        4: "GATHER_2244.md:578 + ## Iteration 2244 result",
    },
    "F2288-26": {
        4: "GATHER_2288.md:271 (fact table)",
    },
    "I2237-18": {
        2: "20–30 min, a few thousand integer comparisons, no cell table, no solver (IDEAS.md:2411)",
        5: "keep, resolved by pointer; the paste and the note agree on 20–30 min and differ in wording",
    },
}

out = [head]
for l in body:
    cells = l.split("\t")
    if cells[0] in FIX:
        for i, v in FIX[cells[0]].items():
            cells[i] = v
        print("fixed", cells[0], sorted(FIX[cells[0]]))
    out.append("\t".join(cells))
open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")
