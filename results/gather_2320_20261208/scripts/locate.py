#!/usr/bin/env python3
"""Step 2320: final line numbers in notes/IDEAS.md for every id this step cites."""
import re

ROOT = "/Users/vycdev/code/NoitaEyePuzzle"
lines = open(f"{ROOT}/notes/IDEAS.md", encoding="utf-8").read().split("\n")

IDS = ("I2294-2 I2278-5 I2258-1 I2251-4 I2278-1 I2295-4 I2288-7 I2277-10 I2274-20 I2298-6 "
       "I2281-1 I2290-10 I2251-2 I2270-4 I2295-3 I2256-6 I2248-1 I2281-5 I2301-9 I2281-11 "
       "I2247-8 I2281-13 I2274-19 I2288-8 I2274-18 I2244-5 I2288-9 I2234-1 I2237-4 I2237-9 "
       "I2237-10 I2237-11 I2237-15 I2237-18 I2240-12 I2240-16 I2242-7 I2244-17 F2229-17 F2288-26").split()

for i in IDS:
    canon = [n for n, l in enumerate(lines, 1) if l.startswith(f"| {i} ")]
    paste = [n for n, l in enumerate(lines, 1) if f"/ Tier1 / {i} |" in l or f"/ Fact / {i} |" in l]
    any_ = [n for n, l in enumerate(lines, 1) if i in l]
    print(f"{i:<10} canon={canon} paste={paste} anyhits={len(any_)}")
