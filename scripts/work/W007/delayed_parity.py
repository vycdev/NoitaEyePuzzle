"""Exhaust the W007 delayed parity-marker predicate on plants, Eyes and nulls."""

import csv
import json
import random
from collections import Counter
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "data/derived/trigrams.csv"
OUTPUT = ROOT / "results/work/W007/parity_screen.json"
ORDER = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
CSV_ORDER = tuple(
    ("east" if name[0] == "E" else "west") + name[1] for name in ORDER
)
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
LABEL_COUNT = 83
RESET_COUNT = 1 << (len(ORDER) - 1)
SHARED_LIMIT = 11
PLANT_STARTS = (0, 1, 1, 0, 1, 0, 1, 0, 1)
PLANT_MARKER = 82
NULL_SEED = 7007003
NULL_COUNT = 199
MAX_SHUFFLES = 100_000


def no_doubles(body):
    return all(first != second for first, second in zip(body, body[1:]))


def labels_in(bodies):
    return sorted({glyph for body in bodies for glyph in body})


def validate_bodies(bodies):
    assert tuple(map(len, bodies)) == LENGTHS
    assert len(labels_in(bodies)) == LABEL_COUNT
    assert all(map(no_doubles, bodies))


def read_eye_bodies():
    panels = {name: [] for name in CSV_ORDER}
    with INPUT.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            panel = panels[row["message"]]
            assert int(row["index"]) == len(panel)
            value = int(row["value"])
            assert 0 <= value < 125
            panel.append(value)
    assert all(panel[1] == 66 for panel in panels.values())
    bodies = tuple(tuple(panels[name][1:]) for name in CSV_ORDER)
    validate_bodies(bodies)
    return bodies


def phase_masks(body, marker):
    """Track phase for a phase-zero start and collect one bit per label."""
    masks = [0, 0]
    phase = 0
    for cell, glyph in enumerate(body):
        if cell >= 2 and body[cell - 2] == marker:
            phase ^= 1
        masks[phase] |= 1 << glyph
        phase ^= 1
    return tuple(masks)


def exhaustive_scores(bodies):
    """Return one score per marker and reset bitmask, in ascending order."""
    grid = {}
    for marker in labels_in(bodies):
        assignments = [phase_masks(bodies[0], marker)]
        for body in bodies[1:]:
            even, odd = phase_masks(body, marker)
            # The next reset bit doubles the list, retaining the lower bits.
            assignments = [
                (left | even, right | odd) for left, right in assignments
            ] + [
                (left | odd, right | even) for left, right in assignments
            ]
        grid[marker] = [bin(left & right).count("1") for left, right in assignments]
        assert len(grid[marker]) == RESET_COUNT
    return grid


def resets_for(assignment):
    return (0,) + tuple((assignment >> bit) & 1 for bit in range(len(ORDER) - 1))


def reference_phases(body, marker, delay=2):
    due = [cell + delay for cell, glyph in enumerate(body) if glyph == marker]
    return [(cell + sum(event <= cell for event in due)) % 2 for cell in range(len(body))]


def reference_sets(body, marker, delay=2):
    sides = (set(), set())
    for phase, glyph in zip(reference_phases(body, marker, delay), body):
        sides[phase].add(glyph)
    return sides


def reference_shared(body_sets, starts):
    even = set().union(*(sides[start] for sides, start in zip(body_sets, starts)))
    odd = set().union(*(sides[1 - start] for sides, start in zip(body_sets, starts)))
    return even & odd


def verify_grid(bodies, grid):
    """Independently replay all settings with prefix event counts and sets."""
    assert list(grid) == labels_in(bodies)
    for marker, scores in grid.items():
        body_sets = [reference_sets(body, marker) for body in bodies]
        for assignment in range(RESET_COUNT):
            expected = len(reference_shared(body_sets, resets_for(assignment)))
            assert scores[assignment] == expected, (marker, assignment, expected)
    return len(grid) * RESET_COUNT


def plant_bodies(seed, delayed):
    rng = random.Random(seed)
    pools = [tuple(range(phase * 36, (phase + 1) * 36)) + tuple(range(72, 82))
             for phase in (0, 1)]
    bodies = []
    for index, (length, start) in enumerate(zip(LENGTHS, PLANT_STARTS)):
        emit_marker = {length - 1}
        if delayed:
            emit_marker = {index % 2, 7 + index, 9 + index, length - 1 - index % 2}
        scheduled = set()
        body = []
        phase = start
        previous = None
        for cell in range(length):
            if cell in scheduled:
                phase = 1 - phase
            if cell in emit_marker:
                glyph = PLANT_MARKER
                if delayed:
                    scheduled.add(cell + 2)
            else:
                glyph = rng.choice([candidate for candidate in pools[phase]
                                    if candidate != previous])
            body.append(glyph)
            previous = glyph
            phase = 1 - phase
        bodies.append(tuple(body))
    return tuple(bodies)


def minimum(grid):
    return min(map(min, grid.values()))


def validate_controls():
    witness = (82, 5, 82, 6, 82)
    assert reference_phases(witness, PLANT_MARKER) == [0, 1, 1, 0, 0]
    assert phase_masks(witness, PLANT_MARKER) == ((1 << 82) | (1 << 6), (1 << 82) | (1 << 5))

    controls = {}
    for name, seed, delayed in (
        ("delayed_marker", 7007001, True),
        ("fixed_parity", 7007002, False),
    ):
        bodies = plant_bodies(seed, delayed)
        validate_bodies(bodies)
        grid = exhaustive_scores(bodies)
        checked = verify_grid(bodies, grid)
        sets_at_marker = [reference_sets(body, PLANT_MARKER) for body in bodies]
        shared = sorted(reference_shared(sets_at_marker, PLANT_STARTS))
        assert shared == list(range(72, 83))
        best = minimum(grid)
        assert best <= SHARED_LIMIT
        control = {
            "seed": seed,
            "marker": PLANT_MARKER,
            "starts": PLANT_STARTS,
            "supplied_shared_labels": shared,
            "minimum": best,
            "settings_independently_checked": checked,
        }
        if delayed:
            wrong_delays = {}
            for delay in (1, 3):
                wrong_sets = [reference_sets(body, PLANT_MARKER, delay) for body in bodies]
                score = len(reference_shared(wrong_sets, PLANT_STARTS))
                assert score > SHARED_LIMIT
                wrong_delays[delay] = score
            control["wrong_delay_supplied_scores"] = wrong_delays
        controls[name] = control
    return controls


def shuffled_body(body, rng):
    proposal = list(body)
    for attempts in range(1, MAX_SHUFFLES + 1):
        rng.shuffle(proposal)
        if no_doubles(proposal):
            assert Counter(proposal) == Counter(body)
            return proposal, attempts
    return None, MAX_SHUFFLES


def null_screen(bodies):
    rng = random.Random(NULL_SEED)
    minima = []
    attempts_by_body = [0] * len(bodies)
    maximum_attempts = 0
    for replicate in range(NULL_COUNT):
        shuffled = []
        for index, body in enumerate(bodies):
            proposal, attempts = shuffled_body(body, rng)
            attempts_by_body[index] += attempts
            maximum_attempts = max(maximum_attempts, attempts)
            if proposal is None:
                return minima, attempts_by_body, maximum_attempts, (replicate, ORDER[index])
            shuffled.append(proposal)
        minima.append(minimum(exhaustive_scores(shuffled)))
    return minima, attempts_by_body, maximum_attempts, None


def summarize_eye(bodies, grid, checked):
    best = minimum(grid)
    winners = []
    for marker, scores in grid.items():
        if min(scores) != best:
            continue
        body_sets = [reference_sets(body, marker) for body in bodies]
        for assignment, score in enumerate(scores):
            if score == best:
                starts = resets_for(assignment)
                shared = sorted(reference_shared(body_sets, starts))
                assert len(shared) == best
                winners.append({
                    "marker": marker,
                    "reset_bitmask": assignment,
                    "starts": starts,
                    "shared_labels": shared,
                })
    return {
        "minimum": best,
        "settings_independently_checked": checked,
        "settings_at_most_11": sum(score <= SHARED_LIMIT for scores in grid.values()
                                  for score in scores),
        "setting_score_histogram": dict(sorted(Counter(
            score for scores in grid.values() for score in scores
        ).items())),
        "marker_minima": {marker: min(scores) for marker, scores in grid.items()},
        "minimizers": winners,
    }


def main():
    started = perf_counter()
    controls = validate_controls()
    controls_seconds = perf_counter() - started

    eye_started = perf_counter()
    bodies = read_eye_bodies()
    grid = exhaustive_scores(bodies)
    checked = verify_grid(bodies, grid)
    eye = summarize_eye(bodies, grid, checked)
    eye_seconds = perf_counter() - eye_started

    null_started = perf_counter()
    minima, attempts, max_attempts, capped_at = null_screen(bodies)
    null_seconds = perf_counter() - null_started
    better_or_equal = sum(score <= eye["minimum"] for score in minima)
    tail = (better_or_equal + 1) / (NULL_COUNT + 1) if capped_at is None else None
    if eye["minimum"] > SHARED_LIMIT:
        verdict = "NOTHING"
    elif tail is not None and tail <= 0.05:
        verdict = "SIGNAL"
    else:
        verdict = "UNCLEAR"

    report = {
        "verdict": verdict,
        "input": str(INPUT.relative_to(ROOT)),
        "body_order": ORDER,
        "body_lengths": LENGTHS,
        "body_label_count": LABEL_COUNT,
        "shared_limit": SHARED_LIMIT,
        "settings_per_packet": LABEL_COUNT * RESET_COUNT,
        "controls": controls,
        "eye": eye,
        "null": {
            "seed": NULL_SEED,
            "expected_replicates": NULL_COUNT,
            "minima": minima,
            "minimum_histogram": dict(sorted(Counter(minima).items())),
            "shuffle_proposals_by_body": dict(zip(ORDER, attempts)),
            "max_proposals_for_one_body": max_attempts,
            "capped_at": capped_at,
            "beat_or_tie": better_or_equal,
            "monte_carlo_tail": tail,
        },
        "runtime_seconds": {
            "controls": round(controls_seconds, 6),
            "eye": round(eye_seconds, 6),
            "null": round(null_seconds, 6),
            "total": round(perf_counter() - started, 6),
        },
    }
    OUTPUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"{verdict}: Eye minimum {eye['minimum']}; {len(eye['minimizers'])} minimizers; "
          f"null beats/ties {better_or_equal}/{len(minima)}; Monte Carlo tail {tail}")


if __name__ == "__main__":
    main()
