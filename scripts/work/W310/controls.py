"""Calibrate the fixed selector against paired and independently placed tails."""

from collections import Counter
from itertools import combinations
import random

from scan import GAPS, NAMES, Run


RUN_LENGTHS = (18, 21, 20, 19, 22, 17)
HELD_PLANTS = (3, 5)


def disjoint(a, b, width):
    row_a, at_a = a
    row_b, at_b = b
    return row_a != row_b or abs(at_a - at_b) >= width


def place_pair(rng, used_rows, width, gap):
    row = rng.choice([r for r in range(len(RUN_LENGTHS)) if r not in used_rows])
    start = rng.randrange(RUN_LENGTHS[row] - 2 * width - gap + 1)
    used_rows.add(row)
    return (row, start), (row, start + width + gap)


def variable_gaps(rng, count):
    return rng.sample(GAPS, 2) + [rng.choice(GAPS) for _ in range(count - 2)]


def as_runs(grid):
    runs = []
    for panel, rows in enumerate(grid):
        start = 24
        for row, word in enumerate(rows):
            runs.append(Run(panel, row, start, tuple(word)))
            start += len(word) + 1
    return runs


def role_locations(runs, width, pair):
    positions = {key: Counter() for key in pair}
    for panel, _, _, word in runs:
        assert all(left != right for left, right in zip(word, word[1:]))
        for at in range(len(word) - width + 1):
            marker = word[at:at + width]
            if marker in positions:
                positions[marker][panel] += 1
    return [dict(positions[key]) for key in pair]


def unlinked_tails(heads, width):
    starts = [(row, at) for row, n in enumerate(RUN_LENGTHS) for at in range(n - width + 1)
              if all(disjoint((row, at), head, width) for head in heads)]
    # Width-one tails share their only symbol. Consecutive starts would create a double.
    return [(left, right) for left, right in combinations(starts, 2) if disjoint(left, right, 2)]


def hit_gaps(heads, tails, width):
    return {right - left - width for head_row, left in heads for tail_row, right in tails
            if head_row == tail_row and right - left - width in GAPS}


def exact_false_rate(heads, pools, width):
    """Count both-tail assignments conditional on each held panel's two heads."""
    profiles = [Counter(sum(1 << gap for gap in hit_gaps(heads[panel], tails, width))
                        for tails in pools[panel]) for panel in HELD_PLANTS]
    calls = sum(n * m for mask_a, n in profiles[0].items() for mask_b, m in profiles[1].items()
                if mask_a and mask_b and (mask_a | mask_b) & ((mask_a | mask_b) - 1))
    return calls, len(pools[HELD_PLANTS[0]]) * len(pools[HELD_PLANTS[1]])


def fixture(index, width):
    seed = f"W310|control|{index}"
    rng = random.Random(seed)
    labels = rng.sample(range(75, 83), 8)
    background = []
    for _ in NAMES:
        rows = []
        for length in RUN_LENGTHS:
            row = [rng.randrange(75)]
            for _ in range(1, length):
                draw = rng.randrange(74)
                row.append(draw + (draw >= row[-1]))
            rows.append(row)
        background.append(rows)
    target = tuple(labels[:width]), tuple(labels[2:2 + width])
    decoy = tuple(labels[4:4 + width]), tuple(labels[6:6 + width])
    training = (0, 1, 2, 4, 6)
    linked = {panel: [] for panel in range(len(NAMES))}
    used = {panel: set() for panel in range(len(NAMES))}
    for panel, gap in zip(training, variable_gaps(rng, len(training))):
        linked[panel].append((target, *place_pair(rng, used[panel], width, gap)))
    for panel, gap in zip(training[:3], variable_gaps(rng, 3)):
        linked[panel].append((decoy, *place_pair(rng, used[panel], width, gap)))
    for i, gap in enumerate(variable_gaps(rng, 4)):
        panel = HELD_PLANTS[i % 2]
        linked[panel].append((target, *place_pair(rng, used[panel], width, gap)))

    heads = {panel: [left for _, left, _ in linked[panel]] for panel in HELD_PLANTS}
    pools = {panel: unlinked_tails(heads[panel], width) for panel in HELD_PLANTS}
    unlinked = {panel: rng.choice(pools[panel]) for panel in HELD_PLANTS}
    positive = [[row.copy() for row in rows] for rows in background]
    negative = [[row.copy() for row in rows] for rows in background]
    for panel, placements in linked.items():
        for j, ((head, tail), (row_h, at_h), (row_t, at_t)) in enumerate(placements):
            positive[panel][row_h][at_h:at_h + width] = head
            positive[panel][row_t][at_t:at_t + width] = tail
            negative[panel][row_h][at_h:at_h + width] = head
            new_row, new_at = unlinked[panel][j] if panel in unlinked else (row_t, at_t)
            negative[panel][new_row][new_at:new_at + width] = tail
    pos_runs, neg_runs = as_runs(positive), as_runs(negative)
    expected = {**dict.fromkeys(training, 1), **dict.fromkeys(HELD_PLANTS, 2)}
    for runs in (pos_runs, neg_runs):
        assert role_locations(runs, width, target) == [expected, expected]
        assert role_locations(runs, width, decoy) == [dict.fromkeys(training[:3], 1)] * 2
    actual_gaps = [hit_gaps(heads[panel], unlinked[panel], width) for panel in HELD_PLANTS]
    negative_call = all(actual_gaps) and len(set.union(*actual_gaps)) >= 2
    return pos_runs, neg_runs, target, decoy, negative_call, exact_false_rate(heads, pools, width)
