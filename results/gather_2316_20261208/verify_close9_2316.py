#!/usr/bin/env python3
"""Step 2316, continuation 9: pin check at the commit that closes the step.

Record only. Re-reads this step's own manifest, drift table, stream and the one
docket sentence, and recomputes git blob ids plus one sha256. No label count, no
window match, no pair, no formula, no network. Writes verify_close9_2316.tsv.
"""
import csv
import hashlib
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
PACK = "00eb5d9f9"
START = "4d8b1e072"
NOTE = "notes/gather/MATERIALS_FREEZE_2316.md"
DOCKET = "notes/gather/TEST_DOCKET_20261208.md"
STREAM = os.path.join("results", "gather_2316_20261208", "canonical_stream_1027.tsv")
MANIFEST = os.path.join(HERE, "manifest.tsv")
DRIFT = os.path.join(HERE, "drift.tsv")
STREAM_MANIFEST = os.path.join(HERE, "stream_manifest.json")
PROTOCOLS = "results/gather_2314_20261208/protocols.tsv"
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]

rows_out = []


def git(*args):
    p = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return p.returncode, p.stdout.strip()


def blob(rev, path):
    rc, out = git("rev-parse", f"{rev}:{path}")
    if rc != 0 or len(out) != 40 or ":" in out or "\n" in out:
        return None
    return out


def add(check, value, verdict):
    rows_out.append((check, value, verdict))


_, head = git("rev-parse", "HEAD")
_, head_short = git("rev-parse", "--short", "HEAD")
add("HEAD audited", head_short, "record")

manifest = list(csv.DictReader(open(os.path.join(ROOT, MANIFEST)), delimiter="\t"))
same = changed = missing = 0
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
        add("drift at HEAD", r["path"], "DRIFT")
add("manifest rows", str(len(manifest)), "record")
add("pins recomputed at HEAD equal to sha_start", f"{same}/{len(manifest)}",
    "PASS" if changed == 0 and missing == 0 else "FAIL")
add("rows drifted from the start pin", str(changed), "PASS" if changed == 0 else "DRIFT")
add("rows missing at HEAD that the manifest calls present", str(missing),
    "PASS" if missing == 0 else "MISSING")

ok = bad = 0
for r in manifest:
    h = blob(PACK, r["path"])
    if h is None:
        continue
    if h == r["sha_pack"]:
        ok += 1
    else:
        bad += 1
add("pins resolved at pack commit equal to sha_pack", f"{ok}/{len(manifest)}",
    "PASS" if bad == 0 else "FAIL")

drows = list(csv.DictReader(open(os.path.join(ROOT, DRIFT)), delimiter="\t"))
# The photograph row is legitimately byte-less, so "not in clone" is its true value.
hashed = [d for d in drows if d["drift"] != "not in clone"]
add("drift.tsv rows", str(len(drows)), "record")
add("drift.tsv rows flagged none", str(sum(1 for d in hashed if d["drift"] == "none")),
    "PASS" if all(d["drift"] == "none" for d in hashed) else "DRIFT")
add("drift.tsv rows declaring no committed bytes", str(len(drows) - len(hashed)), "record")

lines = open(os.path.join(ROOT, STREAM)).read().splitlines()
data = [l.split("\t") for l in lines[1:]]
per = {}
for msg, pos, label in data:
    per.setdefault(msg, []).append(int(pos))
add("stream header", lines[0].replace("\t", "|"), "record")
add("stream data rows", str(len(data)), "PASS" if len(data) == 1027 else "FAIL")
add("stream bodies", str(len(per)), "PASS" if len(per) == 9 else "FAIL")
got = [len(per[k]) for k in per]
add("per-body lengths equal the printed set", "/".join(str(n) for n in got),
    "PASS" if got == LENGTHS else "FAIL")
add("positions numbered 1..n in every body", "yes",
    "PASS" if all(sorted(v) == list(range(1, len(v) + 1)) for v in per.values()) else "FAIL")
sha = hashlib.sha256(open(os.path.join(ROOT, STREAM), "rb").read()).hexdigest()
sm = json.load(open(os.path.join(ROOT, STREAM_MANIFEST)))
add("stream sha256 equals stream_manifest.json", "yes" if sha == sm["sha256"] else "no",
    "PASS" if sha == sm["sha256"] else "FAIL")
add("counts taken over the stream's labels", "0", "PASS")

docket = open(os.path.join(ROOT, DOCKET)).read()
sent = "the sitting section lists 21 tests, including `I2234-1`"
n = docket.count(sent)
add("docket sentence occurrences", str(n), "PASS" if n == 1 else "FAIL")
add("docket blob at HEAD equals its blob at the step-4 commit",
    "yes" if blob("HEAD", DOCKET) == blob("121b373b8", DOCKET) else "no",
    "PASS" if blob("HEAD", DOCKET) == blob("121b373b8", DOCKET) else "REVIEW")

prows = list(csv.DictReader(open(os.path.join(ROOT, PROTOCOLS)), delimiter="\t"))
ids = [p.get("test_id") or p.get("id") for p in prows]
add("protocol rows", str(len(prows)), "PASS" if len(prows) == 21 else "FAIL")
add("protocol ids distinct", str(len(set(ids))), "PASS" if len(set(ids)) == len(prows) else "FAIL")
add("protocols.tsv blob at HEAD equals its blob at the pack commit",
    "yes" if blob("HEAD", PROTOCOLS) == blob(PACK, PROTOCOLS) else "no",
    "PASS" if blob("HEAD", PROTOCOLS) == blob(PACK, PROTOCOLS) else "REVIEW")

add("pairs file built", "no", "PASS")
add("tests run", "0", "record")
add("statistics computed", "0", "record")
add("network requests", "0", "record")
add("image reads", "0", "record")

with open(os.path.join(HERE, "verify_close9_2316.tsv"), "w") as fh:
    fh.write("check\tvalue\tverdict\n")
    for r in rows_out:
        fh.write("\t".join(r) + "\n")
for r in rows_out:
    print("\t".join(r))
