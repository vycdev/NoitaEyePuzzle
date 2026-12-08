#!/usr/bin/env python3
"""Step 2320, eighth session: re-derive, from scratch, where each of the forty
docketed ids can be found in notes/IDEAS.md at HEAD, and in which row shape.

Fresh implementation: it does not import or copy any earlier session script.
Counts only; no statistic, no test, no Eye-derived file.

Usage: python3 findability_eighth.py <repo_root> > findability_eighth.tsv
"""
import re
import sys
import pathlib

root = pathlib.Path(sys.argv[1])

docket = []
with open(root / "results/gather_2307_20261208/docket.tsv", encoding="utf-8") as f:
    header = f.readline().rstrip("\n").split("\t")
    for line in f:
        if not line.strip():
            continue
        docket.append(line.rstrip("\n").split("\t"))

ideas_path = root / "notes/IDEAS.md"
lines = ideas_path.read_text(encoding="utf-8").splitlines()

# A canonical row: the line starts with a pipe, the id is the first cell.
canonical = {}
# A pasted row: the line starts with `| 2026-` and the id sits in a later cell.
pasted = {}
for i, ln in enumerate(lines, 1):
    s = ln.lstrip()
    if not s.startswith("|"):
        continue
    cells = [c.strip() for c in s.strip().strip("|").split("|")]
    if not cells:
        continue
    first = cells[0]
    m = re.fullmatch(r"\*{0,2}([IF]\d{4}-\d{1,2}[a-z]?)\*{0,2}", first)
    if m:
        canonical.setdefault(m.group(1), []).append(i)
        continue
    if first.startswith("2026-"):
        # pasted lane-2 shape: `2026-12-02 / Tier1 / I2237-4`
        m2 = re.search(r"(?<![0-9A-Za-z])([IF]\d{4}-\d{1,2}[a-z]?)(?![0-9A-Za-z])", first)
        if m2:
            pasted.setdefault(m2.group(1), []).append(i)

print("id\thits_total\tcanonical_lines\tpasted_lines\tclass")
canon = pastedn = absent = 0
for row in docket:
    ids = [row[1]] + [x.strip() for x in row[2].split(",") if x.strip()]
    main = row[1]
    hit_lines = [i for i, ln in enumerate(lines, 1)
                 if re.search(r"(?<![0-9A-Za-z])" + re.escape(main) + r"(?![0-9A-Za-z])", ln)]
    c = canonical.get(main, [])
    p = pasted.get(main, [])
    if c:
        cls = "canonical"
        canon += 1
    elif p:
        cls = "pasted"
        pastedn += 1
    else:
        cls = "absent"
        absent += 1
    print("\t".join([main, str(len(hit_lines)), ",".join(map(str, c)) or "-",
                     ",".join(map(str, p)) or "-", cls]))

print(f"# totals: canonical {canon}, pasted {pastedn}, absent {absent}, "
      f"sum {canon + pastedn + absent}", file=sys.stderr)
