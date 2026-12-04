"""Generate paired compositional and reused whole-row code controls."""

import itertools
import random
from collections import Counter
from dataclasses import replace

from screen import HOLD, PANELS, TRAIN, eligible, group_data, has_double

CASES = 24


def random_groups(rng):
    # The first and second glyph alphabets are disjoint, including across roles.
    labels = rng.sample(range(83), 24)
    pairs = list(zip(labels[:12], labels[12:]))
    fillers = sorted(set(range(83)) - set(labels))
    return pairs[:8], pairs[8:], (fillers[::2], fillers[1::2])


def scheduled_tokens(points, rng):
    scheduled = {}
    for split in (TRAIN, HOLD):
        index = 0
        for panel in split:
            panel_points = list(points[panel])
            rng.shuffle(panel_points)
            for point in panel_points:
                scheduled[panel, point.row.number] = (index % 4, (index // 4) % 2)
                index += 1
    return scheduled


def build_packets(shape, masks, seed):
    rng = random.Random(seed)
    points = eligible(shape, masks)
    stems, endings, fill = random_groups(rng)
    token_schedule = scheduled_tokens(points, rng)
    active = {panel: {point.row.number for point in points[panel]} for panel in PANELS}
    whole_codes = {}
    alternative_heads = {}
    for panel in HOLD:
        ordered = [row for owner, row in token_schedule if owner == panel]
        for first in range(0, len(ordered), 4):
            chunk = ordered[first:first + 4]
            shift = rng.randrange(1, len(chunk)) if len(chunk) > 1 else 0
            for here, other in zip(chunk, chunk[shift:] + chunk[:shift]):
                affix, family = token_schedule[panel, other]
                alternative_heads[panel, here] = stems[affix + 4 * family]

    positive, negative = {panel: [] for panel in PANELS}, {panel: [] for panel in PANELS}
    for panel, rows in shape.items():
        for row in rows:
            width = len(row.cells)
            site = (panel, row.number)
            if site in token_schedule:
                affix, family = token_schedule[site]
                token = (width, affix, family)
                if token not in whole_codes:
                    whole_codes[token] = (
                        stems[affix + 4 * family]
                        + tuple(rng.choice(fill[i % 2]) for i in range(width - 4))
                        + endings[affix]
                    )
                whole = whole_codes[token]
                composed = alternative_heads.get(site, whole[:2]) + whole[2:]
            else:
                whole = tuple(rng.choice(fill[(row.start + i) % 2]) for i in range(width))
                composed = whole
            negative[panel].append(replace(row, cells=whole))
            positive[panel].append(replace(row, cells=composed))
        pos_values = [value for row in positive[panel] for value in row.cells]
        neg_values = [value for row in negative[panel] for value in row.cells]
        assert Counter(pos_values) == Counter(neg_values)
        assert not has_double(pos_values) and not has_double(neg_values)
    pos_points, neg_points = eligible(positive, masks), eligible(negative, masks)
    pos_groups, neg_groups = group_data(pos_points), group_data(neg_points)
    for panel in PANELS:
        for index in (0, 1):
            assert Counter(pair[index] for pair in pos_groups[panel]) == Counter(
                pair[index] for pair in neg_groups[panel]
            )
    assert all(pos_groups[panel] == neg_groups[panel] for panel in TRAIN)
    code_counts = Counter(
        (len(rows[number].cells), *token_schedule[panel, number])
        for panel, rows in negative.items()
        for number in active[panel]
    )
    reused_types = sum(count > 1 for count in code_counts.values())
    return positive, negative, {
        "active_tokens": len(token_schedule),
        "different_fixed_words": len(whole_codes),
        "reused_fixed_words": reused_types,
        "type_frequencies": sorted(code_counts.values(), reverse=True),
        "head_recombinations": sum(
            pos[0] != neg[0]
            for panel in HOLD
            for pos, neg in zip(pos_groups[panel], neg_groups[panel])
        ),
    }


def compile_atomic(panels):
    """Compile the exact full packet as an atomic dictionary and type stream."""
    dictionary = sorted({row.cells for rows in panels.values() for row in rows})
    types_by_word = {word: i for i, word in enumerate(dictionary)}
    tokens = {
        panel: [types_by_word[row.cells] for row in rows]
        for panel, rows in panels.items()
    }
    emitted = {
        panel: [replace(row, cells=dictionary[token]) for row, token in zip(rows, tokens[panel])]
        for panel, rows in panels.items()
    }
    assert emitted == panels
    histogram = Counter(itertools.chain.from_iterable(tokens.values()))
    return emitted, len(dictionary), sum(count > 1 for count in histogram.values())
