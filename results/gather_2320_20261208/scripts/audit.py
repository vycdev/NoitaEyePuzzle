#!/usr/bin/env python3
"""Step 2320: audit.tsv + COUNTS.txt after every edit is in place."""
import csv, re, subprocess

ROOT = "/Users/vycdev/code/NoitaEyePuzzle"
OUT = f"{ROOT}/results/gather_2320_20261208"

def count_rows(text):
    return len([l for l in text.split("\n") if re.match(r"^\| *I[0-9]", l)])

now = open(f"{ROOT}/notes/IDEAS.md", encoding="utf-8").read()
head = subprocess.run(["git", "-C", ROOT, "show", "HEAD:notes/IDEAS.md"],
                      capture_output=True, text=True, check=True).stdout
numstat = subprocess.run(["git", "-C", ROOT, "diff", "--numstat", "notes/IDEAS.md"],
                         capture_output=True, text=True, check=True).stdout.split()

ROWS = [
 ["ledger rows before", count_rows(head), "grep -cE '^\\| *I[0-9]' notes/IDEAS.md at HEAD"],
 ["ledger rows after", count_rows(now), "same grep in the worktree"],
 ["pending files before", 0, "notes/pending/ does not exist"],
 ["pending files after", 0, "notes/pending/ still does not exist"],
 ["lines added to IDEAS.md", numstat[0], "git diff --numstat: 4 replaced halves + 18 new lines (2 daily summary, 16 folded-row block)"],
 ["lines removed from IDEAS.md", numstat[1], "the four replaced cost lines"],
 ["existing lines changed", 4, "I2295-4, I2248-1, I2251-2, I2251-4"],
 ["changed fields per line", 1, "each of the four lines differs in pipe field 5 only (fielddiff.py: changed fields=[4], 0-based)"],
 ["status or verdict cells changed on existing rows", 0, "fielddiff reports no other field"],
 ["rows added", 1, "I2242-7, transcribed from GATHER_2242.md:295"],
 ["rows deleted", 0, ""],
 ["new-row cells verbatim in the gather note", "3/3", "hypothesis, prediction and cost compare equal to the note's cells"],
 ["new id hits in IDEAS.md before", 0, "grep -cF 'I2242-7' at HEAD"],
 ["new id hits in IDEAS.md after", 1, "grep -cF 'I2242-7' in the worktree (row only; the block prose says 'the id')"],
 ["cost cells corrected", 4, "3 of the declared 25, plus I2248-1 outside it (disclosed)"],
 ["cost cells left byte-identical", 21, "20 of the 25 whose ledger figure already matches, and 2 unresolved inside the 25"],
 ["cost cells unresolved", 2, "I2294-2 and I2277-10: their notes print no time figure"],
 ["shortlist lines changed", 1, "notes/GATHER_SHORTLIST.md:24 cost only (I2295-4, rank 9)"],
 ["arithmetic at 83, 1,027, the window lengths or the panel counts", 0, "none performed"],
 ["tests run", 0, ""],
 ["network requests", 0, ""],
 ["image reads", 0, ""],
 ["Eye input reads", 0, ""],
]

with open(f"{OUT}/audit.tsv", "w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh, delimiter="\t", lineterminator="\n")
    w.writerow(["check", "value", "method"])
    for r in ROWS:
        w.writerow(r)

with open(f"{OUT}/COUNTS.txt", "w", encoding="utf-8") as fh:
    fh.write("step 2320 (lane 1), 2026-12-08\n")
    fh.write("sources 0\ninformation items 0\nideas 0\n")
    fh.write("(one existing gather row, I2242-7, was folded into the ledger; no new idea was proposed)\n")
    fh.write("ledger rows: 604 before, 605 after\n")
    fh.write("docket ids reconciled: 40 (18 unit-or-wording-only + 7 figure-differing + 3 identical + 12 no-ledger-row)\n")
    fh.write("orphans: 2 struck, 2 facts kept out, 7 already in IDEAS.md pasted blocks, 1 folded as a new row\n")
    fh.write("prices: 4 corrected, 21 left byte-identical (20 matching, 2 of them unresolved), 2 unresolved\n")
    fh.write("pending files at close: 0\n")
print(open(f"{OUT}/COUNTS.txt").read())
