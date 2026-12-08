#!/usr/bin/env python3
"""Continuation 16 replay of the 2323 controls and gates, written fresh for this sitting.

Read-only: reads the ledger through git plumbing at HEAD and at the conversion
commit's parent, so the working tree does not enter the check. Writes one TSV of
check / expected / actual / verdict. No Eye-derived file is opened; nothing is
fitted, tested or computed.
"""
import re
import subprocess

REPO = "/Users/vycdev/code/NoitaEyePuzzle"
CONV = "6ad7007fc"          # the conversion commit
IDS = ["I2237-4", "I2237-9", "I2237-10", "I2237-11", "I2237-15", "I2237-18",
       "I2240-12", "I2240-16"]
LIVE = [i for i in IDS if i != "I2237-10"]
LIVE_STATUS = "unrun; transcribed from the pasted Tier1 block of 2026-12-02 at step 2323"
STRIKE = "struck at 2237: a pooling audit of our own record, not a test of the eyes"
ANCHOR = re.compile(r"^\| *I[0-9]")
UNDOCKETED = ["I2240-9", "I2240-14", "I2240-26"]


def git(*args):
    return subprocess.run(["git", "-C", REPO, *args], check=True,
                          capture_output=True, text=True).stdout


def lines_at(rev):
    return git("show", f"{rev}:notes/IDEAS.md").splitlines()


def anchored(line, ident):
    return re.match(r"^\| *" + re.escape(ident) + r" *\|", line) is not None


def split_cells(line):
    body = line.replace("\\|", "\x00").strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    return [c.strip().replace("\x00", "\\|") for c in body.split(" | ")]


def naive_cells(line):
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    return [c for c in body.split("|")]


def paste_lines(lines, ident):
    return [i for i, l in enumerate(lines, 1) if f"/ {ident} |" in l]


def find_row(lines, ident):
    hits = [(i, l) for i, l in enumerate(lines, 1) if anchored(l, ident)]
    assert len(hits) == 1, (ident, hits)
    return hits[0]


rows = []


def check(name, expected, actual):
    rows.append((name, str(expected), str(actual),
                 "PASS" if str(expected) == str(actual) else "FAIL"))


parent = lines_at(f"{CONV}^")
head = lines_at("HEAD")
conv = lines_at(CONV)

# --- fixed positive controls, re-read at the conversion parent -------------
check("CTRL parent id-anchored count", 605, sum(1 for l in parent if ANCHOR.match(l)))
check("CTRL parent line 2401 is I2237-10 paste", True,
      "Tier1 / I2237-10" in parent[2400])
for ident in IDS:
    check(f"CTRL parent {ident} anchored rows", 0,
          sum(1 for l in parent if anchored(l, ident)))
    check(f"CTRL parent {ident} pasted lines", 1, len(paste_lines(parent, ident)))
ip = [l for l in parent if "/ I2237-18 |" in l][0]
check("CTRL parent I2237-18 naive cells", 8, len(naive_cells(ip)))
check("CTRL parent I2258-1 naive cells", 4, len(naive_cells(find_row(parent, "I2258-1")[1])))

# --- Stage-5 gates at HEAD ------------------------------------------------
check("GATE head id-anchored count", 613, sum(1 for l in head if ANCHOR.match(l)))
check("GATE head converted-row count rose by 8", 8,
      sum(1 for l in head if ANCHOR.match(l)) - sum(1 for l in parent if ANCHOR.match(l)))
for ident in IDS:
    line_no, line = find_row(head, ident)
    check(f"GATE head {ident} anchored rows", 1,
          sum(1 for l in head if anchored(l, ident)))
    check(f"GATE head {ident} grep -F occurrences", 1,
          sum(1 for l in head if f"| {ident} |" in l))
    check(f"GATE head {ident} five cells", 5, len(split_cells(line)))
    check(f"GATE head {ident} status", STRIKE if ident == "I2237-10" else LIVE_STATUS,
          split_cells(line)[4])
    check(f"GATE head {ident} single row line, no second row-shaped line",
          1, len([l for l in head if l.lstrip().startswith("|") and ident in l]))

# a transcribed row keeps its paste wording; verified by the conversion receipt
check("GATE I2237-18 escaped pipes", 4,
      find_row(head, "I2237-18")[1].count("\\|"))
check("GATE I2237-18 five cells under escape-aware split", 5,
      len(split_cells(find_row(head, "I2237-18")[1])))
check("GATE I2258-1 is old line plus a status cell", True,
      find_row(head, "I2258-1")[1] == find_row(parent, "I2258-1")[1] + " unrun |")

# --- untouched undocketed malformed pastes -------------------------------
for ident in UNDOCKETED:
    p = [l for l in parent if f"/ {ident} |" in l]
    h = [l for l in head if f"/ {ident} |" in l]
    check(f"GATE undocketed {ident} untouched", True, p == h and len(p) == 1)

# --- conversion commit scope ---------------------------------------------
numstat = git("show", "--numstat", "--format=", CONV, "--", "notes/IDEAS.md").strip()
check("GATE conversion numstat", "11\t9\tnotes/IDEAS.md", numstat)
touched = git("show", "--name-only", "--format=", CONV).split()
check("GATE no docket/pending/lane note in conversion commit", 0,
      len([f for f in touched if re.search(r"docket|pending|2321|2324", f)]))
check("GATE no Eye-derived file in conversion commit", 0,
      len([f for f in touched if re.search(r"scratch|finnish_language_fixture", f)]))

# --- daily summary: present, five sentences ------------------------------
summary = [l for l in head if l.startswith("**Daily summary, 2026-12-08 (step 2323")]
check("GATE daily summary present", 1, len(summary))
sent = [s for s in re.split(r"(?<=\.)\s+", summary[0].strip()) if s]
check("GATE daily summary sentence count", 5, len(sent))
check("GATE daily summary says four pipes", True, "four pipe characters" in summary[0])

with open(f"{REPO}/results/gather_2323_20261208/verify_continuation_12.tsv", "w") as fh:
    fh.write("check\texpected\tactual\tverdict\n")
    for r in rows:
        fh.write("\t".join(r) + "\n")
fails = [r for r in rows if r[3] != "PASS"]
print(f"{len(rows)} checks, {len(fails)} non-PASS")
for f in fails:
    print("FAIL", f)
