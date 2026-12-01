#!/usr/bin/env python3
"""Pull the SteamDB branch table out of archived app pages (step 2232).

Reads text dumps made by h2t.py, finds the "Branches" block and prints
name / description / build id / time rows. No network access.
"""
import re
import sys
from pathlib import Path

TIME = re.compile(r"^\d{1,2} [A-Z][a-z]+ \d{4} – \d{2}:\d{2}:\d{2} UTC$")


def rows(lines):
    try:
        i = max(n for n, ln in enumerate(lines) if ln.strip() == "Branches")
    except ValueError:
        return []
    out, cur = [], []
    for ln in lines[i + 1 : i + 80]:
        if ln.strip() in {"Other", "Raw Information", "Launch Options", "Configuration"}:
            break
        if TIME.match(ln.strip()):
            cur.append(ln.strip())
            out.append(cur)
            cur = []
        else:
            cur.append(ln.strip())
    return out


for p in sys.argv[1:]:
    txt = Path(p).read_text(errors="replace").split("\n")
    print(f"== {Path(p).stem}")
    for r in rows(txt):
        print("   ", " | ".join(r)[:160])
