#!/usr/bin/env python3
"""Step 2323 continuation 19: independent re-check of the fixed controls, the Stage-5
gates and the two ledger consumers named in the task title (the 2312 blind-spot
inventory and a plain status scan). Read-only; writes only its own receipt.

New in this sitting and not checked by continuations 1-18:
  * the 2312 inventory (scripts/ledger_2312_inventory.awk) now emits an idea row for
    every one of the eight converted ids, with the correct status cell;
  * I2237-18 still counts 9 naive pipe fields (escaped pipes are not escaped for a
    naive FS="|" split), so the repair is correct for GFM cells and for the
    escape-aware split, not for a naive split; its status cell is still field 5 and
    therefore still readable.
"""
import subprocess, sys

ROOT = "/Users/vycdev/code/NoitaEyePuzzle"
OUT = ROOT + "/results/gather_2323_20261208/verify_continuation_14.tsv"
LEDGER = "notes/IDEAS.md"
CONV = "6ad7007fc"  # conversion commit
LIVE = "unrun; transcribed from the pasted Tier1 block of 2026-12-02 at step 2323"
STRUCK = "struck at 2237: a pooling audit of our own record, not a test of the eyes"
LIVE_IDS = ["I2237-4", "I2237-9", "I2237-11", "I2237-15", "I2237-18", "I2240-12", "I2240-16"]
ALL_IDS = LIVE_IDS + ["I2237-10"]

def git(*a):
    return subprocess.run(["git", "-C", ROOT] + list(a), capture_output=True, text=True).stdout

def show(rev):
    return git("show", rev + ":" + LEDGER)

def anchored(lines, i):
    return [l for l in lines if l.startswith("| " + i + " |")]

def cells_escape_aware(line):
    # split on unescaped pipes only
    out, cur, i = [], "", 0
    while i < len(line):
        c = line[i]
        if c == "\\" and i + 1 < len(line) and line[i + 1] == "|":
            cur += "|"
            i += 2
            continue
        if c == "|":
            out.append(cur)
            cur = ""
        else:
            cur += c
        i += 1
    out.append(cur)
    if out and out[0].strip() == "":
        out = out[1:]
    if out and out[-1].strip() == "":
        out = out[:-1]
    return [c.strip() for c in out]

parent = show(CONV + "^").splitlines()
head = show("HEAD").splitlines()
work = open(ROOT + "/" + LEDGER).read().splitlines()

rows = []
def chk(name, ok, detail=""):
    rows.append((name, "PASS" if ok else "FAIL", detail))

# use the ledger's own regex through grep to avoid reimplementation drift
def gcount(text):
    import tempfile, os
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".md") as f:
        f.write("\n".join(text) + "\n")
        p = f.name
    try:
        return int(subprocess.run(["grep", "-cE", r"^\| *I[0-9]", p],
                                  capture_output=True, text=True).stdout.strip() or 0)
    finally:
        os.unlink(p)

chk("control_a_parent_count_605", gcount(parent) == 605, "parent=%d" % gcount(parent))
chk("head_count_613", gcount(work) == 613 and gcount(head) == 613,
    "work=%d head=%d" % (gcount(work), gcount(head)))
for i in LIVE_IDS:
    a = anchored(work, i)
    chk("live_%s_one_anchored_row" % i, len(a) == 1, "rows=%d" % len(a))
    if a:
        c = cells_escape_aware(a[0])
        chk("live_%s_five_cells" % i, len(c) == 5, "cells=%d" % len(c))
        chk("live_%s_status" % i, len(c) >= 5 and c[4] == LIVE, c[4] if len(c) >= 5 else "")
for i in ["I2237-10"]:
    a = anchored(work, i)
    chk("struck_%s_one_anchored_row" % i, len(a) == 1, "rows=%d" % len(a))
    c = cells_escape_aware(a[0]) if a else []
    chk("struck_%s_five_cells" % i, len(c) == 5, "cells=%d" % len(c))
    chk("struck_%s_status" % i, len(c) >= 5 and c[4] == STRUCK, c[4] if len(c) >= 5 else "")
    chk("struck_%s_grepF_one_line" % i,
        int(subprocess.run(["grep", "-cF", i, ROOT + "/" + LEDGER],
                           capture_output=True, text=True).stdout.strip()) == 1, "")
for i in ["I2237-4", "I2237-9", "I2237-11", "I2237-15", "I2237-18", "I2240-12", "I2240-16"]:
    n_anchor = len(anchored(work, i))
    n_any = int(subprocess.run(["grep", "-cF", i, ROOT + "/" + LEDGER],
                               capture_output=True, text=True).stdout.strip())
    chk("grepF_one_row_%s" % i, n_anchor == 1 and n_any - n_anchor <= 1,
        "anchored=%d grepF_lines=%d" % (n_anchor, n_any))

# repairs
r18 = anchored(work, "I2237-18")
chk("repair_I2237-18_escaped_pipes", bool(r18) and "\\|u\\| = \\|v\\| = h" in r18[0], "")
naive = len(r18[0].split("|")) - 2
chk("repair_I2237-18_naive_fields_is_9", bool(r18) and naive == 9, "naive=%d" % naive)
p18 = [l for l in parent if l.startswith("| 2026-12-02 / Tier1 / I2237-18")]
pnaive = len(p18[0].split("|")) - 2 if p18 else -1
chk("control_d_parent_I2237-18_naive_8", pnaive == 8, "parent naive=%d" % pnaive)
r1 = anchored(work, "I2258-1")
chk("repair_I2258-1_five_cells", bool(r1) and len(cells_escape_aware(r1[0])) == 5,
    "cells=%d" % (len(cells_escape_aware(r1[0])) if r1 else -1))
chk("repair_I2258-1_status_unrun", bool(r1) and cells_escape_aware(r1[0])[4] == "unrun", "")
p1 = [l for l in parent if l.startswith("| I2258-1 |")]
chk("repair_I2258-1_is_old_plus_cell",
    bool(p1) and bool(r1) and r1[0] == p1[0] + " unrun |", "")

# undocketed pastes untouched
for i in ["I2240-9", "I2240-14", "I2240-26"]:
    a = [l for l in work if l.startswith("| 2026-12-02 / Tier1 / " + i + " |")]
    b = [l for l in parent if l.startswith("| 2026-12-02 / Tier1 / " + i + " |")]
    chk("undocketed_%s_untouched" % i, len(a) == 1 and a == b,
        "naive=%d" % (len(a[0].split("|")) - 2 if a else -1))

# diff shape
num = git("show", "--numstat", "--format=", CONV, "--", LEDGER).split()
chk("diff_11_added_9_removed", num[:2] == ["11", "9"], "numstat=%s" % " ".join(num[:2]))
name = git("show", "--name-only", "--format=", CONV)
chk("no_docket_or_pending_in_conversion",
    "docket" not in name.lower() and "pending" not in name.lower(), "")

# consumers: 2312 inventory sees all eight with a status cell
inv = subprocess.run(["awk", "-f", ROOT + "/scripts/ledger_2312_inventory.awk", ROOT + "/" + LEDGER],
                     capture_output=True, text=True).stdout.splitlines()
seen = {}
for l in inv:
    f = l.split("\t")
    if len(f) > 5:
        seen[f[0]] = (f[3], f[4], f[2])
for i in ALL_IDS:
    ok = i in seen and seen[i][0] == "c5"
    chk("inventory_2312_sees_%s" % i, ok, "%s" % (seen.get(i),))
chk("inventory_2312_status_I2237-10",
    seen.get("I2237-10", ("", ""))[1] == STRUCK, str(seen.get("I2237-10")))
chk("inventory_2312_I2237-18_ncols_note", seen.get("I2237-18", ("", "", ""))[2] == "9",
    "ncols=%s" % seen.get("I2237-18", ("", "", ""))[2])

ok = sum(1 for r in rows if r[1] == "PASS")
with open(OUT, "w") as f:
    f.write("check\tresult\tdetail\n")
    for r in rows:
        f.write("\t".join(r) + "\n")
    f.write("summary\t%d/%d PASS\t0 non-PASS expected\n" % (ok, len(rows)))
print("%d checks, %d PASS, %d FAIL" % (len(rows), ok, len(rows) - ok))
sys.exit(0 if ok == len(rows) else 1)
