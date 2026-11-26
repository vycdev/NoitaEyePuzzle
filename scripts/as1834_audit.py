"""Recount power and fixed-key source shifts from the sealed CSV receipts."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from math import log2
from statistics import median
import csv

from as1834_clock import OUT, checkpoint, read, tick

SIZES = (20, 24, 27, 30, 36)
LANGUAGES = ("en", "fi")
LAWS = ("L1249", "W4")
CELLS = tuple(product(SIZES, LANGUAGES, LAWS))


def csv_rows(name):
    with (OUT / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def cell(row):
    return int(row["used_target"]), row["language"], row["law"]


def ident(row):
    return row["partition"], cell(row), int(row["book"]), int(row["index"])


def audit():
    decision = read("STAGE2")
    for receipt in decision["receipts"]:
        payload = (OUT / receipt["file"]).read_bytes()
        assert len(payload) == receipt["bytes"] and sha256(payload).hexdigest() == receipt["sha256"]
    reference = csv_rows("REFERENCE_PLANTS.csv")
    heldout = csv_rows("HELDOUT_PLANTS.csv")
    scores = csv_rows("HELDOUT_SCORES.csv")
    accepted = Counter()
    plants = {}
    for row in reference + heldout:
        key = ident(row)
        assert key not in plants
        plants[key] = row
        size, lang, law = cell(row)
        assert size == int(row["used"])
        assert size <= int(row["nominal_sites"]) <= min(41, size + 8)
        assert 0 < float(row["entropy_bits"]) <= log2(size)
        assert 1 <= int(row["zero_proposals"]) <= 128
        assert int(row["source_attempts"]) >= int(row["zero_proposals"])
        accepted[key[:3]] += 1
    for fold, expected in (("train", 80), ("calibration", 64), ("paired", 10)):
        counts = [n for key, n in accepted.items() if key[0] == fold]
        assert counts == [expected] * 40
    by_variant = defaultdict(list)
    for row in scores:
        assert ident(row) in plants
        result_set = [int(s) for s in row["compatible"].split()]
        assert result_set == [s for s in SIZES if float(row[f"p{s}"]) > 0.1]
        assert int(row["estimate"]) in result_set
        by_variant[row["variant"]].append(row)
    audit_modes = {}
    for mode, outcome in decision["pilots"].items():
        rows = by_variant[mode]
        count_good = count_true = point_pass = exclusion_pass = 0
        shifts = []
        for label in CELLS:
            size, lang, law = label
            name = "/".join(map(str, label))
            pilot = [r for r in rows if r["partition"] == "pilot-" + mode and cell(r) == label]
            assert len(pilot) == 10 and sorted(Counter(r["book"] for r in pilot).values()) == [5, 5]
            estimates = [int(r["estimate"]) for r in pilot]
            sets = [{int(s) for s in r["compatible"].split()} for r in pilot]
            within3 = sum(size - 3 <= t <= size + 3 for t in estimates)
            true = sum(size in s for s in sets)
            excludes_low = sum(20 not in s for s in sets)
            excludes_high = sum(36 not in s for s in sets)
            result = outcome["cells"][name]
            assert (within3, true, excludes_low, excludes_high) == (
                result["within3"], result["coverage"], result["exclude20"], result["exclude36"])
            count_good += within3
            count_true += true
            point_pass += within3 >= 8
            exclusion_pass += size == 27 and min(excludes_low, excludes_high) >= 8

            paired = [r for r in rows if r["partition"] == "paired" and cell(r) == label]
            order = decision["source_sensitivity"][mode]["cells"][name]["book_order"]
            estimates_by_book = {(int(r["book"]), int(r["index"])): int(r["estimate"]) for r in paired}
            assert len(paired) == len(estimates_by_book) == 20
            differences = []
            for i in range(10):
                a, b = [plants["paired", label, book, i] for book in order]
                assert a["nominal_sites"] == b["nominal_sites"]
                differences.append(estimates_by_book[order[1], i] - estimates_by_book[order[0], i])
            expected = decision["source_sensitivity"][mode]["cells"][name]
            assert differences == expected["signed_shifts"]
            assert median(differences) == expected["median_signed_shift"]
            shifts.extend(differences)
        assert (count_good, count_true, point_pass, exclusion_pass) == (
            outcome["total_within3"], outcome["total_covered"], outcome["point_pass_cells"],
            outcome["endpoint_pass_cells"])
        assert outcome["passed"] == (point_pass == 20 and exclusion_pass == 4)
        sensitivity = decision["source_sensitivity"][mode]
        assert sensitivity["above3"] == sum(abs(v) > 3 for v in shifts)
        assert sensitivity["max_abs_shift"] == max(map(abs, shifts))
        audit_modes[mode] = dict(point_pass_cells=point_pass, endpoint_pass_cells=exclusion_pass,
                                 source_pairs=len(shifts))
    assert len(reference) == 5760
    assert len(heldout) == 400 + 200 * len(audit_modes)
    assert len(scores) == 600 * len(audit_modes)
    stage3 = read("STAGE3")
    assert stage3["raw_eye_reads"] == int(decision["selected"] is not None)
    tick(read("STAGE4_START")["deadline_awake_seconds"])
    checkpoint("AUDIT", "PASS", accepted_reference=len(reference), heldout_plant_rows=len(heldout),
               score_rows=len(scores), modes=audit_modes, raw_eye_reads_this_audit=0)


if __name__ == "__main__":
    audit()
