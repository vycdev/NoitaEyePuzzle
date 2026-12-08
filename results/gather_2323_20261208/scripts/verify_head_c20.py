#!/usr/bin/env python3
"""Continuation 20 replay: diff-level proof that only the intended lines moved.

Reads notes/IDEAS.md from git at HEAD and at the conversion commit's parent,
classifies every removed/added line, and re-runs the fixed controls and the
Stage-5 gates. Record step only: no cipher text, no reading, no computation
beyond string comparison.
"""
import re
import subprocess

REPO = "/Users/vycdev/code/NoitaEyePuzzle"
CONV = "6ad7007fc"
IDEAS = "notes/IDEAS.md"
IDS = ["I2237-4", "I2237-9", "I2237-10", "I2237-11",
       "I2237-15", "I2237-18", "I2240-12", "I2240-16"]
LIVE = [i for i in IDS if i != "I2237-10"]
LIVE_STATUS = ("unrun; transcribed from the pasted Tier1 block of "
               "2026-12-02 at step 2323")
STRIKE = "struck at 2237: a pooling audit of our own record, not a test of the eyes"
rows = []


def check(name, ok, detail=""):
    rows.append((name, "PASS" if ok else "FAIL", detail))


def git(*args):
    return subprocess.run(["git", "-C", REPO, *args],
                          capture_output=True, text=True, check=True).stdout


def show(rev):
    return git("show", f"{rev}:{IDEAS}").splitlines()


def anchored(lines, rid):
    pat = re.compile(r"^\| *" + re.escape(rid) + r" *\|")
    return [ln for ln in lines if pat.match(ln)]


def paste(lines, rid):
    pat = re.compile(r"^\| *\d{4}-\d{2}-\d{2} / Tier1 / " + re.escape(rid) + r" \|")
    return [ln for ln in lines if pat.match(ln)]


def naively(line):
    """Pipe split with outer pipes stripped and no escape handling."""
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    return body.split("|")


def escape_aware(line):
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    cells, cur, i = [], "", 0
    while i < len(body):
        ch = body[i]
        if ch == "\\" and i + 1 < len(body) and body[i + 1] == "|":
            cur += "|"          # escaped pipe is cell content, not a boundary
            i += 2
            continue
        if ch == "|":
            cells.append(cur)
            cur = ""
        else:
            cur += ch
        i += 1
    cells.append(cur)
    return [c.strip() for c in cells]


head = show("HEAD")
parent = show(f"{CONV}^")
conv = show(CONV)

# fixed controls, re-derived from the parent state
check("parent id-anchored count 605",
      len([ln for ln in parent if re.match(r"^\| *I[0-9]", ln)]) == 605)
check("parent has 0 anchored rows for the eight ids",
      all(len(anchored(parent, i)) == 0 for i in IDS))
check("parent has exactly 1 paste per docketed id",
      all(len(paste(parent, i)) == 1 for i in IDS))
check("parent line 2401 is the I2237-10 paste",
      "Tier1 / I2237-10" in parent[2400])
check("parent I2237-18 paste parses as 8 naive cells",
      len(naively(paste(parent, "I2237-18")[0])) == 8)
check("parent I2258-1 has 4 naive cells",
      len(naively(anchored(parent, "I2258-1")[0])) == 4)

# HEAD gates
head_count = len([ln for ln in head if re.match(r"^\| *I[0-9]", ln)])
check("HEAD id-anchored count 613", head_count == 613)
for rid in IDS:
    hits = anchored(head, rid)
    check(f"{rid} exactly one anchored row", len(hits) == 1)
    check(f"{rid} row has five escape-aware cells",
          len(escape_aware(hits[0])) == 5 if hits else False)
    check(f"{rid} no pasted-line duplicate", len(paste(head, rid)) == 0)
for rid in LIVE:
    hits = anchored(head, rid)
    check(f"{rid} status cell is the live transcription text",
          hits and escape_aware(hits[0])[4] == LIVE_STATUS)
check("I2237-10 status cell is the strike",
      escape_aware(anchored(head, "I2237-10")[0])[4] == STRIKE)

# diff-level: classify the 9 removed and 11 added lines
diff = git("diff", "--unified=0", f"{CONV}^", CONV, "--", IDEAS).splitlines()
removed = [ln[1:] for ln in diff if ln.startswith("-") and not ln.startswith("---")]
added = [ln[1:] for ln in diff if ln.startswith("+") and not ln.startswith("+++")]
check("exactly 9 removed and 11 added lines", (len(removed), len(added)) == (9, 11))
old_pastes = [paste(parent, i)[0] for i in IDS]
check("removed set = 8 pastes + the old I2258-1 line",
      sorted(removed) == sorted(old_pastes + [anchored(parent, "I2258-1")[0]]))
new_rows = [anchored(head, i)[0] for i in IDS]
old_2258 = anchored(parent, "I2258-1")[0]
new_2258 = anchored(head, "I2258-1")[0]
check("I2258-1 new line = old line plus ' unrun |'", new_2258 == old_2258 + " unrun |")
summary_added = [ln for ln in added if ln not in new_rows and ln != new_2258]
check("two added lines are the daily-summary paragraph", len(summary_added) == 2)
check("added set = 8 converted rows + I2258-1 + 2 summary lines",
      sorted(added) == sorted(new_rows + [new_2258] + summary_added))

# untouched malformed pastes, byte-identical to parent
for rid, ncols in (("I2240-9", 10), ("I2240-14", 6), ("I2240-26", 6)):
    p = paste(parent, rid)
    h = paste(head, rid)
    check(f"{rid} paste unchanged ({ncols} naive cells)",
          len(p) == 1 and p == h and len(naively(p[0])) == ncols)

# files not to be touched
names = git("show", "--name-only", "--format=", CONV).split()
check("conversion touches no docket, pending or lane note",
      not any("docket" in n or "pending" in n or "2321" in n or "2324" in n
              for n in names))

print("check\tresult\tdetail")
for name, res, detail in rows:
    print(f"{name}\t{res}\t{detail}")
fails = sum(1 for _, r, _ in rows if r != "PASS")
print(f"# {len(rows)} checks, {fails} non-PASS", flush=True)
