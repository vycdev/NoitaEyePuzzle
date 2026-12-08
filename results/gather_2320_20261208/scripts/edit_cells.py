#!/usr/bin/env python3
"""Step 2320: five cost-cell edits, one folded row, one daily summary. Field 5 only."""
import io, re, sys

ROOT = "/Users/vycdev/code/NoitaEyePuzzle"
P = f"{ROOT}/notes/IDEAS.md"

EDITS = [
    # (1-based line, id that must sit in field 2, old cost cell stripped, new cost cell stripped)
    (1814, "I2251-4", "30 min *(est.)*",
     "~20 min (cost from its own gather row, step 2320)"),
    (240, "I2295-4", "30 min: gap histogram against a shuffled pool",
     "1 h, read off existing gap tables; no key, no search (cost from its own gather row, step 2320)"),
    (1812, "I2251-2", "1 h *(est.)*",
     "~30 min (cost from its own gather row, step 2320)"),
    (1771, "I2248-1", "45 min",
     "~20–30 min, no key fitting, published text only (cost from its own gather row, step 2320)"),
]

def split(line):
    s = line.replace("\\|", "\x00")
    cells = s.split("|")
    return [c.replace("\x00", "\\|") for c in cells]

def main(dry=True):
    lines = open(P, encoding="utf-8").read().split("\n")
    for ln, ident, old, new in EDITS:
        i = ln - 1
        cells = split(lines[i].rstrip("\n"))
        assert cells[1].strip() == ident, (ln, cells[1])
        assert cells[4].strip() == old, (ln, cells[4].strip())
        cells[4] = " " + new + " "
        lines[i] = "|".join(cells)
    print("edits applied:", len(EDITS))
    if not dry:
        open(P, "w", encoding="utf-8").write("\n".join(lines))

if __name__ == "__main__":
    main(dry="--apply" not in sys.argv)
