"""W070 follow-up: same speech formula in odd/even runos with matched contexts."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random
import time

from independent import BOOK, ATLAS, OUT, centered, read_atlas, read_verse
from verse_islands import FORMULA, Window, compare, write_json

SEED = 700003072
N_NULL = 199
EDITS = ("insertion_or_omission", "replacement")


@dataclass(frozen=True)
class Context:
    runo: int
    center: int
    row: int
    window: Window


def context(chapter, runo, center):
    lines, anchor, rows = centered(chapter, center, 6)
    forced = lines[:anchor] + (FORMULA,) + lines[anchor + 1:]
    return Context(runo, center, rows[anchor], Window(forced, anchor, rows))


def collect(chapters, parity):
    return [
        context(chapter, runo, center)
        for runo, chapter in enumerate(chapters, 1)
        if runo % 2 == parity
        for center, (_, line) in enumerate(chapter)
        if line == FORMULA
    ]


def between(window, early, late):
    return window.lines[early[1]:late[0]]


def shape(first, second, early, late):
    return (
        sum(map(len, first.lines[slice(*early[0])])),
        sum(map(len, between(first, early[0], late[0]))),
        sum(map(len, between(second, early[1], late[1]))),
        sum(map(len, first.lines[slice(*late[0])])),
    )


def compare_strict(first, second):
    result = compare(first, second)
    strict = []
    for row in result["witnesses"]:
        early, late, side = row["early"], row["late"], row["longer_side"]
        longer, shorter = (second, first) if side else (first, second)
        long_gap = between(longer, early[side], late[side])
        short_gap = between(shorter, early[1 - side], late[1 - side])
        base = early[side][1]
        if any(long_gap[:lo - base] + long_gap[hi - base:] == short_gap for lo, hi in row["length_blocks"]):
            strict.append((EDITS[0], row["change"], early, late))
    for row in result["ordered"]:
        early, late = row["early"], row["late"]
        a_count, b_count = (late[i][0] - early[i][1] for i in range(2))
        if row["change"] and 1 <= a_count <= 2 and 1 <= b_count <= 2:
            strict.append((EDITS[1], row["change"], early, late))
    return result, strict


def analyze(contexts, predicted=None, target_shapes=None, detailed=True):
    counts = Counter()
    changes = {edit: set() for edit in EDITS}
    witnesses = []
    atlas_shape_hits = []
    for a, b in combinations(contexts, 2):
        result, strict = compare_strict(a.window, b.window)
        counts["pair_comparisons"] += 1
        counts["same_runo_comparisons"] += a.runo == b.runo
        counts["matched_island_positions"] += len(result["islands"])
        counts["ordered_island_pairs"] += len(result["ordered"])
        counts["arithmetic_witnesses"] += len(result["witnesses"])
        pair_replay = set()
        for edit, change, early, late in strict:
            changes[edit].add(change)
            counts[f"{edit}_witnesses"] += 1
            if predicted is not None and change in predicted[edit]:
                pair_replay.add(edit)
            geometry = shape(a.window, b.window, early, late)
            targets = target_shapes.get(geometry, ()) if target_shapes and edit == EDITS[1] else ()
            if detailed and (len(witnesses) < 16 or targets):
                record = {
                    "edit": edit, "change": change, "shape": geometry,
                    "runos": [a.runo, b.runo], "anchor_rows": [a.row, b.row],
                    "islands": [a.window.lines[slice(*early[0])], a.window.lines[slice(*late[0])]],
                    "gaps": [between(a.window, early[0], late[0]), between(b.window, early[1], late[1])],
                }
                if len(witnesses) < 16:
                    witnesses.append(record)
                if targets:
                    atlas_shape_hits.append({**record, "atlas_settings": targets})
        for edit in pair_replay:
            counts[f"{edit}_replay_pairs"] += 1
        counts["union_replay_pairs"] += bool(pair_replay)
    return {
        "anchor_count": len(contexts),
        "runos": dict(Counter(entry.runo for entry in contexts)),
        "counts": dict(counts),
        "changes": {edit: sorted(delta) for edit, delta in changes.items()},
        "example_witnesses": witnesses,
        "atlas_shape_hits": atlas_shape_hits,
    }


def load_shapes():
    audit = json.loads((OUT / "INDEPENDENT.json").read_text(encoding="utf-8"))
    widths = {label: a[2] - a[1] for label, a, _ in read_atlas(ATLAS)}
    shapes = defaultdict(list)
    for row in audit["literal_gap_capacity"]["cases"]:
        early, late = row["early"], row["late"]
        for setting in row["replacement_length_settings"]:
            trim_a, trim_b = setting["facing_edge_trims"]
            a_gap, b_gap = setting["gaps"]
            key = widths[early] - trim_a, a_gap, b_gap, widths[late] - trim_b
            shapes[key].append((early, late, trim_a, trim_b))
    return shapes


def matched_pools(chapters, entries):
    by_runo = defaultdict(list)
    for entry in entries:
        by_runo[entry.runo].append(entry)
    strata = []
    for runo, group in sorted(by_runo.items()):
        chapter = chapters[runo - 1]
        occupied = {row for entry in group for row in entry.window.file_rows}
        required = Counter(
            (entry.window.anchor, len(entry.window.lines) - entry.window.anchor - 1)
            for entry in group
        )
        choices = defaultdict(list)
        for center, (_, line) in enumerate(chapter):
            if len(line) != len(FORMULA):
                continue
            entry = context(chapter, runo, center)
            profile = entry.window.anchor, len(entry.window.lines) - entry.window.anchor - 1
            if profile in required and not occupied.intersection(entry.window.file_rows):
                choices[profile].append(entry)
        for profile, count in required.items():
            strata.append((runo, profile, count, choices[profile]))
    return strata


def sample_null(strata, rng):
    odd, even = [], []
    for runo, _, count, choices in strata:
        (odd if runo % 2 else even).extend(rng.sample(choices, count))
    ordering = lambda entry: (entry.runo, entry.center)
    return sorted(odd, key=ordering), sorted(even, key=ordering)


def train(utc):
    started = time.monotonic()
    contexts = collect(read_verse(BOOK), 1)
    result = analyze(contexts, target_shapes=load_shapes())
    record = {
        "utc_from_date": utc,
        "script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "odd_runo_calibration": result,
        "anchor_rows": [entry.row for entry in contexts],
        "seconds_before_write": time.monotonic() - started,
    }
    write_json(OUT / "EDITION_TRAIN_SEAL.json", record)
    print(json.dumps({key: value for key, value in result.items() if key != "example_witnesses"}))


def score(utc):
    started = time.monotonic()
    sealed_bytes = (OUT / "EDITION_TRAIN_SEAL.json").read_bytes()
    sealed = json.loads(sealed_bytes)
    if sealed["script_sha256"] != sha256(Path(__file__).read_bytes()).hexdigest():
        raise ValueError("the follow-up script changed after training was sealed")
    chapters = read_verse(BOOK)
    odd, even = collect(chapters, 1), collect(chapters, 0)
    if sealed["anchor_rows"] != [entry.row for entry in odd]:
        raise ValueError("the training anchor rows changed")
    predictions = {edit: set(values) for edit, values in sealed["odd_runo_calibration"]["changes"].items()}
    test = analyze(even, predictions, load_shapes())
    observed = test["counts"].get("union_replay_pairs", 0)
    strata = matched_pools(chapters, odd + even)
    coverage = [
        {"runo": runo, "flanks": profile, "needed": count, "available": len(choices)}
        for runo, profile, count, choices in strata
    ]
    tail = None
    distribution = Counter()
    if all(row["available"] >= row["needed"] for row in coverage):
        rng = random.Random(SEED)
        for _ in range(N_NULL):
            odd_null, even_null = sample_null(strata, rng)
            fit = analyze(odd_null, detailed=False)
            null_predictions = {edit: set(values) for edit, values in fit["changes"].items()}
            test_null = analyze(even_null, null_predictions, detailed=False)
            distribution[test_null["counts"].get("union_replay_pairs", 0)] += 1
        tail = (1 + sum(count for score, count in distribution.items() if score >= observed)) / (N_NULL + 1)
    result = {
        "utc_from_date": utc,
        "odd_training_sha256": sha256(sealed_bytes).hexdigest(),
        "even_runo_holdout": test,
        "anchor_rows": [entry.row for entry in even],
        "matched_null_strata": coverage,
        "null_distribution": dict(distribution),
        "null_seed": SEED,
        "inclusive_tail": tail,
        "source_generalization_lead": tail is not None and bool(observed) and tail <= .05,
        "seconds_before_write": time.monotonic() - started,
    }
    write_json(OUT / "EDITION_HOLDOUT.json", result)
    print(json.dumps({key: value for key, value in result.items() if key not in {"anchor_rows", "matched_null_strata"}}))


def self_check():
    a, c = "A" * 25, "C" * 34
    first = Window((FORMULA, a, "E" * 13, c), 0)
    inserted_two = Window((FORMULA, a, "G" * 14, "H" * 18, "E" * 13, c), 0)
    changed = Window((FORMULA, a, "F" * 12, c), 0)
    false_length_match = Window((FORMULA, a, "F" * 12, "G" * 13, c), 0)
    for left, right, wanted in (
        (first, inserted_two, [(EDITS[0], 32)]),
        (inserted_two, first, [(EDITS[0], -32)]),
        (first, changed, [(EDITS[1], -1)]),
        (first, false_length_match, [(EDITS[1], 12)]),
    ):
        result, strict = compare_strict(left, right)
        if [(edit, delta) for edit, delta, _, _ in strict] != wanted:
            raise ValueError("strict comparison disagrees with hand-computed control")
        if right == false_length_match and result["changes"] != [12]:
            raise ValueError("arithmetic-only insertion control did not reach the false add")
    print("4 strict edit controls passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("self-check", "train", "score"))
    parser.add_argument("--utc")
    args = parser.parse_args()
    if args.stage == "self-check":
        self_check()
    else:
        if not args.utc:
            parser.error("--utc from date -u is required")
        {"train": train, "score": score}[args.stage](args.utc)
