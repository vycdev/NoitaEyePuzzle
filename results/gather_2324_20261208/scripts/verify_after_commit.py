"""Independent after-commit check for step 2324.

Reads only the committed docket, the previous docket (HEAD^), and the 2320/2322
receipts. No Eye-derived file, no test, no formula, no network.
Writes nothing; prints one TSV row per check.
"""

import os
import re
import subprocess
import sys

# The docket edit and its parent, pinned so a re-run reproduces the same receipt
# after later commits (including this one) land on top.
BASE = os.environ.get("BASE_REF", "c146d0b7e^")
COMMIT = os.environ.get("COMMIT_REF", "c146d0b7e")

DOCKET = "notes/gather/TEST_DOCKET_20261208.md"
RECEIPT = "results/gather_2320_20261208/docket_align.tsv"
FINAL = "results/gather_2324_20261208/docket_final.tsv"
AFTER2322 = "results/gather_2322_20261208/docket_after.tsv"

rows = []


def add(name, expected, observed, ok):
    rows.append((name, str(expected), str(observed), "PASS" if ok else "FAIL"))


def table(text):
    """Rows of the numbered docket table: {no: {id, question, cost, settles, status}}."""
    out = {}
    for line in text.splitlines():
        if not line.startswith("| "):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 6:
            continue
        if not re.fullmatch(r"\d+", cells[0]):
            continue
        no = int(cells[0])
        out[no] = {
            "id": cells[1],
            "question": cells[2],
            "cost": cells[3],
            "settles": cells[4],
            "status": cells[5],
        }
    return out


def tsv(path):
    with open(path, encoding="utf-8") as fh:
        lines = [ln.rstrip("\n") for ln in fh if ln.strip()]
    head = lines[0].split("\t")
    return head, [dict(zip(head, ln.split("\t"))) for ln in lines[1:]]


cur = table(open(DOCKET, encoding="utf-8").read())
old = table(subprocess.check_output(
    ["git", "show", BASE + ":" + DOCKET]).decode("utf-8"))

add("docket row numbers", "1..43", ",".join(map(str, sorted(cur))),
    sorted(cur) == list(range(1, 44)))
add("row count", 43, len(cur), len(cur) == 43)

add("ids unchanged", 0, sum(cur[n]["id"] != old[n]["id"] for n in cur),
    all(cur[n]["id"] == old[n]["id"] for n in cur))
add("questions unchanged", 0,
    sum(cur[n]["question"] != old[n]["question"] for n in cur),
    all(cur[n]["question"] == old[n]["question"] for n in cur))
add("settle cells unchanged", 0,
    sum(cur[n]["settles"] != old[n]["settles"] for n in cur),
    all(cur[n]["settles"] == old[n]["settles"] for n in cur))

cost_changed = [n for n in cur if cur[n]["cost"] != old[n]["cost"]]
add("cost cells changed", 13, cost_changed, cost_changed == [1, 3, 8, 12, 14, 17, 18, 20, 26, 33, 34, 36, 39])

status_changed = [n for n in cur if cur[n]["status"] != old[n]["status"]]
add("status cells changed", 4, status_changed, status_changed == [13, 19, 25, 27])

# 11 update rows
upd = {1: "20–30 min plus a shuffled-label null", 8: "~20 min", 14: "20–30 min, bookkeeping",
       17: "45 min, published positions and counts only", 18: "1 h", 20: "~30 min",
       26: "~20–30 min, no key fitting, published text only", 33: "30 min, linear",
       34: "30 min, no naming", 36: "45 min, positions only, deferred",
       39: "45 min, positions only"}
bad = [n for n, fig in upd.items()
       if not (cur[n]["cost"].startswith(fig + " (2320's receipt, applied at 2324)")
               or cur[n]["cost"] == fig + " (2320's receipt, applied at 2324)")]
add("11 update cells carry figure + applied tag", "11 ok", f"{11 - len(bad)} ok; bad {bad}", not bad)

receipt_head, receipt = tsv(RECEIPT)
by_id = {r["id"]: r for r in receipt}
missing = []
for n, fig in upd.items():
    rid = cur[n]["id"].split()[0]
    auth = by_id[rid]["authoritative_figure"]
    if fig not in auth and fig not in by_id[rid]["docket_cell"]:
        missing.append((n, rid, auth))
add("each update figure present in receipt row", "0 missing", missing, not missing)

# strikes
s13 = cur[13]
s25 = cur[25]
add("row 13 struck text",
    "struck at 2237: ... kept for numbering, do not run",
    s13["status"][:40],
    s13["status"].startswith("struck at 2237: ") and "kept for numbering, do not run" in s13["status"])
add("row 25 struck text",
    "struck at 2244: ... kept for numbering, do not run",
    s25["status"][:40],
    s25["status"].startswith("struck at 2244: ") and "kept for numbering, do not run" in s25["status"])
add("struck ids at 13 and 25", "I2237-10 / I2244-17",
    s13["id"] + " / " + s25["id"],
    s13["id"].startswith("I2237-10") and s25["id"].startswith("I2244-17"))

# unresolved
add("row 3 unresolved", "cost unresolved", cur[3]["cost"][:60],
    "cost unresolved: its own note prints no figure" in cur[3]["cost"])
add("row 12 unresolved", "cost unresolved", cur[12]["cost"][:60],
    "cost unresolved: its own note prints no figure" in cur[12]["cost"])

# facts
add("row 19 fact pointer", "GATHER_2229.md:289",
    cur[19]["status"][:70],
    cur[19]["status"].startswith("ledger fact, not an idea; pointer GATHER_2229.md:289"))
add("row 27 fact pointer", "GATHER_2288.md:271",
    cur[27]["status"][:70],
    cur[27]["status"].startswith("ledger fact, not an idea; pointer GATHER_2288.md:271"))

# docket_final shape
fh, frows = tsv(FINAL)
add("docket_final rows", 43, len(frows), len(frows) == 43)
add("docket_final columns", "12", len(fh), len(fh) == 12)
add("status_after present", "yes", "yes" if "status_after" in fh else "no", "status_after" in fh)

# final vs 2322: identity columns and changed cells
ah, arows = tsv(AFTER2322)
add("2322 rows", 43, len(arows), len(arows) == 43)
same_shape = [c for c in fh if c in ah]
add("shared columns", len(same_shape), len(same_shape), len(same_shape) >= 9)

text = open(DOCKET, encoding="utf-8").read()
add("no stale '41 runnable'", 0, text.count("41 runnable"), text.count("41 runnable") == 0)
add("no live 'contains no struck id'", 0, text.count("contains no struck id"),
    text.count("contains no struck id") == 0)
for phrase, want in [
    ("43 rows are docketed:", 2),
    ("39 live tests (35 priced", 5),
    ("Live status after 2324", 1),
    ("**2026-12-08, step 2324:**", 1),
]:
    got = text.count(phrase)
    add(f"count sentence '{phrase}'", f">= {want if phrase.startswith('43 rows') else 1}",
        got, got >= (want if phrase.startswith("43 rows") else 1))

# commit scope
files = subprocess.check_output(
    ["git", "show", "--name-only", "--format=", COMMIT]).decode().split()
forbidden = [f for f in files if f in ("notes/IDEAS.md", "README.md", "AGENTS.md",
                                       "data/research-map.json", "research-map.html")]
add("commit touches no shared owner file", "0", forbidden, not forbidden)
add("commit file count", 11, len(files), len(files) == 11)

print("check\texpected\tobserved\tverdict")
for r in rows:
    print("\t".join(r))
print(f"# {sum(r[3] == 'PASS' for r in rows)}/{len(rows)} PASS", file=sys.stderr)
sys.exit(0 if all(r[3] == "PASS" for r in rows) else 1)
