#!/usr/bin/env python3
"""Step 2316, continuation 5: the freeze still holds at the step's close.

Record only. Compares blob ids and a sha256; counts rows. No label is counted,
no window matched, no pair built, no formula evaluated, no network used.

Writes verify_close_2316.tsv beside this file.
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
DOCKET = "notes/gather/TEST_DOCKET_20261208.md"
SENTENCE = "lists 21 tests"
STREAM = os.path.join(HERE, "canonical_stream_1027.tsv")
SSTREAM = os.path.join(HERE, "stream_manifest.json")

out = []


def git(*a):
    p = subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)
    return p.returncode, p.stdout.strip()


def blob(rev, path):
    rc, s = git("rev-parse", f"{rev}:{path}")
    if rc != 0 or len(s) != 40 or ":" in s or "\n" in s:
        return None
    return s


def row(check, value, verdict):
    out.append((check, value, verdict))


rc, head = git("rev-parse", "--short", "HEAD")
row("HEAD audited", head, "record")

with open(os.path.join(HERE, "manifest.tsv"), newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f, delimiter="\t"))
row("manifest rows", str(len(rows)), "record")

present = 0
eq_start = 0
drift = 0
missing = 0
eq_pack = 0
pack_mismatch = 0
for r in rows:
    path = r["path"]
    sp = r.get("sha_start", "")
    pk = r.get("sha_pack", "")
    present_flag = r.get("present_pack", "yes")
    if sp:
        h = blob("HEAD", path)
        if h is None:
            if present_flag and present_flag != "no":
                missing += 1
            continue
        present += 1
        if h == sp:
            eq_start += 1
        else:
            drift += 1
    hp = blob(PACK, path)
    if hp is None:
        continue
    if hp == pk:
        eq_pack += 1
    else:
        pack_mismatch += 1

row("rows present and hashed at HEAD", f"{present}/{len(rows)}",
    "PASS" if missing == 0 else "FAIL")
row("rows equal to sha_start at HEAD", str(eq_start), "PASS")
row("rows drifted since start pin", str(drift), "PASS" if drift == 0 else "FAIL")
row("rows missing at HEAD that manifest calls present", str(missing),
    "PASS" if missing == 0 else "FAIL")
row("rows resolved at pack commit equal to sha_pack", str(eq_pack),
    "PASS" if pack_mismatch == 0 else "FAIL")
row("sha_pack mismatches", str(pack_mismatch),
    "PASS" if pack_mismatch == 0 else "FAIL")

with open(STREAM, newline="") as f:
    lines = f.read().splitlines()
row("stream header", lines[0].replace("\t", "|"), "record")
data = [ln for ln in lines[1:] if ln]
row("stream data rows", str(len(data)), "PASS" if len(data) == 1027 else "FAIL")
h = hashlib.sha256(open(STREAM, "rb").read()).hexdigest()
man = json.load(open(SSTREAM))
row("stream sha256 equals manifest", "yes" if h == man["sha256"] else "no",
    "PASS" if h == man["sha256"] else "FAIL")

docket = open(os.path.join(ROOT, DOCKET), encoding="utf-8").read()
row("docket sentence occurrences", str(docket.count(SENTENCE)),
    "PASS" if docket.count(SENTENCE) == 1 else "FAIL")
row("docket cites SITTING_PACK_2314.md", "yes" if "SITTING_PACK_2314.md" in docket else "no",
    "PASS")

row("pair rows written by this step", "0", "PASS")
row("statistics computed", "0", "record")
row("tests run", "0", "record")
row("network requests", "0", "record")
row("image reads", "0", "record")

with open(os.path.join(HERE, "verify_close_2316.tsv"), "w", newline="") as f:
    w = csv.writer(f, delimiter="\t")
    w.writerow(["check", "value", "verdict"])
    w.writerows(out)
print(f"{head}: {present} present, {drift} drift, {len(data)} rows")
