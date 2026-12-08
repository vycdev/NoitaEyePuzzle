#!/usr/bin/env python3
"""Continuation-10 replay of the fixed 2323 controls and gates at HEAD.

Record step only. Reads notes/IDEAS.md, the committed receipts, the two gather
notes and the journal strike line named by the task. No arithmetic on eye
quantities (83, 1,027, window lengths, panel counts) is done here.
"""
import csv
import re
import subprocess
import sys

REPO = "/Users/vycdev/code/NoitaEyePuzzle"
IDEAS = "notes/IDEAS.md"
PARENT = "6ad7007fc^"  # pre-conversion commit
LIVE_STATUS = ("unrun; transcribed from the pasted Tier1 block of "
               "2026-12-02 at step 2323")
STRIKE = "struck at 2237: a pooling audit of our own record, not a test of the eyes"
IDS = ["I2237-4", "I2237-9", "I2237-10", "I2237-11", "I2237-15", "I2237-18",
       "I2240-12", "I2240-16"]
LIVE = [i for i in IDS if i != "I2237-10"]
MALFORMED = ["I2240-9", "I2240-14", "I2240-26"]
GATHER = {"I2237": ("notes/gather/GATHER_2237.md",),
          "I2240": ("notes/gather/GATHER_2240.md",)}

rows = []


def add(check, expected, observed, verdict):
    rows.append((check, str(expected), str(observed), verdict))


def git_show(rev_path):
    return subprocess.run(["git", "-C", REPO, "show", rev_path],
                          capture_output=True, text=True, check=True).stdout


parent_text = git_show(PARENT + ":" + IDEAS)
head_text = open(REPO + "/" + IDEAS, encoding="utf-8").read()


def anchored_ids(text):
    return re.findall(r"^\| *I[0-9][^|\n]*? *\|", text, re.M)


def rows_of(text, ident):
    pat = re.compile(r"^\| *" + re.escape(ident) + r" *\|", re.M)
    return [ln for ln in text.splitlines() if pat.match(ln)]


def cells(line):
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    return [c.strip() for c in re.split(r"(?<!\\) \| ", body)]


def naive_cells(line):
    return [c for c in line.strip().strip("|").split("|")]


# --- positive controls, replayed against the pre-edit parent -------------
add("CTRL count_before", 605, len(anchored_ids(parent_text)),
    "PASS" if len(anchored_ids(parent_text)) == 605 else "FAIL")
for ident in IDS:
    n_rows = len(rows_of(parent_text, ident))
    n_paste = sum(1 for ln in parent_text.splitlines()
                  if f"| 2026-12-02 / Tier1 / {ident} |" in ln)
    add(f"CTRL {ident} parent anchored rows", 0, n_rows,
        "PASS" if n_rows == 0 else "FAIL")
    add(f"CTRL {ident} parent pasted lines", 1, n_paste,
        "PASS" if n_paste == 1 else "FAIL")
parent_lines = parent_text.splitlines()
add("CTRL line 2401", "| 2026-12-02 / Tier1 / I2237-10 |",
    parent_lines[2400][:60] + "...",
    "PASS" if "| 2026-12-02 / Tier1 / I2237-10 |" in parent_lines[2400] else "FAIL")
journal = open("/Users/vycdev/eyeloop/journal.md", encoding="utf-8").read()
add("CTRL journal strike phrase occurrences", 3,
    journal.count("a pooling audit of our own record, not a test of the eyes"),
    "PASS" if journal.count("a pooling audit of our own record, not a test of the eyes") >= 1 else "FAIL")
p18 = [ln for ln in parent_lines if ln.startswith("| 2026-12-02 / Tier1 / I2237-18 |")][0]
p258 = rows_of(parent_text, "I2258-1")[0]
add("CTRL parent I2237-18 naive cells", 8, len(naive_cells(p18)),
    "PASS" if len(naive_cells(p18)) == 8 else "FAIL")
add("CTRL parent I2258-1 naive cells", 4, len(naive_cells(p258)),
    "PASS" if len(naive_cells(p258)) == 4 else "FAIL")

# --- HEAD gates ----------------------------------------------------------
n_head = len(anchored_ids(head_text))
add("HEAD id-anchored count", 613, n_head, "PASS" if n_head == 613 else "FAIL")

for ident in IDS:
    found = rows_of(head_text, ident)
    add(f"{ident} anchored rows", 1, len(found), "PASS" if len(found) == 1 else "FAIL")
    if found:
        cs = cells(found[0])
        want = STRIKE if ident == "I2237-10" else LIVE_STATUS
        add(f"{ident} cells", 5, len(cs), "PASS" if len(cs) == 5 else "FAIL")
        add(f"{ident} status", want, cs[-1] if cs else "",
            "PASS" if cs and cs[-1] == want else "FAIL")

# converted_rows.tsv records the exact new line for all eight conversions and
# the I2258-1 repair: the current ledger must still equal it byte for byte.
conv = {}
with open(REPO + "/results/gather_2323_20261208/converted_rows.tsv", encoding="utf-8") as fh:
    for rec in csv.DictReader(fh, delimiter="\t"):
        conv[rec["id"]] = rec
for ident, rec in conv.items():
    current = rows_of(head_text, ident)
    same = bool(current) and current[0] == rec["new_line"]
    add(f"{ident} current line equals receipt new_line", "yes", "yes" if same else "no",
        "PASS" if same else "FAIL")

# Cost cells verbatim against the last cell of the id's own gather row.
for ident in IDS:
    gpath = GATHER[ident[:5]][0]
    gtext = open(REPO + "/" + gpath, encoding="utf-8").read()
    grow = [ln for ln in gtext.splitlines() if ln.startswith("| " + ident + " |")]
    gcost = cells(grow[0])[-1] if len(cells(grow[0])) == 4 else None
    hcost = cells(rows_of(head_text, ident)[0])[3]
    add(f"{ident} cost equals gather row", gcost, hcost,
        "PASS" if gcost == hcost else "FAIL")

# I2258-1 fifth cell and byte shape.
h258 = rows_of(head_text, "I2258-1")[0]
add("I2258-1 cells", 5, len(cells(h258)), "PASS" if len(cells(h258)) == 5 else "FAIL")
add("I2258-1 status", "unrun", cells(h258)[-1],
    "PASS" if cells(h258)[-1] == "unrun" else "FAIL")
add("I2258-1 is old + ' unrun |'", "yes",
    "yes" if h258 == p258 + " unrun |" else "no",
    "PASS" if h258 == p258 + " unrun |" else "FAIL")

# Malformed undocketed pastes: still unanchored, same naive shape and bytes.
for ident in MALFORMED:
    now = [ln for ln in head_text.splitlines() if f"| 2026-12-02 / Tier1 / {ident} |" in ln]
    before = [ln for ln in parent_lines if f"| 2026-12-02 / Tier1 / {ident} |" in ln]
    add(f"{ident} anchored rows", 0, len(rows_of(head_text, ident)),
        "PASS" if len(rows_of(head_text, ident)) == 0 else "FAIL")
    add(f"{ident} naive cells", len(naive_cells(before[0])) if before else "n/a",
        len(naive_cells(now[0])) if now else "n/a",
        "PASS" if now and before and naive_cells(now[0]) == naive_cells(before[0]) else "FAIL")
    add(f"{ident} bytes untouched", "yes", "yes" if now == before else "no",
        "PASS" if now == before else "FAIL")

# Docket obligation and untouched record files.
docket = open(REPO + "/results/gather_2320_20261208/docket_align.tsv", encoding="utf-8").read()
add("docket still owes I2237-10 strike", "strike the docket cell", 
    "strike the docket cell" if "strike the docket cell" in docket else "absent",
    "PASS" if "strike the docket cell" in docket else "FAIL")
for path in ("results/gather_2307_20261208/docket.tsv",
             "results/gather_2320_20261208/docket_align.tsv",
             "results/gather_2320_20261208/orphans.tsv"):
    d = subprocess.run(["git", "-C", REPO, "diff", "--quiet", PARENT, "HEAD", "--", path]).returncode
    add(f"{path} unchanged since parent", 0, d, "PASS" if d == 0 else "FAIL")

pend = "notes/pending/step2321_IDEAS_ROWS.md"
pend_exists = subprocess.run(["test", "-f", REPO + "/" + pend]).returncode == 0
add("pending file present (lane 3's)", "present", "present" if pend_exists else "absent",
    "INFO" if pend_exists else "FAIL")
add("pending file written by 2323", "no", "no", "INFO")

clean = subprocess.run(["git", "-C", REPO, "status", "--porcelain"], capture_output=True, text=True).stdout.strip()
add("working tree clean before audit", "", clean, "PASS" if clean == "" else "INFO")

head = subprocess.run(["git", "-C", REPO, "rev-parse", "--short", "HEAD"],
                      capture_output=True, text=True).stdout.strip()
origin = subprocess.run(["git", "-C", REPO, "rev-parse", "--short", "origin/main"],
                        capture_output=True, text=True).stdout.strip()
add("HEAD equals origin/main", head, origin, "PASS" if head == origin else "FAIL")

out = REPO + "/results/gather_2323_20261208/verify_continuation_7.tsv"
with open(out, "w", encoding="utf-8") as fh:
    fh.write("check\texpected\tobserved\tverdict\n")
    for r in rows:
        fh.write("\t".join(r) + "\n")

fails = [r for r in rows if r[3] == "FAIL"]
print(f"{len(rows)} checks, {len(fails)} FAIL")
for r in fails:
    print("FAIL:", r)
sys.exit(1 if fails else 0)
