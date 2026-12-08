#!/usr/bin/env python3
"""Step 2320: pull each docket id's own gather-table row (read-only)."""
import json, re, sys

ROOT = "/Users/vycdev/code/NoitaEyePuzzle"

def gather_row(ident):
    year = re.match(r"^[IF](\d{4})-", ident).group(1)
    path = f"{ROOT}/notes/gather/GATHER_{year}.md"
    hits = []
    with open(path, encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            if line.startswith(f"| {ident} |"):
                s = line.replace("\\|", "\x00").rstrip("\n")
                cells = [c.replace("\x00", "\\|") for c in s.split("|")]
                hits.append((n, len(cells), cells))
    return path, hits

def main():
    ids = sys.argv[1:]
    for ident in ids:
        path, hits = gather_row(ident)
        print(f"### {ident}  ({path.split('/')[-1]}, {len(hits)} table row(s))")
        for n, nf, cells in hits:
            print(f"  line {n} fields={nf}")
            for i, c in enumerate(cells):
                if i in (0, 1):
                    continue
                print(f"    f{i}: {c.strip()}")
        print()

main()
