"""Pointer check: does each receipt's cited gather line actually carry the id?

Read-only. Prints one row per receipt line: id, cited note:line, whether the id
appears on that line at all, and whether it appears as the row's first cell.
"""
import os
import re
import sys

root = sys.argv[1]
for name in ("docket_align.tsv", "cost_alignments.tsv"):
    path = os.path.join(root, "results", "gather_2320_20261208", name)
    with open(path, encoding="utf-8") as f:
        head = f.readline().rstrip("\n").split("\t")
        idx = {h: i for i, h in enumerate(head)}
        for l in f:
            cells = l.rstrip("\n").split("\t")
            ident = cells[idx["id"]] if "id" in idx else cells[0]
            src = cells[idx.get("source_note_and_row", idx.get("source_row", 3))]
            m = re.match(r"(GATHER_\d+\.md):(\d+)", src.strip())
            if not m:
                print(f"{name}\t{ident}\t{src}\tNO_LINE")
                continue
            with open(os.path.join(root, "notes", "gather", m.group(1)), encoding="utf-8") as nf:
                lines = nf.read().splitlines()
            n = int(m.group(2))
            line = lines[n - 1] if n - 1 < len(lines) else ""
            first = line.strip().strip("|").split("|")[0].strip()
            verdict = "first_cell" if first == ident else ("mentioned" if ident in line else "ABSENT")
            print(f"{name}\t{ident}\t{m.group(0)}\t{verdict}\t{first[:40]}")
