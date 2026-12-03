"""Count reordered units outside the registered shared windows."""

import hashlib
import json
import platform
import re
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from random import Random
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from work.W007.delayed_parity import LENGTHS, ORDER, no_doubles, read_eye_bodies
from work.W056.replay import EYE_INTERVALS, direct_scan, physical_bodies


ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
OUT = ROOT / "results/work/W056/reordered_units.json"
WIDTHS = (2, 3)
SEED = 20261203056
DRAWS = 399
ATTEMPT_CAP = 10_000
CONTROL = (
    (80, 1, 2, 3, 7, 1, 2, 3, 8, 81, 9, 5, 9),
    (80, 1, 2, 3, 10, 1, 2, 3, 9, 81, 8, 6, 8),
    (80, 1, 2, 3, 12, 1, 2, 3, 13, 81, 14, 15, 14),
)


def atlas_masks():
    rows = re.findall(
        r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\) \|",
        ATLAS.read_text(encoding="utf-8"),
        flags=re.MULTILINE,
    )
    assert [row[0] for row in rows] == [f"P{i:02}" for i in range(1, 19)]
    masked = {name: set(range(24)) for name in ORDER}
    lengths = dict(zip(ORDER, LENGTHS))
    for _, left, start_left, end_left, right, start_right, end_right in rows:
        assert int(end_left) - int(start_left) == int(end_right) - int(start_right)
        for name, start, end in ((left, start_left, end_left), (right, start_right, end_right)):
            assert 24 <= int(start) < int(end) <= lengths[name]
            masked[name].update(range(int(start), int(end)))
    masks = tuple(frozenset(masked[name]) for name in ORDER)
    assert sum(map(len, masks)) == 216 + 363
    return masks


def free_cells(bodies, masks):
    return tuple(tuple(i for i in range(len(body)) if i not in mask)
                 for body, mask in zip(bodies, masks))


def eligible_starts(free):
    starts = {}
    for width in WIDTHS:
        panels = []
        for cells in free:
            allowed = set(cells)
            panels.append(tuple(start for start in cells
                                if all(start + offset in allowed for offset in range(width))))
        starts[width] = panels
    return starts


def scan(bodies, starts):
    witnesses = {}
    distinct_count = {}
    for width, starts_by_body in starts.items():
        by_labels = defaultdict(lambda: defaultdict(list))
        counts = [0] * len(bodies)
        for panel, (body, positions) in enumerate(zip(bodies, starts_by_body)):
            for start in positions:
                unit = body[start:start + width]
                labels = tuple(sorted(unit))
                if len(set(labels)) == width:
                    by_labels[labels][panel].append((start, unit))
                    counts[panel] += 1

        matches = {}
        for labels, panels in by_labels.items():
            for left, right in combinations(panels, 2):
                pairs = [(a, b) for a, first in panels[left] for b, second in panels[right]
                         if first != second]
                if pairs:
                    matches[(labels, left, right)] = pairs
        witnesses[width] = matches
        distinct_count[width] = counts
    return witnesses, distinct_count


def witness_rows(bodies, names, matches):
    return {
        str(width): [
            {"labels": labels, "bodies": [names[left], names[right]], "occurrences": [
                {"starts": [a, b], "orders": [bodies[left][a:a + width], bodies[right][b:b + width]]}
                for a, b in pairs
            ]}
            for (labels, left, right), pairs in sorted(witnesses.items())
        ]
        for width, witnesses in matches.items()
    }


def check_controls():
    a, b, c = CONTROL
    reordered = (a, b[:2] + (b[3], b[2]) + b[4:], c)
    masks = ({0, 9},) * len(CONTROL)
    intervals = (((0, 1), (9, 10)),) * len(CONTROL)
    starts = eligible_starts(free_cells(CONTROL, masks))
    assert tuple(map(Counter, reordered)) == tuple(map(Counter, CONTROL))
    assert [row[0:1] + row[9:10] for row in reordered] == [
        row[0:1] + row[9:10] for row in CONTROL
    ]
    expected_reordered = {
        2: {((2, 3), 0, 1): [(2, 2), (6, 2)], ((2, 3), 1, 2): [(2, 2), (2, 6)]},
        3: {((1, 2, 3), 0, 1): [(1, 1), (5, 1)], ((1, 2, 3), 1, 2): [(1, 1), (1, 5)]},
    }
    results = {}
    for name, bodies, expected in (
        ("ordered_only", CONTROL, {2: {}, 3: {}}),
        ("reordered", reordered, expected_reordered),
    ):
        assert all(map(no_doubles, bodies))
        matches, _ = scan(bodies, starts)
        assert matches == expected == direct_scan(bodies, intervals), name
        results[name] = witness_rows(bodies, ("A", "B", "C"), matches)
    return results


def draw_body(body, free, original, rng):
    for attempt in range(1, ATTEMPT_CAP + 1):
        proposal = list(original)
        rng.shuffle(proposal)
        shuffled = list(body)
        for cell, label in zip(free, proposal):
            shuffled[cell] = label
        if no_doubles(shuffled):
            return shuffled, attempt
    raise RuntimeError(f"No valid body permutation in {ATTEMPT_CAP} attempts")


def null_draws(bodies, masks, free, starts):
    rng = Random(SEED)
    originals = [tuple(body[cell] for cell in cells) for body, cells in zip(bodies, free)]
    histograms = [Counter(body) for body in bodies]
    output = []
    for _ in range(DRAWS):
        packet = []
        attempts = []
        for index, (body, cells, values) in enumerate(zip(bodies, free, originals)):
            shuffled, tries = draw_body(body, cells, values, rng)
            assert Counter(shuffled) == histograms[index]
            assert all(shuffled[cell] == body[cell] for cell in masks[index])
            assert no_doubles(shuffled)
            packet.append(shuffled)
            attempts.append(tries)
        matches, _ = scan(packet, starts)
        output.append({"counts": [len(matches[width]) for width in WIDTHS], "attempts": attempts})
    return output


def main():
    start = perf_counter()
    masks = atlas_masks()
    controls = check_controls()
    bodies = read_eye_bodies()
    free = free_cells(bodies, masks)
    starts = eligible_starts(free)
    eye_matches, distinct_count = scan(bodies, starts)

    rebuilt = physical_bodies()
    assert rebuilt == bodies
    for actual, intervals in zip(masks, EYE_INTERVALS):
        assert actual == {i for low, high in intervals for i in range(low, high)}
    assert direct_scan(rebuilt, EYE_INTERVALS) == eye_matches

    draws = null_draws(bodies, masks, free, starts)
    eye_counts = [len(eye_matches[width]) for width in WIDTHS]
    total = sum(eye_counts)
    null_totals = [sum(draw["counts"]) for draw in draws]
    exceedances = sum(other >= total for other in null_totals)
    tail = (1 + exceedances) / (DRAWS + 1)
    verdict = "NOTHING" if total == 0 else "SIGNAL" if tail <= .05 else "UNCLEAR"

    input_paths = ("data/derived/trigrams.csv", "data/derived/messages.json",
                   str(ATLAS.relative_to(ROOT)))
    result = {
        "input_sha256": {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
                         for path in input_paths},
        "python": platform.python_version(),
        "body_order": ORDER,
        "body_lengths": LENGTHS,
        "masked_intervals": dict(zip(ORDER, EYE_INTERVALS)),
        "unmasked_cell_counts": list(map(len, free)),
        "widths": WIDTHS,
        "eligible_starts": {width: list(map(len, starts[width])) for width in WIDTHS},
        "distinct_label_starts": distinct_count,
        "control_witnesses": controls,
        "independent_coordinate_replay": "passed",
        "eye_witnesses": witness_rows(bodies, ORDER, eye_matches),
        "eye_counts": eye_counts,
        "eye_sum": total,
        "null_seed": SEED,
        "body_attempt_cap": ATTEMPT_CAP,
        "null_draws": draws,
        "null_sum_histogram": dict(sorted(Counter(null_totals).items())),
        "inclusive_exceedances": exceedances,
        "inclusive_tail": tail,
        "verdict": verdict,
        "elapsed_seconds": perf_counter() - start,
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in
                      ("eye_counts", "eye_sum", "inclusive_exceedances", "inclusive_tail",
                       "verdict", "elapsed_seconds")}))


if __name__ == "__main__":
    main()
