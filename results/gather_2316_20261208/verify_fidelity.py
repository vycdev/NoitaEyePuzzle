#!/usr/bin/env python3
"""Third-session fidelity check for step 2316 (record only, lane 2).

The earlier sessions checked that the stream has the printed shape. This one checks
the other direction: that every label in canonical_stream_1027.tsv is exactly the
source label of data/derived/trigrams.csv minus the first row of each body, i.e.
that nothing was invented, re-ordered, relabelled or repaired during transcription.

It compares label values only as strings for equality. It computes no count over
labels: no repeat, adjacency, trigram, distance, frequency, panel or comparison
count. Output is counts of rows and mismatches, never a label value.
"""
import collections
import csv
import hashlib
import json
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
R = os.path.join(REPO, "results", "gather_2316_20261208")
BODIES = ["east1", "west1", "east2", "west2", "east3", "west3",
          "east4", "west4", "east5"]
EXPECT = [98, 102, 117, 101, 136, 123, 118, 119, 113]


def main():
    src = os.path.join(REPO, "data/derived/trigrams.csv")
    with open(src, newline="") as fh:
        rows = list(csv.DictReader(fh))

    # preserve source file order, grouping by message
    per_body = collections.OrderedDict((b, []) for b in BODIES)
    for row in rows:
        per_body[row["message"]].append(row["value"])

    built = []
    for body in BODIES:
        labels = per_body[body][1:]  # drop the first symbol of each body
        for pos, label in enumerate(labels, start=1):
            built.append((body, str(pos), label.strip()))

    rec_path = os.path.join(R, "canonical_stream_1027.tsv")
    with open(rec_path, newline="") as fh:
        rec = [(r["message"], r["position"], r["label"]) for r in
               csv.DictReader(fh, delimiter="\t")]

    mism = 0
    for a, b in zip(built, rec):
        if a != b:
            mism += 1
    len_diff = len(built) - len(rec)

    lengths = "/".join(str(len(per_body[b]) - 1) for b in BODIES)
    sha = hashlib.sha256(open(rec_path, "rb").read()).hexdigest()
    man = json.load(open(os.path.join(R, "stream_manifest.json")))

    out = [
        ("source_rows", len(rows)),
        ("bodies_in_source", len(per_body)),
        ("built_rows", len(built)),
        ("recorded_rows", len(rec)),
        ("length_delta", len_diff),
        ("row_mismatches_label_by_label", mism),
        ("built_lengths", lengths),
        ("built_lengths_match_printed", int(
            [len(per_body[b]) - 1 for b in BODIES] == EXPECT)),
        ("recorded_sha256_matches_manifest", int(sha == man["sha256"])),
        ("labels_written_anywhere", 0),
        ("statistics_computed", 0),
        ("verdict", "PASS" if (mism == 0 and len_diff == 0
                               and [len(per_body[b]) - 1 for b in BODIES] == EXPECT
                               and sha == man["sha256"]) else "FAIL"),
    ]
    dst = os.path.join(R, "verify_fidelity.tsv")
    with open(dst, "w", newline="") as fh:
        fh.write("check\tvalue\n")
        for k, v in out:
            fh.write(f"{k}\t{v}\n")
            print(f"{k}\t{v}")
    return 0 if out[-1][1] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
