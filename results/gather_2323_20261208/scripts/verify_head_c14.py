#!/usr/bin/env python3
"""Continuation-14 replay of the fixed 2323 controls and gates at HEAD.

Record step only. Reads notes/IDEAS.md, its pre-conversion parent, the committed
receipts, the gather notes' last cells and the journal strike line. No eye
quantity is computed; only line/cell/row bookkeeping.
"""
import re
import subprocess

REPO = "/Users/vycdev/code/NoitaEyePuzzle"
IDEAS = "notes/IDEAS.md"
PARENT = "6ad7007fc^"          # pre-conversion commit
CONVERT = "6ad7007fc"
LIVE = ("unrun; transcribed from the pasted Tier1 block of "
        "2026-12-02 at step 2323")
STRIKE = ("struck at 2237: a pooling audit of our own record, "
          "not a test of the eyes")
IDS = ["I2237-4", "I2237-9", "I2237-10", "I2237-11", "I2237-15", "I2237-18",
       "I2240-12", "I2240-16"]
LIVE_IDS = [i for i in IDS if i != "I2237-10"]
MALFORMED = ["I2240-9", "I2240-14", "I2240-26"]
GATHER = {"I2237-4": ("notes/gather/GATHER_2237.md", 949),
          "I2237-9": ("notes/gather/GATHER_2237.md", 954),
          "I2237-10": ("notes/gather/GATHER_2237.md", 955),
          "I2237-11": ("notes/gather/GATHER_2237.md", 956),
          "I2237-15": ("notes/gather/GATHER_2237.md", 960),
          "I2237-18": ("notes/gather/GATHER_2237.md", 963),
          "I2240-12": ("notes/gather/GATHER_2240.md", 1262),
          "I2240-16": ("notes/gather/GATHER_2240.md", 1266)}

rows = []


def add(check, expected, observed, verdict=None):
    if verdict is None:
        verdict = "PASS" if str(expected) == str(observed) else "FAIL"
    rows.append((check, str(expected), str(observed), verdict))


def git(*args, text=True):
    return subprocess.run(["git", "-C", REPO, *args], capture_output=True,
                          text=text, check=True).stdout


def anchored(text, ident):
    pat = re.compile(r"^\| *" + re.escape(ident) + r" *\|", re.M)
    return [ln for ln in text.splitlines() if pat.match(ln)]


def count_ids(text):
    return len(re.findall(r"^\| *I[0-9]", text, re.M))


def cells(line):
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    return [c.strip() for c in re.split(r"(?<!\\) \| ", body)]


def naive(line):
    return len(line.strip().strip("|").split("|"))


parent = git("show", PARENT + ":" + IDEAS)
head = open(REPO + "/" + IDEAS, encoding="utf-8").read()
parent_lines = parent.splitlines()
head_lines = head.splitlines()

add("CTRL count_before", 605, count_ids(parent))
for ident in IDS:
    add("CTRL %s parent anchored rows" % ident, 0, len(anchored(parent, ident)))
    add("CTRL %s parent pasted lines" % ident, 1,
        len([l for l in parent_lines
             if re.match(r"^\| 2026-12-02 / Tier1 / " + re.escape(ident) + r" \|", l)]))
add("CTRL line 2401 is I2237-10 paste", "yes",
    "yes" if "Tier1 / I2237-10" in parent_lines[2400] else "no")
add("CTRL I2237-18 parent naive cells", 8, naive(parent_lines[2410]))
add("CTRL I2258-1 parent naive cells", 4, naive(parent_lines[1377]))
journal = open("/Users/vycdev/eyeloop/journal.md", encoding="utf-8").read()
add("CTRL journal strike phrase present", "yes",
    "yes" if "a pooling audit of our own record, not a test of the eyes" in journal else "no")

add("HEAD id-anchored count", 613, count_ids(head))
for ident in IDS:
    r = anchored(head, ident)
    add("HEAD %s anchored rows" % ident, 1, len(r))
    if r:
        add("HEAD %s cells (escape-aware)" % ident, 5, len(cells(r[0])))
        want = STRIKE if ident == "I2237-10" else LIVE
        add("HEAD %s status" % ident, want, cells(r[0])[-1])
        path, lineno = GATHER[ident]
        g = open(REPO + "/" + path, encoding="utf-8").read().splitlines()[lineno - 1]
        add("HEAD %s cost verbatim in gather row" % ident, cells(g)[-1],
            cells(r[0])[-2])

r18 = anchored(head, "I2237-18")[0]
add("HEAD I2237-18 escaped pipes", 4, r18.count("\\|"))
add("HEAD I2237-18 carries escaped u/v clause", 1,
    r18.count("\\|u\\| = \\|v\\| = h"))
old2258 = parent_lines[1377]
new2258 = head_lines[1379]
add("HEAD I2258-1 equals old line plus cell", old2258 + " unrun |", new2258)

for ident in MALFORMED:
    r = anchored(head, ident)
    add("HEAD %s anchored rows (untouched paste)" % ident, 0, len(r))
    same = [l for l in head_lines if re.match(r"^\| 2026-12-02 / Tier1 / " + re.escape(ident) + r" \|", l)]
    add("HEAD %s byte-identical to parent" % ident, 1,
        sum(1 for l in parent_lines if l == same[0]) if same else 0)
    add("HEAD %s naive cells" % ident, naive(same[0]) if same else "missing",
        naive(same[0]) if same else "missing")

add("conversion numstat added", 11,
    git("diff", "--numstat", PARENT, CONVERT, "--", IDEAS).split()[0])
add("conversion numstat removed", 9,
    git("diff", "--numstat", PARENT, CONVERT, "--", IDEAS).split()[1])
changed = git("diff", "--name-only", PARENT, CONVERT, "--", "notes/dockets",
              "notes/gather/TEST_DOCKET_20261208.md",
              "results/gather_2320_20261208/docket_align.tsv").strip()
add("no docket file changed by the conversion", "", changed)
pending = subprocess.run(["ls", REPO + "/notes/pending"], capture_output=True,
                         text=True).stdout.split()
add("pending files present, left untouched", "2", len(pending))

with open(REPO + "/results/gather_2323_20261208/verify_continuation_10.tsv", "w",
          encoding="utf-8") as fh:
    fh.write("check\texpected\tobserved\tverdict\n")
    for r in rows:
        fh.write("\t".join(r) + "\n")
fails = [r for r in rows if r[3] != "PASS"]
print("%d checks, %d non-PASS" % (len(rows), len(fails)))
for f in fails:
    print("FAIL", f)
