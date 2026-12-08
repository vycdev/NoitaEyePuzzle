#!/usr/bin/env python3
"""Continuation 18 replay of the 2323 gates, written fresh for this sitting.

Read-only: reads notes/IDEAS.md through git plumbing at HEAD and at the
conversion commit's parent, so the working tree does not enter the check.
Writes one TSV of check / expected / actual / verdict. No Eye-derived file is
opened; nothing is fitted, tested, fetched or computed.
"""
import re
import subprocess

REPO = "/Users/vycdev/code/NoitaEyePuzzle"
CONV = "6ad7007fc"          # the 2323 conversion commit
IDS = ["I2237-4", "I2237-9", "I2237-10", "I2237-11", "I2237-15", "I2237-18",
       "I2240-12", "I2240-16"]
LIVE = [i for i in IDS if i != "I2237-10"]
LIVE_STATUS = "unrun; transcribed from the pasted Tier1 block of 2026-12-02 at step 2323"
STRIKE = "struck at 2237: a pooling audit of our own record, not a test of the eyes"
ANCHOR = re.compile(r"^\| *I[0-9]")
UNDOCKETED = ["I2240-9", "I2240-14", "I2240-26"]

rows = []


def check(name, expected, actual):
    verdict = "PASS" if expected == actual else "FAIL"
    rows.append((name, str(expected), str(actual), verdict))


def git(*args):
    return subprocess.run(["git", "-C", REPO, *args], check=True,
                          capture_output=True, text=True).stdout


def lines_at(rev):
    return git("show", f"{rev}:notes/IDEAS.md").splitlines()


def anchored(line, ident):
    return re.match(r"^\| *" + re.escape(ident) + r" *\|", line) is not None


def cells(line):
    body = line.replace("\\|", "\x00").strip()
    body = body[1:] if body.startswith("|") else body
    body = body[:-1] if body.endswith("|") else body
    return [c.strip().replace("\x00", "\\|") for c in body.split(" | ")]


def naive(line):
    body = line.strip()
    body = body[1:] if body.startswith("|") else body
    body = body[:-1] if body.endswith("|") else body
    return body.split("|")


def count_anchor(lines):
    return sum(1 for l in lines if ANCHOR.match(l))


def one_row(lines, ident):
    hits = [l for l in lines if anchored(l, ident)]
    assert len(hits) == 1, (ident, len(hits))
    return hits[0]


head = lines_at("HEAD")
parent = lines_at(f"{CONV}^")
work = open(f"{REPO}/notes/IDEAS.md", encoding="utf-8").read().splitlines()

check("parent id-anchored count", 605, count_anchor(parent))
check("HEAD id-anchored count", 613, count_anchor(head))
check("working ledger equals HEAD", True, work == head)

for ident in IDS:
    check(f"{ident}: one anchored row", 1, sum(1 for l in head if anchored(l, ident)))
    check(f"{ident}: one anchored row in working tree", 1,
          sum(1 for l in work if anchored(l, ident)))
    check(f"{ident}: five cells", 5, len(cells(one_row(head, ident))))
    check(f"{ident}: one paste in parent", 1,
          sum(1 for l in parent if f"/ {ident} |" in l))
    check(f"{ident}: no paste left at HEAD", 0,
          sum(1 for l in head if f"/ {ident} |" in l))

for ident in LIVE:
    check(f"{ident}: live status", LIVE_STATUS, cells(one_row(head, ident))[4])
check("I2237-10: strike status", STRIKE, cells(one_row(head, "I2237-10"))[4])
check("I2237-10: still findable by exact id", 1,
      sum(1 for l in head if l.startswith("| I2237-10 |")))

row18 = one_row(head, "I2237-18")
check("I2237-18: four escaped pipes", 4, row18.count("\\|"))
check("I2237-18: mathematics clause escaped",
      True, "\\|u\\| = \\|v\\| = h" in row18)
check("I2237-18: escape-aware split is five cells", 5, len(cells(row18)))

row2258 = one_row(head, "I2258-1")
check("I2258-1: five cells", 5, len(cells(row2258)))
check("I2258-1: fifth cell is unrun", "unrun", cells(row2258)[4])
check("I2258-1: parent line plus ' unrun |'", True,
      row2258 == [l for l in parent if anchored(l, "I2258-1")][0] + " unrun |")

for ident, n in zip(UNDOCKETED, (10, 6, 6)):
    def paste(lines, ident=ident):
        hits = [l for l in lines if f"/ {ident} |" in l]
        assert len(hits) == 1, (ident, len(hits))
        return hits[0]

    check(f"{ident}: still one undocketed paste", 1,
          sum(1 for l in head if f"/ {ident} |" in l))
    check(f"{ident}: naive cells unchanged", n, len(naive(paste(head))))
    check(f"{ident}: byte-identical to parent", True, paste(head) == paste(parent))

check("conversion commit numstat", ["11", "9"], git(
    "diff", "--numstat", f"{CONV}^", CONV, "--", "notes/IDEAS.md").split()[:2])
changed = [l for l in git("diff", "--name-only", f"{CONV}^", CONV).splitlines()]
check("conversion commit touched no docket/pending file", True,
      all("docket" not in p and "pending" not in p for p in changed))

with open(f"{REPO}/results/gather_2323_20261208/verify_continuation_13.tsv",
          "w", encoding="utf-8") as fh:
    fh.write("check\texpected\tactual\tverdict\n")
    for r in rows:
        fh.write("\t".join(r) + "\n")

fails = [r for r in rows if r[3] != "PASS"]
print(f"{len(rows)} checks, {len(fails)} non-PASS")
for r in fails:
    print(r)
