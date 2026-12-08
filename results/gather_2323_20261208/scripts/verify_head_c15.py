#!/usr/bin/env python3
"""Continuation 15 replay of the 2323 controls and gates at the current ledger blob.

Read-only: uses git plumbing to read the ledger blob that HEAD points at plus the
conversion commit's parent. Writes one TSV of check / expected / actual / verdict.
No Eye-derived file is opened, nothing is fitted or computed.
"""
import re
import subprocess
import sys

REPO = "/Users/vycdev/code/NoitaEyePuzzle"
CONV = "6ad7007fc"          # the conversion commit
IDS = ["I2237-4", "I2237-9", "I2237-10", "I2237-11", "I2237-15", "I2237-18",
       "I2240-12", "I2240-16"]
LIVE = [i for i in IDS if i != "I2237-10"]
LIVE_STATUS = "unrun; transcribed from the pasted Tier1 block of 2026-12-02 at step 2323"
STRIKE = "struck at 2237: a pooling audit of our own record, not a test of the eyes"
ANCHOR = re.compile(r"^\| *I[0-9]")


def git(*args, text=True):
    return subprocess.run(["git", "-C", REPO, *args], check=True,
                          capture_output=True, text=text).stdout


def blob_at(rev, path="notes/IDEAS.md"):
    return git("show", f"{rev}:{path}")


def split_cells(line):
    """Escape-aware split: protect \\|, strip outer pipes, split on ' | '."""
    protected = line.replace("\\|", "\x00")
    body = protected.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    return [c.strip().replace("\x00", "\\|") for c in body.split(" | ")]


def main():
    rows = []

    def check(name, expected, actual):
        rows.append((name, str(expected), str(actual),
                     "PASS" if str(expected) == str(actual) else "FAIL"))

    head_text = blob_at("HEAD")
    head_lines = head_text.splitlines()
    parent_text = blob_at(f"{CONV}^")
    parent_lines = parent_text.splitlines()
    conv_text = blob_at(CONV)
    conv_lines = conv_text.splitlines()

    check("CTRL count_before (parent)", 605,
          sum(1 for l in parent_lines if ANCHOR.match(l)))
    check("CTRL line 2401 is I2237-10 paste", True,
          "Tier1 / I2237-10" in parent_lines[2400])
    # naive cell counts of the two broken shapes in the parent, as the task fixed them
    def naive_cells(line):
        s = line.strip()
        if s.startswith("|"):
            s = s[1:]
        if s.endswith("|"):
            s = s[:-1]
        return len(s.split("|"))
    p18 = next(l for l in parent_lines if "Tier1 / I2237-18" in l)
    p2258 = next(l for l in parent_lines if ANCHOR.match(l) and l.split("|")[1].strip() == "I2258-1")
    check("CTRL I2237-18 parent naive cells", 8, naive_cells(p18))
    check("CTRL I2258-1 parent naive cells", 4, naive_cells(p2258))

    for i in IDS:
        check(f"CTRL {i} parent anchored rows", 0,
              sum(1 for l in parent_lines if re.match(rf"^\| *{re.escape(i)} *\|", l)))
        check(f"CTRL {i} parent pasted lines", 1,
              sum(1 for l in parent_lines if f"Tier1 / {i} " in l))

    # ---- HEAD gates ----
    check("GATE id-anchored count", 613,
          sum(1 for l in head_lines if ANCHOR.match(l)))
    check("GATE conversion commit numstat added", 11,
          int(git("diff", "--numstat", f"{CONV}^", CONV, "--", "notes/IDEAS.md").split()[0]))
    check("GATE conversion commit numstat removed", 9,
          int(git("diff", "--numstat", f"{CONV}^", CONV, "--", "notes/IDEAS.md").split()[1]))
    check("GATE conversion commit touches no docket/pending",
          0, len([p for p in git("show", "--name-only", "--pretty=format:", CONV).split()
                  if "pending/" in p or "DOCKET" in p]))

    conv_map = {}
    for l in conv_text.splitlines():
        parts = l.split("\t")
        if len(parts) >= 2 and parts[0] in IDS:
            conv_map[parts[0]] = parts

    for i in IDS:
        hits = [l for l in head_lines if re.match(rf"^\| *{re.escape(i)} *\|", l)]
        check(f"GATE {i} anchored rows", 1, len(hits))
        check(f"GATE {i} grep -F rows", 1,
              sum(1 for l in head_lines if f"| {i} |" in l))
        if not hits:
            continue
        cells = split_cells(hits[0])
        check(f"GATE {i} five cells", 5, len(cells))
        if len(cells) != 5:
            continue
        check(f"GATE {i} id cell", i, cells[0])
        if i == "I2237-10":
            check(f"GATE {i} struck status", STRIKE, cells[4])
        else:
            check(f"GATE {i} live status", LIVE_STATUS, cells[4])
        if i in conv_map and len(conv_map[i]) >= 4:
            check(f"GATE {i} cost cell matches converted_rows.tsv", conv_map[i][3], cells[3])
    # the two repairs
    l18 = next(l for l in head_lines if re.match(r"^\| *I2237-18 *\|", l))
    check("GATE I2237-18 escaped pipes present", 1, l18.count("\\|u\\| = \\|v\\| = h"))
    l2258 = next(l for l in head_lines if re.match(r"^\| *I2258-1 *\|", l))
    check("GATE I2258-1 is old line plus whole cell", True, l2258 == p2258 + " unrun |")
    # three undocketed pastes untouched
    for i in ("I2240-9", "I2240-14", "I2240-26"):
        a = [l for l in parent_lines if f"Tier1 / {i} " in l]
        b = [l for l in head_lines if f"Tier1 / {i} " in l]
        check(f"GATE {i} undocketed paste unchanged", a, b)
    # ledger lines modified by the conversion are confined to the intended nine
    diff = [l for l in git("diff", "-U0", f"{CONV}^", CONV, "--", "notes/IDEAS.md").splitlines()
            if l.startswith(("+", "-")) and not l.startswith(("+++", "---"))]
    check("GATE conversion diff lines", 20, len(diff))

    out = ["check\texpected\tactual\tverdict"] + ["\t".join(map(str, r)) for r in rows]
    sys.stdout.write("\n".join(out) + "\n")
    fails = [r for r in rows if r[3] != "PASS"]
    sys.stderr.write(f"{len(rows)} checks, {len(fails)} non-PASS\n")


if __name__ == "__main__":
    main()
