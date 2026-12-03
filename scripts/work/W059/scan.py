#!/usr/bin/env python3
"""Screen the registered Eye passages for gains from within-window rotations."""

import csv
import hashlib
import io
import json
import random
import re
import sys
import time
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES
from tier1_numeric_isomorphs import pattern_and_order


BODY_NAMES = tuple(f"{name[0].upper()}{name[-1]}" for name in NAMES)
ATLAS = "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
CORPUS = "data/derived/trigrams.csv"
NOTE = "notes/work/WORK_W059.md"
OUT = "results/work/W059/screen.json"
SUFFIX_START = 24
SEED = 590224030
DRAWS = 399


@dataclass(frozen=True, order=True)
class Endpoint:
    body: int
    start: int
    width: int

    def label(self):
        return [BODY_NAMES[self.body], self.start, self.width]

    def extract(self, packet):
        return packet[self.body][self.start:self.start + self.width]


def parse_atlas(text):
    rows = []
    for row in re.finditer(
        r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) "
        r"\[(\d+),(\d+)\) \| -?\d+ \| (\d+) \|",
        text, re.MULTILINE,
    ):
        ident, left, a, end_a, right, b, end_b, width = row.groups()
        width = int(width)
        assert int(end_a) - int(a) == int(end_b) - int(b) == width
        rows.append((ident, Endpoint(BODY_NAMES.index(left), int(a), width),
                     Endpoint(BODY_NAMES.index(right), int(b), width)))
    assert [row[0] for row in rows] == [f"P{i:02}" for i in range(1, 19)]
    return rows


def load_bodies(text):
    messages = {name: [] for name in NAMES}
    for row in csv.DictReader(io.StringIO(text)):
        values = messages[row["message"]]
        assert int(row["index"]) == len(values)
        values.append(int(row["value"]))
    packet = tuple(tuple(messages[name][1:]) for name in NAMES)
    assert all(no_double(values) for values in messages.values())
    assert all(body[0] == 66 for body in packet)
    assert sum(map(len, packet)) == 1027
    assert set().union(*map(set, packet)) == set(range(83))
    return packet


def rotate(values, shift):
    return values[shift:] + values[:shift]


def no_double(values):
    return all(a != b for a, b in zip(values, values[1:]))


def repeat_counts(values):
    histogram = Counter(values)
    return len(values) - len(histogram), sum(n >= 2 for n in histogram.values())


def pattern(values):
    return pattern_and_order(values)[0]


def bijection(left, right):
    """Construct independent forward and inverse maps via positional constraints."""
    assert len(left) == len(right)
    forward, inverse = {}, {}
    for a, b in zip(left, right):
        if forward.setdefault(a, b) != b or inverse.setdefault(b, a) != a:
            return None
    assert tuple(forward[a] for a in left) == right
    assert tuple(inverse[b] for b in right) == left
    return forward, inverse


def tally(packet, endpoints, pairs, audit=False):
    windows = {key: key.extract(packet) for key in endpoints}
    assert all(len(values) == key.width for key, values in windows.items())
    counts = {key: repeat_counts(values) for key, values in windows.items()}
    patterns = {
        key: [pattern(rotate(values, shift)) for shift in range(key.width)]
        for key, values in windows.items()
        if counts[key][0] >= 3 and counts[key][1] >= 2
    }

    by_width = {width: Counter() for width in sorted({key.width for key in endpoints})}
    hits = []
    body_pairs = set()
    for left, right in pairs:
        width_counts = by_width[left.width]
        width_counts["pairs_in_geometric_menu"] += 1
        if left not in patterns or right not in patterns:
            continue
        width_counts["pairs_meeting_repeat_floor"] += 1
        left_values, right_values = windows[left], windows[right]
        equal_at_zero = patterns[left][0] == patterns[right][0]
        if audit:
            assert equal_at_zero == (bijection(left_values, right_values) is not None)
            width_counts["direct_checks"] += 1
        if equal_at_zero:
            width_counts["zero_phase_exclusions"] += 1
            continue
        width_counts["eligible_pairs"] += 1
        witnesses = []
        for shift in range(1, left.width):
            width_counts["rotations_tested"] += 1
            matches = patterns[left][0] == patterns[right][shift]
            maps = None
            if matches or audit:
                maps = bijection(left_values, rotate(right_values, shift))
                assert matches == (maps is not None)
                if audit:
                    width_counts["direct_checks"] += 1
            if matches:
                forward, inverse = maps
                witnesses.append({"left_shift": shift, "forward": sorted(forward.items()),
                                  "inverse": sorted(inverse.items())})
        if witnesses:
            width_counts["gains"] += 1
            width_counts["matching_rotations"] += len(witnesses)
            body_pairs.add((BODY_NAMES[left.body], BODY_NAMES[right.body]))
            hits.append({"left": left.label(), "right": right.label(), "witnesses": witnesses})

    keys = ("pairs_in_geometric_menu", "pairs_meeting_repeat_floor", "zero_phase_exclusions",
            "eligible_pairs", "rotations_tested", "direct_checks", "gains", "matching_rotations")
    total = sum(by_width.values(), Counter())
    return {
        "counts": {key: total[key] for key in keys},
        "by_width": {width: {key: row[key] for key in keys} for width, row in by_width.items()},
        "repeat_eligible_endpoints": len(patterns),
        "gaining_body_pairs": sorted(body_pairs),
        "hits": hits,
    }


def legal_offsets(body, start):
    prefix, suffix = body[:start], body[start:]
    return tuple(k for k in range(len(suffix)) if no_double(prefix + rotate(suffix, k)))


def run_controls():
    a = (0, 1, 0, 2, 1, 3, 0, 4)
    positive = tuple(v + 10 for v in rotate(a, len(a) - 3))
    negative = (10, 11, 12, 10, 11, 13, 10, 14)
    zero = tuple(v + 10 for v in a)
    pair = Endpoint(0, 0, len(a)), Endpoint(1, 0, len(a))
    assert all(Counter(a) == Counter(v - 10 for v in b) for b in (positive, negative, zero))
    results = {
        label: tally((a, b), pair, [pair], audit=True)
        for label, b in [("rotated", positive), ("equal_histogram", negative), ("zero_phase", zero)]
    }
    hit, = results["rotated"]["hits"]
    witness, = hit["witnesses"]
    assert witness["left_shift"] == 3
    assert witness["forward"] == [(v, v + 10) for v in sorted(set(a))]
    assert results["equal_histogram"]["counts"]["rotations_tested"] == 7
    assert results["equal_histogram"]["counts"]["gains"] == 0
    assert results["zero_phase"]["counts"]["zero_phase_exclusions"] == 1
    assert results["zero_phase"]["counts"]["rotations_tested"] == 0
    assert legal_offsets((1, 0, 1, 2), 1) == (0, 2)
    assert legal_offsets((1, 0, 1, 2, 0), 1) == (0,)
    return {
        "results": results,
        "prefix_boundary_legal_offsets": [0, 2],
        "internal_seam_legal_offsets": [0],
    }


def run_null(packet, endpoints, pairs):
    rng = random.Random(SEED)
    supports = [legal_offsets(body, SUFFIX_START) for body in packet]
    assert all(0 in support for support in supports)
    rows = []
    for _ in range(DRAWS):
        offsets = [rng.choice(support) for support in supports]
        shifted = tuple(body[:SUFFIX_START] + rotate(body[SUFFIX_START:], shift)
                        for body, shift in zip(packet, offsets))
        assert all(no_double(body) for body in shifted)
        result = tally(shifted, endpoints, pairs)
        rows.append({"left_shifts": offsets, **result["counts"],
                     "gaining_body_pairs": result["gaining_body_pairs"],
                     "repeat_eligible_endpoints": result["repeat_eligible_endpoints"]})
    return rows, {
        name: {"all_offsets": len(body) - SUFFIX_START, "legal_offsets": support}
        for name, body, support in zip(BODY_NAMES, packet, supports)
    }


def describe_atlas_overlap(packet, registered, hits):
    """Annotate the observed witnesses using the old linear coordinate pairs."""
    aligned = {}
    for ident, left, right in registered:
        left, right = sorted((left, right))
        aligned.setdefault((left.body, right.body), []).append(
            (ident, set(zip(range(left.start, left.start + left.width),
                            range(right.start, right.start + right.width))))
        )
    for hit in hits:
        left, right = (Endpoint(BODY_NAMES.index(name), start, width)
                       for name, start, width in (hit["left"], hit["right"]))
        old_rows = aligned.get((left.body, right.body), [])
        left_values, right_values = left.extract(packet), right.extract(packet)
        left_counts, right_counts = Counter(left_values), Counter(right_values)
        for witness in hit["witnesses"]:
            shift = witness["left_shift"]
            pairs = {(left.start + i, right.start + (i + shift) % left.width)
                     for i in range(left.width)}
            overlap = {ident: len(pairs & cells) for ident, cells in old_rows if pairs & cells}
            already_aligned = set().union(*(cells for _, cells in old_rows))
            outside = []
            for i, j in sorted(pairs - already_aligned):
                a, b = packet[left.body][i], packet[right.body][j]
                outside.append({"coordinates": [i, j], "glyphs": [a, b],
                                "window_multiplicities": [left_counts[a], right_counts[b]]})
            witness["atlas_context"] = {"overlap": overlap, "outside": outside}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def main():
    started = time.monotonic()
    controls = run_controls()
    atlas = (ROOT / ATLAS).read_bytes()
    corpus = (ROOT / CORPUS).read_bytes()
    note = (ROOT / NOTE).read_text(encoding="utf-8")
    protocol = note.split("## Test as fixed before running\n\n", 1)[1].split("\n## ", 1)[0].strip()
    registered = parse_atlas(atlas.decode("utf-8"))
    packet = load_bodies(corpus.decode("utf-8"))
    assert all(bijection(left.extract(packet), right.extract(packet)) is not None
               for _, left, right in registered)
    endpoints = sorted({key for _, left, right in registered for key in (left, right)})
    pairs = [(a, b) for a, b in combinations(endpoints, 2) if a.body != b.body and a.width == b.width]
    eye = tally(packet, endpoints, pairs, audit=True)
    rows, supports = run_null(packet, endpoints, pairs)
    observed = eye["counts"]["gains"]
    exceedances = sum(row["gains"] >= observed for row in rows)
    numerator, denominator = 1 + exceedances, 1 + DRAWS
    p = numerator / denominator
    verdict = "NOTHING"
    if observed:
        verdict = "SIGNAL" if len(eye["gaining_body_pairs"]) >= 2 and p <= .05 else "UNCLEAR"

    describe_atlas_overlap(packet, registered, eye["hits"])
    receipt = {
        "input_sha256": {ATLAS: sha256(atlas), CORPUS: sha256(corpus)},
        "protocol_section_sha256": sha256(protocol.encode("utf-8")),
        "body_order": BODY_NAMES,
        "registered_rows_verified": len(registered),
        "deduplicated_endpoints": [key.label() for key in endpoints],
        "controls": controls,
        "eye": eye,
        "null": {
            "seed": SEED, "suffix_start_body_index": SUFFIX_START,
            "supports": supports, "draws": rows,
            "gain_histogram": dict(sorted(Counter(row["gains"] for row in rows).items())),
            "inclusive_tail": {"exceedances": exceedances, "numerator": numerator,
                               "denominator": denominator, "p": p},
        },
        "verdict": verdict,
        "runtime_seconds": time.monotonic() - started,
    }
    (ROOT / OUT).write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({"eye_counts": eye["counts"], "gaining_body_pairs": eye["gaining_body_pairs"],
                      "null_gain_histogram": receipt["null"]["gain_histogram"],
                      "p": p, "verdict": verdict, "runtime_seconds": receipt["runtime_seconds"]},
                     indent=2))


if __name__ == "__main__":
    main()
