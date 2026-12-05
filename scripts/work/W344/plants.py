"""Paired source-switch and stationary-source registered-window controls."""

import random
import time
from collections import Counter

from screen import EAST, NAMES, PREFIX, Passage, build_components, run_menu, write_result


PAIR_WIDTH = 28
PAIR_COUNT = 12
BODY_LENGTH = PAIR_WIDTH * PAIR_COUNT - 1
CUTS = tuple(PAIR_WIDTH * row - 1 for row in range(1, PAIR_COUNT))


def fill(rng, fixed):
    """Uniform single-cell choices subject to the preceding and next pinned cells."""
    tape = list(fixed)
    for i, current in enumerate(tape):
        if current is None:
            banned = {tape[i - 1] if i else None, tape[i + 1] if i + 1 < len(tape) else None}
            tape[i] = rng.choice([glyph for glyph in range(83) if glyph not in banned])
    assert all(a != b for a, b in zip(tape, tape[1:]))
    return tape


def repeated_window(rng, width, repeats):
    distinct = rng.sample(range(83), width - repeats)
    return distinct + distinct[:repeats]


def make_sources(rng, starts, width, repeats, opening):
    sources = []
    for _ in range(2):
        fixed = list(opening) + [None] * (BODY_LENGTH - PREFIX)
        for start, count in zip(starts, repeats):
            fixed[start:start + width] = repeated_window(rng, width, count)
        sources.append(fill(rng, fixed))
    return sources


def donor_inventory(rng, focal, first_sign):
    inventory = []
    counts = Counter()
    for sign in (first_sign, -first_sign):
        group = [p for p in NAMES if p != focal and EAST[p] == sign]
        rng.shuffle(group)
        selected = group[:4]
        if len(selected) == 3:
            selected.append(rng.choice(selected))
            rng.shuffle(selected)
        for panel in selected:
            start = CUTS[1 + counts[panel]]
            counts[panel] += 1
            inventory.append((panel, start))
    return inventory


def assemble(rng, focal, latent, starts, width, opening, charts, inventory):
    tapes = {p: list(opening) + [None] * (BODY_LENGTH - PREFIX) for p in NAMES if p != focal}
    tapes[focal] = [charts[focal][symbol] for symbol in latent]
    passages = []
    for i, (start, (donor, other)) in enumerate(zip(starts, inventory)):
        fragment = latent[start:start + width]
        tapes[donor][other:other + width] = [charts[donor][symbol] for symbol in fragment]
        passages.append(Passage(f"S{i + 1:02}", focal, start, donor, other, width))
    return {p: fill(rng, tapes[p]) for p in NAMES}, passages


def make_case(index):
    rng = random.Random(34424000 + index)
    focal = NAMES[index % len(NAMES)]
    first_sign = 1 if index % 2 == 0 else -1
    pair = 5 + index % 3
    truth = CUTS[pair - 1]
    starts = CUTS[pair - 5:pair + 3]
    assert len(starts) == 8 and starts[4] == truth
    width = 25 + index % 3
    repeats = [rng.randrange(3, 8) for _ in starts]
    opening = fill(rng, [None] * PREFIX)
    charts = {p: rng.sample(range(83), 83) for p in NAMES}
    focal_inverse = {value: label for label, value in enumerate(charts[focal])}
    source_a, source_b = make_sources(rng, starts, width, repeats,
                                      [focal_inverse[value] for value in opening])
    if source_a[truth - 1] == source_b[truth]:
        # This position is in the one-cell or wider gap between the registered windows.
        banned = {source_a[truth - 2], source_a[truth], source_b[truth]}
        source_a[truth - 1] = rng.choice([glyph for glyph in range(83) if glyph not in banned])
    switched = source_a[:truth] + source_b[truth:]
    same = donor_inventory(rng, focal, first_sign)
    shuffled = rng.sample(same, len(same))
    pos = assemble(rng, focal, switched, starts, width, opening, charts, same)
    neg = assemble(rng, focal, source_a, starts, width, opening, charts, shuffled)
    return focal, truth, pos, neg


def calibration():
    start = time.perf_counter()
    cuts = {p: CUTS for p in NAMES}
    records = []
    for index in range(24):
        focal, truth, pos, neg = make_case(index)
        comparisons = []
        for values, passages in (pos, neg):
            components, arrows = build_components(values, passages)
            score, panel, cut, detail = run_menu(components, cuts, detailed=True)
            comparisons.append({
                "score": str(score), "selected_panel": panel, "selected_cut": cut,
                "focal_training_cut": detail[focal]["training_cut"], "focal_status": detail[focal]["why"],
                "registered_windows": [[p.start, p.right, p.other, p.length, len(arrows[p.name])]
                                       for p in passages],
            })
        correct = (comparisons[0]["selected_panel"] == focal
                   and abs(CUTS.index(comparisons[0]["selected_cut"]) - CUTS.index(truth)) <= 1)
        records.append({"case": index, "panel": focal, "cut": truth, "correct": correct,
                        "positive": comparisons[0], "no_switch": comparisons[1]})
    positives = sum(r["correct"] for r in records)
    negatives = sum(r["no_switch"]["selected_panel"] is not None for r in records)
    print("qualified controls", positives, "/ 24 positive,", negatives, "/ 24 no switch")
    write_result("calibration", {"correct": positives, "false_switch": negatives,
                                 "qualified": positives >= 18 and negatives <= 2,
                                 "cases": records}, start)
