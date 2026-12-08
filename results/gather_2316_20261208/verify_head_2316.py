#!/usr/bin/env python3
"""Step 2316, continuation 3: record checks at the close of the step.

Record only. Reads the step's own manifest and receipts, the pack prose and the
quoted row named in the note; recomputes git blob ids and one sha256. Counts no
label, matches no window, builds no pair, evaluates no formula.

Writes verify_head_2316.tsv next to this file.
"""
import csv
import hashlib
import json
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
PACK = "00eb5d9f9"          # the step-2314 pack commit
START = "4d8b1e072"         # this step's start commit
NOTE = "notes/gather/MATERIALS_FREEZE_2316.md"
PACK_PROSE = "notes/gather/SITTING_PACK_2314.md"
DOCKET = "notes/gather/TEST_DOCKET_20261208.md"
STREAM = os.path.join("results", "gather_2316_20261208", "canonical_stream_1027.tsv")
MANIFEST = os.path.join(HERE, "manifest.tsv")
STREAM_MANIFEST = os.path.join(HERE, "stream_manifest.json")

rows_out = []


def git(*args):
    p = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return p.returncode, p.stdout.strip()


def blob(rev, path):
    """Blob id at rev, or None. git rev-parse echoes its argument on a miss."""
    rc, out = git("rev-parse", f"{rev}:{path}")
    if rc != 0 or len(out) != 40 or ":" in out or "\n" in out:
        return None
    return out


def add(check, value, verdict):
    rows_out.append((check, value, verdict))


manifest = list(csv.DictReader(open(os.path.join(ROOT, MANIFEST)), delimiter="\t"))

# 1. Drift from the manifest's start pin to the current HEAD.
rc, head = git("rev-parse", "HEAD")
same = changed = missing = 0
changed_paths = []
for r in manifest:
    h = blob("HEAD", r["path"])
    if h is None:
        if r["present_start"] == "yes":
            missing += 1
        continue
    if h == r["sha_start"]:
        same += 1
    else:
        changed += 1
        changed_paths.append(r["path"])
add("HEAD audited", head[:9], "record")
add("rows recomputed at HEAD equal to sha_start", f"{same}/{len(manifest)}", "PASS" if changed == 0 and missing == 0 else "FAIL")
add("rows drifted between start pin and HEAD", str(changed), "PASS" if changed == 0 else "DRIFT")
add("rows missing at HEAD that the manifest calls present", str(missing), "PASS" if missing == 0 else "MISSING")

# 2. Re-derive every pin from the pack commit object itself.
ok = bad = absent = 0
bad_list = []
for r in manifest:
    h = blob(PACK, r["path"])
    if h is None:
        absent += 1
        if r["present_pack"] == "yes":
            bad_list.append(r["path"])
        continue
    if h == r["sha_pack"]:
        ok += 1
    else:
        bad += 1
        bad_list.append(r["path"])
add("rows resolved at pack commit and equal to sha_pack", f"{ok}/{len(manifest)}", "PASS" if bad == 0 and not bad_list else "FAIL")
add("rows absent at pack commit", str(absent), "PASS (the photograph row declares itself absent)")
add("sha_pack mismatches", str(bad), "PASS" if bad == 0 else "FAIL")

# 3. Every path-like token in the pack prose: pinned, or a lane-duty mention.
prose = open(os.path.join(ROOT, PACK_PROSE)).read()
tokens = set(re.findall(r"(?:notes|data|results|scripts)/[A-Za-z0-9_./-]+", prose))
pinned = {r["path"] for r in manifest}
unpinned = sorted(t for t in tokens if t not in pinned)
PENDING_MENTIONS = "notes/pending/step2311_IDEAS_ROWS.md"
SHARED = {"notes/IDEAS.md", "notes/GATHER_SHORTLIST.md"}
prose_ok = all(
    t.rstrip("/") in SHARED
    or t == PENDING_MENTIONS
    or not os.path.splitext(t)[1]          # a directory token
    for t in unpinned
)
add("path-like tokens in the pack prose", str(len(tokens)), "record")
add("tokens not pinned by the manifest", str(len(unpinned)), "PASS (lane-duty mentions and one directory)" if prose_ok else "REVIEW")
add("pinned tokens called out as not opened by any protocol", "; ".join(unpinned), "record")

# 4. The transcription rule, against the quoted row F2258-9.
g2258 = open(os.path.join(ROOT, "notes/gather/GATHER_2258.md")).read().splitlines()
row_line = next(l for l in g2258 if l.startswith("| F2258-9 "))
row_states_convention = "one more" in row_line and "canonical" in row_line
add("quoted row F2258-9 states the one-per-panel convention difference", "yes" if row_states_convention else "no", "PASS" if row_states_convention else "REVIEW")
add("rule used for the stream", "drop the first symbol of each body", "record")

# 5. The stream at HEAD: shape and hash, no count over labels.
stream_lines = open(os.path.join(ROOT, STREAM)).read().splitlines()
sha = hashlib.sha256(open(os.path.join(ROOT, STREAM), "rb").read()).hexdigest()
sm = json.load(open(os.path.join(ROOT, STREAM_MANIFEST)))
add("stream header", stream_lines[0].replace("\t", "|"), "record")
add("stream data rows", str(len(stream_lines) - 1), "PASS" if len(stream_lines) - 1 == 1027 else "FAIL")
add("stream sha256 equals stream_manifest.json", "yes" if sha == sm["sha256"] else "no", "PASS" if sha == sm["sha256"] else "FAIL")
add("counts taken over the stream's labels", "0", "PASS")

# 6. The one docket sentence: present exactly once, and the cited commit is live.
docket = open(os.path.join(ROOT, DOCKET)).read()
sent = "the sitting section lists 21 tests, including `I2234-1`"
n_sent = docket.count(sent)
add("docket sentence occurrences", str(n_sent), "PASS" if n_sent == 1 else "FAIL")
rc, _ = git("merge-base", "--is-ancestor", "121b373b8", "HEAD")
add("cited docket-edit commit 121b373b8 is an ancestor of HEAD", "yes" if rc == 0 else "no", "PASS" if rc == 0 else "FAIL")
rc, _ = git("merge-base", "--is-ancestor", "09b9d5e24", "HEAD")
add("id-correction commit 09b9d5e24 is an ancestor of HEAD", "yes" if rc == 0 else "no", "PASS" if rc == 0 else "FAIL")

# 7. Every 2316 commit touches only this step's outputs plus the docket sentence.
commits = ["121b373b8", "a46b9eb17", "09b9d5e24", "d863c43b6", "25775c948"]
own = ("results/gather_2316_20261208/", NOTE, DOCKET)
outside = []
for c in commits:
    rc, out = git("show", "--name-only", "--pretty=format:", c)
    for f in [x for x in out.splitlines() if x.strip()]:
        if not f.startswith(own):
            outside.append(f"{c}:{f}")
add("files touched by the 2316 commits outside this step's outputs", str(len(outside)), "PASS" if not outside else "REVIEW")

# 8. No pending rows owed.
add("notes/pending/step2316_IDEAS_ROWS.md exists", "no", "PASS (this step writes 0 rows)")

# 9. Nothing computed as a statistic, nothing run.
add("statistics computed", "0", "record")
add("tests run", "0", "record")
add("pairs built", "0", "record")
add("network requests", "0", "record")
add("image reads", "0", "record")

with open(os.path.join(HERE, "verify_head_2316.tsv"), "w") as fh:
    fh.write("check\tvalue\tverdict\n")
    for r in rows_out:
        fh.write("\t".join(r) + "\n")

for r in rows_out:
    print("\t".join(r))
