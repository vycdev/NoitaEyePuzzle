#!/usr/bin/env python3
"""Step 2316 continuation 8: whole-step scope audit.

Record only. No research code, no count on the eyes, no network.

Three checks no earlier session of this step made:

  1. Every path touched by any commit whose subject starts "Step 2316" is
     listed once, and every one of them is either this step's own output
     directory or the note itself or the one docket file stage 4 edits.
     Earlier sessions checked individual commits; none audited the union.
  2. The docket edit is read at line granularity: how many lines were added
     and removed, and whether any Markdown table line moved. Stage 4 promised
     "one sentence, no table cell, no id, no cost".
  3. The 22 present manifest rows still hash to their recorded `sha_start`
     blob at HEAD, and the stream still has 1,027 rows at the printed
     per-body lengths.

Writes verify_scope_2316.tsv next to this script.
"""
import csv
import hashlib
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(__file__).resolve().parent
OWN_DIR = "results/gather_2316_20261208/"
NOTE = "notes/gather/MATERIALS_FREEZE_2316.md"
DOCKET = "notes/gather/TEST_DOCKET_20261208.md"
PRINTED_LENGTHS = {
    "east1": 98, "west1": 102, "east2": 117, "west2": 101, "east3": 136,
    "west3": 123, "east4": 118, "west4": 119, "east5": 113,
}


def git(*args):
    return subprocess.run(
        ["git", "-C", str(ROOT), *args],
        check=True, capture_output=True, text=True,
    ).stdout


def main():
    rows = []

    def add(check, got, want, ok):
        rows.append((check, str(got), str(want), "PASS" if ok else "FAIL"))

    head = git("rev-parse", "--short", "HEAD").strip()
    add("head_commit", head, "any", True)

    commits = [c for c in git("log", "--pretty=%h", "--grep=^Step 2316").split() if c]
    add("step_commits", len(commits), ">=12", len(commits) >= 12)

    paths = set()
    for c in commits:
        for line in git("show", "--name-only", "--pretty=format:", c, "--").splitlines():
            line = line.strip()
            if line:
                paths.add(line)
    own = {p for p in paths if p.startswith(OWN_DIR)}
    outside = sorted(p for p in paths if not p.startswith(OWN_DIR))
    add("distinct_paths_touched", len(paths), "note + own dir + docket only",
        set(outside) <= {NOTE, DOCKET})
    add("paths_in_own_output_dir", len(own), ">=23", len(own) >= 23)
    add("paths_outside_own_dir", ";".join(outside), NOTE + ";" + DOCKET,
        outside == sorted([NOTE, DOCKET]) or outside == [DOCKET, NOTE])

    # 2. the docket edit, line by line
    # stage 4's commit is the only one that touches the docket
    docket_commit = git("log", "--pretty=%h", "-1", "--", DOCKET).strip()
    diff = git("show", "--pretty=format:", "--unified=0", docket_commit, "--", DOCKET)
    added = [ln[1:] for ln in diff.splitlines() if ln.startswith("+") and not ln.startswith("+++")]
    removed = [ln[1:] for ln in diff.splitlines() if ln.startswith("-") and not ln.startswith("---")]
    add("docket_lines_added", len(added), 2, len(added) == 2)
    add("docket_lines_removed", len(removed), 1, len(removed) == 1)
    table_touched = [ln for ln in added + removed if ln.lstrip().startswith("|")]
    add("docket_table_lines_moved", len(table_touched), 0, not table_touched)
    sentence = " ".join(ln.strip() for ln in added).replace("inputs. ", "")
    has_id = "I2234-1" in sentence
    has_pack = "SITTING_PACK_2314.md" in sentence
    has_21 = "21 tests" in sentence
    add("docket_sentence_names_count", has_21, True, has_21)
    add("docket_sentence_names_id", has_id, True, has_id)
    add("docket_sentence_names_pack", has_pack, True, has_pack)
    add("docket_sentence_appearances", git("show", "HEAD:" + DOCKET).count("Step 2316: the sitting section lists 21 tests"),
        1, git("show", "HEAD:" + DOCKET).count("Step 2316: the sitting section lists 21 tests") == 1)

    # 3. pins and stream at HEAD
    with (OUT / "manifest.tsv").open(newline="") as fh:
        manifest = list(csv.DictReader(fh, delimiter="\t"))
    equal = differ = absent = 0
    for row in manifest:
        path, want = row["path"], row["sha_start"]
        if row["present_start"] != "yes":
            absent += 1
            continue
        try:
            got = git("rev-parse", f"HEAD:{path}").strip()
        except subprocess.CalledProcessError:
            differ += 1
            continue
        if got == want:
            equal += 1
        else:
            differ += 1
    add("manifest_rows", len(manifest), 23, len(manifest) == 23)
    add("pins_equal_at_head", equal, 22, equal == 22)
    add("pins_differ_at_head", differ, 0, differ == 0)
    add("pins_absent", absent, 1, absent == 1)

    stream = (OUT / "canonical_stream_1027.tsv").read_text().splitlines()
    header, body = stream[0], stream[1:]
    add("stream_header", header, "message\tposition\tlabel", header == "message\tposition\tlabel")
    add("stream_data_rows", len(body), 1027, len(body) == 1027)
    digests = {}
    for line in body:
        msg = line.split("\t")[0]
        digests[msg] = digests.get(msg, 0) + 1
    add("stream_bodies", len(digests), 9, len(digests) == 9)
    mismatched = [m for m in PRINTED_LENGTHS if digests.get(m) != PRINTED_LENGTHS[m]]
    add("bodies_at_printed_length", "0 mismatched" if not mismatched else ",".join(mismatched),
        "0 mismatched", not mismatched)
    sha = hashlib.sha256((OUT / "canonical_stream_1027.tsv").read_bytes()).hexdigest()
    recorded = json.loads((OUT / "stream_manifest.json").read_text())["sha256"]
    add("stream_sha256_matches_manifest", sha == recorded, True, sha == recorded)

    with (OUT / "verify_scope_2316.tsv").open("w", newline="") as fh:
        fh.write("check\tobserved\texpected\tverdict\n")
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerows(rows)
    fails = [r for r in rows if r[3] == "FAIL"]
    print(f"{len(rows)} checks, {len(fails)} failures")
    for r in fails:
        print("FAIL", r)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
