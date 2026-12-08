#!/usr/bin/env python3
"""Step 2320: for each id, print its gather row's duration-bearing cell(s) and neighbour."""
import re, sys

ROOT = "/Users/vycdev/code/NoitaEyePuzzle"
DUR = re.compile(r"(?<![\w.])(\d+(?:[.,]\d+)?)(?:\s*[-\u2013]\s*(\d+(?:[.,]\d+)?))?\s*(min|mins|minute|minutes|h|hr|hrs|hour|hours|sec|secs|second|seconds|day|days|week|weeks)\b", re.I)

def main():
    for ident in sys.argv[1:]:
        year = re.match(r"^[IF](\d{4})-", ident).group(1)
        path = f"{ROOT}/notes/gather/GATHER_{year}.md"
        found = False
        with open(path, encoding="utf-8") as fh:
            for n, line in enumerate(fh, 1):
                if not line.startswith(f"| {ident} |"):
                    continue
                found = True
                s = line.replace("\\|", "\x00").rstrip("\n")
                cells = [c.replace("\x00", "\\|").strip() for c in s.split("|")]
                print(f"{ident}\t{path.split('/')[-1]}:{n}\tfields={len(cells)}")
                for i, c in enumerate(cells):
                    if i < 2 or not c:
                        continue
                    tag = "DUR" if DUR.search(c) else "   "
                    print(f"   {tag} f{i}: {c[:300]}")
        if not found:
            print(f"{ident}\tNO TABLE ROW FOUND in {path}")

main()
