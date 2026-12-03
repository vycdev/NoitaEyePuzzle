"""Separate finite alias demands from unrepairable same-glyph conflicts."""

import random
from collections import Counter
from itertools import combinations, product
from time import perf_counter

from scripts.work.W143 import fork_sweep as sweep, replay, root_split, screen, subject_envelope


SEED = 202612031437
TINY_CASES = 160
OUTPUT = screen.RESULTS / "minimum_aliases.json"


def minimum_cap(clauses):
    observed = {}
    sizes = Counter()
    for glyph, letter in clauses:
        if glyph not in observed:
            observed[glyph] = letter
            sizes[letter] += 1
        elif observed[glyph] != letter:
            return None
    return max(sizes.values(), default=0)


def exhaustive_caps(clauses):
    viable = [
        cap for cap in range(len({glyph for glyph, _ in clauses}) + 1)
        if replay.consistent(clauses, cap)
    ]
    return min(viable, default=None)


def correct_predictions(train, confirmer):
    dictionary = dict(train)
    predictions = {letter for glyph, letter in confirmer if dictionary.get(glyph) == letter}
    return len(predictions)


def eligible_pair(train, pair):
    first, second = pair
    return tuple(glyph for glyph, _ in first) != tuple(glyph for glyph, _ in second) and all(
        correct_predictions(train, cells) >= screen.MIN_PREDICTED for cells in pair
    )


def positions(bodies, indices, start, word):
    return [(glyph, letter) for i in indices for glyph, letter in
            zip(bodies[i][start : start + len(word)], word)]


def chart_sets(bodies, start, subject, mode, extract):
    initial = screen.TRAIN if mode == "pooled" else root_split.LOWER_TRAIN
    primary = extract(bodies, initial, start, subject)
    secondary = [] if mode == "pooled" else extract(bodies, root_split.UPPER, start, subject)
    return primary, secondary


def physical_positions(bodies, indices, start, word):
    return [cell for i in indices for cell in replay.clauses(bodies[i], start, word)]


def aggregate(lower, upper):
    return max(lower, upper) if lower is not None and upper is not None else None


def analyze(bodies, physical, start, subject, mode, confirmer=None):
    train, upper = chart_sets(bodies, start, subject, mode, positions)
    audit_train, audit_upper = chart_sets(physical, start, subject, mode, physical_positions)
    assert train == audit_train and upper == audit_upper
    upper_cap = minimum_cap(upper)
    assert upper_cap == exhaustive_caps(audit_upper)
    train_cap = minimum_cap(train)
    assert train_cap == exhaustive_caps(audit_train)
    placements = []
    for first, second in combinations(screen.TEST, 2):
        selected = (first, second)
        head = positions(bodies, selected, start, subject)
        physical_head = physical_positions(physical, selected, start, subject)
        assert head == physical_head
        tail, physical_tail = [], []
        if confirmer is not None:
            for index in selected:
                tail.append(positions(bodies, (index,), start + sweep.SEPARATION, confirmer))
                physical_tail.append(physical_positions(physical, (index,), start + sweep.SEPARATION, confirmer))
            assert tail == physical_tail
        joined = train + head + [cell for window in tail for cell in window]
        replayed = audit_train + physical_head + [cell for window in physical_tail for cell in window]
        threshold = aggregate(minimum_cap(joined), upper_cap)
        assert threshold == aggregate(exhaustive_caps(replayed), exhaustive_caps(audit_upper))
        predictive = False
        if confirmer is not None and threshold is not None:
            predictive = eligible_pair(train, tail)
            physical_prediction_sets = [
                {letter for glyph, letter in cells if any(
                    given == glyph and expected == letter for given, expected in audit_train)}
                for cells in physical_tail
            ]
            separate = any(a[0] != b[0] for a, b in zip(*physical_tail))
            assert predictive == (separate and all(len(letters) >= screen.MIN_PREDICTED
                                                    for letters in physical_prediction_sets))
        placements.append({
            "panels": [screen.PANELS[i] for i in selected],
            "necessary_cap": threshold,
            "structural_prediction": predictive,
        })
    return {
        "subject": subject,
        "start": start,
        "confirmer": confirmer,
        "training_cap": aggregate(train_cap, upper_cap),
        "heldout_pairs": placements,
    }


def controls():
    for needed in (4, 7):
        planted = [(glyph, "A") for glyph in range(needed)] + [(7, "B"), (8, "C")]
        assert minimum_cap(planted) == exhaustive_caps(planted) == needed
        bad = planted + [(0, "C")]
        assert minimum_cap(bad) is None and exhaustive_caps(bad) is None

    three_letters = [(0, "A"), (1, "B"), (2, "C")]
    assert correct_predictions(three_letters, three_letters) == 3
    assert minimum_cap(three_letters * 2) == 1
    assert not eligible_pair(three_letters, (three_letters, three_letters))
    repeated = [(0, "A"), (1, "B")] * 2
    altered_repeat = [(1, "B"), (0, "A")] * 2
    assert correct_predictions(three_letters, repeated) == correct_predictions(three_letters, altered_repeat) == 2
    assert minimum_cap(three_letters + repeated + altered_repeat) == 1
    assert not eligible_pair(three_letters, (repeated, altered_repeat))

    rng = random.Random(SEED)
    for _ in range(TINY_CASES):
        rows = [(rng.randrange(5), rng.choice("ABC")) for _ in range(rng.randrange(1, 10))]
        labels = sorted({glyph for glyph, _ in rows})
        lower_bound = None
        for assignment in product("ABC", repeat=len(labels)):
            chart = dict(zip(labels, assignment))
            if all(chart[glyph] == letter for glyph, letter in rows):
                candidate = max(Counter(assignment).values())
                lower_bound = min(lower_bound, candidate) if lower_bound is not None else candidate
        assert minimum_cap(rows) == exhaustive_caps(rows) == lower_bound


def summarize(results):
    pairs = [row for item in results for row in item["heldout_pairs"]]
    compatible = [row["necessary_cap"] for row in pairs if row["necessary_cap"] is not None]
    predicted = [row["necessary_cap"] for row in pairs if row["structural_prediction"]]
    return {
        "tested_pair_unions": len(pairs),
        "unbounded_function_conflicts": len(pairs) - len(compatible),
        "compatible_caps": dict(sorted(Counter(compatible).items())),
        "predictive_caps": dict(sorted(Counter(predicted).items())),
    }


def main():
    clock = perf_counter()
    controls()
    bodies = screen.eye_bodies()
    physical = replay.physical_eye()
    assert physical == bodies
    heads, joint = {}, {}
    for mode in subject_envelope.MODES:
        heads[mode] = [
            analyze(bodies, physical, start, subject, mode)
            for start in subject_envelope.STARTS for subject in subject_envelope.SUBJECTS
        ]
        joint[mode] = [
            analyze(bodies, physical, start, subject, mode, confirmer)
            for start in sweep.STARTS for subject, confirmer in screen.PAIRS
        ]
    results = {name: {mode: summarize(rows) for mode, rows in menu.items()}
               for name, menu in (("subject_only", heads), ("complete_pair", joint))}
    report = {
        "seed": SEED, "tiny_controls": TINY_CASES, "summary": results,
        "subject_only": heads, "complete_pair": joint, "seconds": perf_counter() - clock,
    }
    screen.write_json(OUTPUT, report)
    print(results, f"in {report['seconds']:.3f} s")


if __name__ == "__main__":
    main()
