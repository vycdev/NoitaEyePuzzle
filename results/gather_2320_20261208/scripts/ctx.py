#!/usr/bin/env python3
"""Step 2320: compact view of each id's gather row: duration tokens in context + tail cell."""
import re, sys

ROOT = "/Users/vycdev/code/NoitaEyePuzzle"
DUR = re.compile(r"(?<![\w.])\d+(?:[.,]\d+)?(?:\s*[-\u2013]\s*\d+(?:[.,]\d+)?)?\s*(?:min|mins|minute|minutes|h|hr|hrs|hour|hours|sec|secs|second|seconds|day|days|week|weeks)\b", re.I)

def main():
    for ident in sys.argv[1:]:
        year = re.match(r"^[IF](\d{4})-", ident).group(1)
        path = f"{ROOT}/notes/gather/GATHER_{year}.md"
        with open(path, encoding="utf-8") as fh:
            for n, line in enumerate(fh, 1):
                if not line.startswith(f"| {ident} |"):
                    continue
                s = line.replace("\\|", "\x00").rstrip("\n")
                cells = [c.replace("\x00", "\\|").strip() for c in s.split("|")]
                nonempty = [(i, c) for i, c in enumerate(cells) if c and i >= 2]
                print(f"### {ident} {path.split('/')[-1]}:{n} fields={len(cells)}")
                for i, c in nonempty:
                    for m in DUR.finditer(c):
                        a = max(0, m.start() - 70); b = min(len(c), m.end() + 70)
                        print(f"   DUR f{i}: ...{c[a:b]}...")
                i, tail = nonempty[-1]
                print(f"   TAIL f{i}: {tail[:180]}")
                print()

main()
