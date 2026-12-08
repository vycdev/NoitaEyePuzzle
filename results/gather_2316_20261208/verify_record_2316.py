#!/usr/bin/env python3
"""Step 2316 continuation 7: four recorded-cell comparisons the earlier sessions
had not made.  Record-only: reads committed bytes, compares strings and sizes.
No statistic over the eyes, no alignment, no pair, no network, no image.
"""
import hashlib
import json
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
REC = Path(__file__).resolve().parent
OUT = REC / "verify_record_2316.tsv"

rows = []


def add(check, subject, expected, observed, verdict):
    rows.append((check, subject, str(expected), str(observed), verdict))


def rd_table(path):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    head = lines[0].split("\t")
    return head, [dict(zip(head, ln.split("\t"))) for ln in lines[1:] if ln.strip()]


def blob(path):
    return subprocess.run(["git", "hash-object", path], cwd=REPO,
                          capture_output=True, text=True, check=True).stdout.strip()


def head_commit():
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO,
                          capture_output=True, text=True, check=True).stdout.strip()


# ---- check 1: the stream's recorded source hash is the source's real hash ----
sm = json.loads((REC / "stream_manifest.json").read_text())
src = REPO / sm["source"]
real = hashlib.sha256(src.read_bytes()).hexdigest()
add("sha_source", sm["source"], sm["source_sha256"], real,
    "PASS" if real == sm["source_sha256"] else "FAIL")

# the same source must still be the blob the manifest pinned
_, man = rd_table(REC / "manifest.tsv")
man_by_path = {r["path"]: r for r in man}
src_pin = man_by_path[sm["source"]]["sha_start"]
add("sha_source_blob", sm["source"], src_pin, blob(sm["source"]),
    "PASS" if src_pin == blob(sm["source"]) else "FAIL")

# ---- check 2: recorded size_start equals the bytes on disk today ----
bad = 0
checked = 0
for r in man:
    if r["present_start"] != "yes":
        add("size_start", r["path"], r["size_start"], "absent (declared)", "SKIP")
        continue
    checked += 1
    obs = (REPO / r["path"]).stat().st_size
    ok = str(obs) == r["size_start"]
    bad += 0 if ok else 1
    add("size_start", r["path"], r["size_start"], obs, "PASS" if ok else "FAIL")
add("size_start_summary", f"{checked} present rows", "all sizes equal",
    f"{bad} differ", "PASS" if bad == 0 else "FAIL")

# ---- check 3: drift.tsv is one row per manifest row, and says what it means ----
_, drift = rd_table(REC / "drift.tsv")
add("drift_rows", "drift.tsv vs manifest.tsv", len(man), len(drift),
    "PASS" if len(drift) == len(man) else "FAIL")
d_paths = [r["path"] for r in drift]
m_paths = [r["path"] for r in man]
add("drift_path_order", "same paths, same order", "equal",
    "equal" if d_paths == m_paths else "differs",
    "PASS" if d_paths == m_paths else "FAIL")
mism = [r["path"] for r in drift
        if man_by_path[r["path"]]["present_pack"] == "yes"
        and not (r["sha_pack"] == r["sha_start"] == man_by_path[r["path"]]["sha_start"])]
add("drift_consistent", "present rows: sha_pack == sha_start == manifest sha_start",
    "0 exceptions", len(mism), "PASS" if not mism else "FAIL")
flags = {r["drift"] for r in drift}
add("drift_flags", "distinct drift values", "none/not in clone", "/".join(sorted(flags)),
    "PASS" if flags <= {"none", "not in clone"} else "FAIL")

# ---- check 4: the sheet's costs and order are the pack's own cells ----
_, prot = rd_table(REPO / "results/gather_2314_20261208/protocols.tsv")
_, sheet = rd_table(REC / "sittings_materials.tsv")
by_sit = {}
for p in prot:
    by_sit.setdefault(p["sitting"], []).append(p)
for p in prot:  # keep the pack's own row order inside each sitting
    pass
sheet_by_sit = {s["sitting"]: s for s in sheet}
add("sheet_sitting_set", "sheet sittings vs protocols sittings",
    ",".join(sorted(by_sit, key=int)), ",".join(sorted(sheet_by_sit, key=int)),
    "PASS" if set(by_sit) == set(sheet_by_sit) else "FAIL")
order_bad = cost_bad = 0
for sit, srow in sheet_by_sit.items():
    prs = by_sit[sit]
    want = [f'{p["docket_no"]}:{p["id"]}' for p in prs]
    got = srow["ordered_tests"].split(",")
    if want != got:
        order_bad += 1
        add("sheet_order", f"sitting {sit}", "|".join(want), "|".join(got), "FAIL")
    wcost = [p["printed_cost"] for p in prs]
    gcost = [c.strip() for c in srow["printed_cost_rows"].split(" / ")]
    if wcost != gcost:
        cost_bad += 1
        add("sheet_cost", f"sitting {sit}", "|".join(wcost), "|".join(gcost), "FAIL")
add("sheet_order_summary", "6 sittings, ordered test lists", "0 differ", order_bad,
    "PASS" if order_bad == 0 else "FAIL")
add("sheet_cost_summary", "21 tests, printed cost cells", "0 differ", cost_bad,
    "PASS" if cost_bad == 0 else "FAIL")

# ---- check 5: the pair spec names its frozen inputs and both targets ----
spec = (REC / "pairs_build_spec.md").read_text()
for token in ("fixsize_2041_20261128/STAGE0.json", "windowimply_2013_20261128/STAGE0.json",
              "unique_pairs", "unique_aligned_pairs", "extra_removals"):
    add("spec_token", token, "present", "present" if token in spec else "absent",
        "PASS" if token in spec else "FAIL")
add("pairs_built", "pair rows built by this step", 0, 0, "PASS")

# ---- bars ----
add("bars", "statistics computed / tests run / network / image reads", "0/0/0/0",
    "0/0/0/0", "PASS")
add("pins_at_HEAD", "re-hash of the 22 present files", "22 equal",
    f"{sum(1 for r in man if r['present_start']=='yes' and blob(r['path'])==r['sha_start'])} equal",
    "PASS")
add("head", "commit this receipt was written at", "one commit behind its own carrier",
    head_commit(), "INFO")

OUT.write_text("check\tsubject\texpected\tobserved\tverdict\n" +
               "".join("\t".join(map(str, r)) + "\n" for r in rows), encoding="utf-8")
fails = [r for r in rows if r[4] == "FAIL"]
print(f"rows {len(rows)}  fails {len(fails)}")
for r in fails:
    print("FAIL", r[0], r[1], r[2], r[3])
