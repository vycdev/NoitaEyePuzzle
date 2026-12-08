#!/usr/bin/env python3
"""Step 2316 record build: hash-pin the sitting materials, transcribe the
1,027-glyph stream, and audit. Read-only; computes no statistic and runs no test.

Inputs (exact paths):
  results/gather_2314_20261208/materials.tsv
  results/gather_2314_20261208/protocols.tsv
  results/gather_2314_20261208/gaps.tsv
  data/derived/trigrams.csv
Nothing else is read.
"""
import csv, hashlib, json, os, subprocess, sys, collections

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.dirname(os.path.abspath(__file__))
PACK = "00eb5d9f9"
START = "4d8b1e07204a843bd7908603b4a7feda04bf2377"

def sh(*a):
    return subprocess.run(a, cwd=REPO, capture_output=True, text=True, check=False)

def blob(rev, path):
    r = sh("git", "rev-parse", f"{rev}:{path}")
    return r.stdout.strip() if r.returncode == 0 else None

def blob_size(sha):
    if not sha:
        return None
    r = sh("git", "cat-file", "-s", sha)
    return int(r.stdout.strip()) if r.returncode == 0 else None

def load_tsv(p):
    with open(os.path.join(REPO, p), newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter="\t"))

mat = load_tsv("results/gather_2314_20261208/materials.tsv")
prot = load_tsv("results/gather_2314_20261208/protocols.tsv")
gaps = load_tsv("results/gather_2314_20261208/gaps.tsv")

# union of named files (kind=file rows) plus every path the protocols name
paths = {}
for r in mat:
    if r["kind"] == "file" and r["path"].startswith(("data/", "results/", "notes/", "scripts/")):
        paths.setdefault(r["path"], []).append(r)
start = START

manifest_rows = []
for path in sorted(paths):
    rows = paths[path]
    keys = sorted({r["key"] for r in rows})
    what = " | ".join(sorted({r["what_to_open"] for r in rows}))
    used = sorted({u.strip() for r in rows for u in r["used_by"].split(",")})
    sha_pack = blob(PACK, path)
    sha_start = blob(start, path)
    present_pack = "yes" if sha_pack else "no"
    present_start = "yes" if sha_start else "no"
    if sha_pack and sha_start:
        drift = "none" if sha_pack == sha_start else "CHANGED"
    else:
        drift = "missing"
    manifest_rows.append({
        "path": path,
        "key": ",".join(keys),
        "cell_or_key_opened": what,
        "used_by": ",".join(used),
        "sha_pack": sha_pack or "-",
        "sha_start": sha_start or "-",
        "size_start": str(blob_size(sha_start) if sha_start else "-"),
        "present_pack": present_pack,
        "present_start": present_start,
        "drift": drift,
        "scope": "sitting",
    })

# the pseudo-file the materials index marks "not in clone"
manifest_rows.append({
    "path": "published panel images",
    "key": "-",
    "cell_or_key_opened": "no committed file: the panels are photographs; the sitter opens them outside this clone",
    "used_by": "I2274-20,I2290-10,I2288-7",
    "sha_pack": "-", "sha_start": "-", "size_start": "-",
    "present_pack": "no", "present_start": "no", "drift": "not in clone",
    "scope": "sitting",
})

# gap-table rows quote three further files, none of them in a sitting; pin them too
gap_paths = ["notes/gather/GATHER_2247.md", "notes/gather/GATHER_2248.md",
             "results/gather_2307_20261208/docket.tsv"]
for path in gap_paths:
    sha_pack = blob(PACK, path)
    sha_start = blob(start, path)
    manifest_rows.append({
        "path": path,
        "key": "-",
        "cell_or_key_opened": "quoted in gaps.tsv; no sitting uses it",
        "used_by": "-",
        "sha_pack": sha_pack or "-",
        "sha_start": sha_start or "-",
        "size_start": str(blob_size(sha_start) if sha_start else "-"),
        "present_pack": "yes" if sha_pack else "no",
        "present_start": "yes" if sha_start else "no",
        "drift": ("none" if sha_pack == sha_start else "CHANGED") if (sha_pack and sha_start) else "missing",
        "scope": "gap-only",
    })

with open(os.path.join(OUT, "manifest.tsv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(manifest_rows[0].keys()), delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(manifest_rows)

# quoted-row index: every row id the pack quotes (materials kind=row + gaps quoted rows)
quoted = []
for r in mat:
    if r["kind"] == "row":
        quoted.append({"row_id": r["key"], "path": r["path"], "quoted_cell": r["what_to_open"],
                       "used_by": r["used_by"], "where": "materials.tsv"})
for g in gaps:
    quoted.append({"row_id": g["quoted_figure"].split(" ")[0] if False else g["id"],
                   "path": g["quoting_row"].split(" row ")[0],
                   "quoted_cell": g["quoted_figure"],
                   "used_by": g["id"], "where": "gaps.tsv"})
with open(os.path.join(OUT, "quoted_rows.tsv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["row_id", "path", "quoted_cell", "used_by", "where"],
                       delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(quoted)

# drift table: one row per manifest path, real comparison only
with open(os.path.join(OUT, "drift.tsv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["path", "sha_pack", "sha_start", "drift", "evidence"])
    for m in manifest_rows:
        if m["drift"] == "none":
            ev = "blob identical at both commits"
        elif m["drift"] == "CHANGED":
            ev = "blob differs between pack commit and start commit; protocols keep pointing at their own quoted cell, nothing edited"
        elif m["drift"] == "missing":
            ev = "path absent at one or both commits"
        else:
            ev = "photographs; no committed bytes to hash"
        w.writerow([m["path"], m["sha_pack"], m["sha_start"], m["drift"], ev])

# canonical 1,027 stream: drop the first symbol of each body
with open(os.path.join(REPO, "data/derived/trigrams.csv"), newline="", encoding="utf-8") as f:
    tr = list(csv.DictReader(f))
bodies = []
order = []
seen = collections.OrderedDict()
for r in tr:
    seen.setdefault(r["message"], []).append(r)
for msg, rows in seen.items():
    rows.sort(key=lambda x: int(x["index"]))
    order.append((msg, rows[0]["index"], rows[-1]["index"]))
    bodies.append((msg, rows[1:]))

with open(os.path.join(OUT, "canonical_stream_1027.tsv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["message", "position", "label"])
    n = 0
    per = {}
    for msg, rows in bodies:
        per[msg] = len(rows)
        for pos, r in enumerate(rows, start=1):
            n += 1
            w.writerow([msg, pos, r["value"]])
print("stream rows", n, "per body", per)

EXPECT = {"east1": 98, "west1": 102, "east2": 117, "west2": 101, "east3": 136,
          "west3": 123, "east4": 118, "west4": 119, "east5": 113}
assert n == 1027, n
assert per == EXPECT, (per, EXPECT)

with open(os.path.join(OUT, "canonical_stream_1027.tsv"), "rb") as f:
    stream_sha = hashlib.sha256(f.read()).hexdigest()
sm = {
    "file": "canonical_stream_1027.tsv",
    "sha256": stream_sha,
    "rows": n,
    "columns": ["message", "position", "label"],
    "per_body": EXPECT,
    "source": "data/derived/trigrams.csv",
    "rule": "drop the first symbol of each body (GATHER_2258 row F2258-9)",
    "source_sha256": hashlib.sha256(open(os.path.join(REPO, "data/derived/trigrams.csv"), "rb").read()).hexdigest(),
    "step": 2316,
    "note": "transcription only; no repeat, adjacency, trigram, distance or frequency count computed",
}
with open(os.path.join(OUT, "stream_manifest.json"), "w", encoding="utf-8") as f:
    json.dump(sm, f, indent=2, sort_keys=True)
    f.write("\n")

# per-sitting materials sheet
import re
path_re = re.compile(r'(?:data|results|notes|scripts|templates)/[\w./\-]+\.(?:csv|json|md|txt|py|tsv)')
manifest_by_path = {m["path"]: m for m in manifest_rows}
by_sitting = collections.OrderedDict()
for r in prot:
    by_sitting.setdefault(r["sitting"], []).append(r)

sit_rows = []
for sit, rows in by_sitting.items():
    ids = []
    files = []
    quotes = []
    blocked = []
    costs = []
    for r in rows:
        ids.append(f'{r["docket_no"]}:{r["id"]}')
        costs.append(r["printed_cost"])
        text = r["held_at_verbatim"] + " " + r["open_this"]
        for p in sorted(set(path_re.findall(text))):
            if p in manifest_by_path:
                m = manifest_by_path[p]
                files.append(f'{p}@{m["sha_start"][:12]}')
        if "image" in r["readiness_status"] or "eyes" in r["readiness_status"]:
            blocked.append(r["id"])
        if "quote only" in r["readiness_status"]:
            quotes.append(r["id"])
    # de-duplicate file list, keep order
    seenf = []
    for f in files:
        if f not in seenf:
            seenf.append(f)
    if any("I2274-20" == r["id"] for r in rows):
        seenf.append("published panel images@not-in-clone")
    sit_rows.append({
        "sitting": sit,
        "ordered_tests": ",".join(ids),
        "n_tests": str(len(rows)),
        "pinned_files": " | ".join(seenf),
        "quote_only_rows": ",".join(quotes) if quotes else "-",
        "blocked_or_image_rows": ",".join(blocked) if blocked else "-",
        "printed_cost_rows": " / ".join(costs),
        "materialised_build": "the 1,027 stream is materialised (results/gather_2316_20261208/canonical_stream_1027.tsv); the 246-pair table is not built, so the printed cost still omits the pair build" if sit in ("1", "2", "3", "4") else "-",
        "notes": "I2290-10 base form is held on cells; its strong form needs the panel photographs" if sit == "5" else "-",
    })
with open(os.path.join(OUT, "sittings_materials.tsv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(sit_rows[0].keys()), delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(sit_rows)
print("sittings", [(s["sitting"], s["n_tests"]) for s in sit_rows])

# audit rows
audit = []
audit.append(("manifest rows", len(manifest_rows)))
audit.append(("sitting files pinned", sum(1 for m in manifest_rows if m["scope"] == "sitting" and m["present_pack"] == "yes")))
audit.append(("gap-only files pinned", sum(1 for m in manifest_rows if m["scope"] == "gap-only")))
audit.append(("files hashed present at pack commit", sum(1 for m in manifest_rows if m["present_pack"] == "yes")))
audit.append(("files with drift", sum(1 for m in manifest_rows if m["drift"] == "CHANGED")))
audit.append(("files missing at pack commit", sum(1 for m in manifest_rows if m["present_pack"] == "no" and m["path"] != "published panel images")))
audit.append(("protocol ids", len(prot)))
audit.append(("unique protocol ids", len({r["id"] for r in prot})))
audit.append(("sitting test counts", ",".join(f'{s["sitting"]}:{s["n_tests"]}' for s in sit_rows)))
audit.append(("stream rows", n))
audit.append(("stream per-body", json.dumps(EXPECT, sort_keys=True)))
def wt_blob(path):
    r = sh("git", "hash-object", path)
    return r.stdout.strip() if r.returncode == 0 else None

audit.append(("manifest hashes re-verified", sum(1 for m in manifest_rows if m["present_start"] == "yes"
             and wt_blob(m["path"]) == m["sha_start"])))
audit.append(("rows whose working tree bytes differ from pinned hash", sum(1 for m in manifest_rows if m["present_start"] == "yes"
             and wt_blob(m["path"]) != m["sha_start"])))
audit.append(("statistics computed", 0))
audit.append(("tests run", 0))
audit.append(("network requests", 0))
audit.append(("image reads", 0))
audit.append(("pairs built", 0))
with open(os.path.join(OUT, "audit.tsv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["check", "value"])
    w.writerows(audit)
print("done")

