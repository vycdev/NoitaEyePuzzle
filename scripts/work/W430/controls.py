"""Build independently charted native row weaves, paired with exact negatives."""

import random
from functools import lru_cache
from itertools import combinations

from crib import SEED_WIDTH, check_pair, known_types, setting_name, slots
from layout import anchor, chartless_row_render, physical_visits, placement

PALETTE = tuple(glyph for glyph in range(83) if glyph != 66)


def allowed_weave(variants, swap, rng):
    """Find a source-only path of row-pair widths with no forced double."""
    rail_variants = tuple(tracks[::-1] if swap else tracks for tracks in variants)
    limits = tuple(map(len, rail_variants[0]))
    widths = list(range(1, 23))
    rng.shuffle(widths)

    @lru_cache(None)
    def search(consumed, previous):
        if consumed == limits:
            return ()
        for width in widths:
            counts = list(consumed)
            last = previous
            legal = True
            for col in range(width):
                rail = col % 2
                i = counts[rail]
                tokens = tuple(seq[rail][i] if i < limits[rail] else None for seq in rail_variants)
                if any(token is not None and token == old for token, old in zip(tokens, last)):
                    legal = False
                    break
                counts[rail] = min(i + 1, limits[rail])
                last = tokens
            if not legal or tuple(counts) == consumed:
                continue
            rest = search(tuple(counts), last)
            if rest is not None:
                return (width, *rest)
        return None

    path = search((0, 0), (None,) * len(variants))
    if path is None:
        return None
    return path


def frame_widths(widths, mode, rng):
    trailer = (rng.choice((9, 10)),)
    if mode == "first":
        return (widths[0] + 2, *widths[1:], *trailer)
    assert mode == "24+"
    return (16, 16, *widths, *trailer)


def place_source(widths, setting, tracks, chart):
    _, frame, swap = setting
    visits = physical_visits(chartless_row_render(widths, [0] * sum(widths)))
    declared = anchor(visits, frame)
    assert declared == (0 if frame == "first" else 2)
    spans = placement(visits, declared, swap, tuple(map(len, tracks)))
    assert spans is not None
    values = [None] * len(visits)
    values[1] = 66
    for visits, types in zip(spans, tracks):
        for visit, token in zip(visits, types):
            values[visit.raw] = chart[token]
    return values


def fill_matched_background(variants, rng):
    for i, glyphs in enumerate(zip(*variants)):
        if glyphs[0] is not None:
            assert all(value is not None for value in glyphs)
            continue
        assert all(value is None for value in glyphs)
        avoid = {values[j] for values in variants for j in (i - 1, i + 1) if 0 <= j < len(values)}
        glyph = rng.choice([glyph for glyph in PALETTE if glyph not in avoid])
        for values in variants:
            values[i] = glyph
    assert all(all(a != b for a, b in zip(values, values[1:])) for values in variants)


def make_planted(seed, setting, source, kind):
    rng = random.Random(seed)
    _, frame, swap = setting
    types = sorted(set(source[0] + source[1]))
    chart = dict(zip(types, rng.sample(PALETTE, len(types))))
    negative, negative_chart = source, chart
    if kind == "switched chart":
        unused = [glyph for glyph in PALETTE if glyph not in chart.values()]
        negative_chart = dict(zip(types, rng.sample(unused, len(types))))
        target_widths = allowed_weave((source,), swap, rng)
    else:
        recurring = known_types(source).intersection(source[0][SEED_WIDTH:] + source[1][SEED_WIDTH:])
        swaps = list(combinations(sorted(recurring), 2))
        rng.shuffle(swaps)
        for a, b in swaps:
            change = {a: b, b: a}
            negative = tuple(line[:SEED_WIDTH] + tuple(change.get(token, token) for token in line[SEED_WIDTH:])
                             for line in source)
            target_widths = allowed_weave((source, negative), swap, rng)
            if target_widths is not None:
                break
        else:
            raise RuntimeError("no legal crossed-tail control on the native synthetic weave")
    training_widths = allowed_weave((source,), swap, rng)
    assert training_widths is not None and target_widths is not None
    training_widths = frame_widths(training_widths, frame, rng)
    target_widths = frame_widths(target_widths, frame, rng)
    train_values = place_source(training_widths, setting, source, chart)
    true_values = place_source(target_widths, setting, source, chart)
    wrong_values = place_source(target_widths, setting, negative, negative_chart)
    fill_matched_background((train_values,), rng)
    fill_matched_background((true_values, wrong_values), rng)
    rendered = []
    for widths, values, panel in ((training_widths, train_values, "east1"),
                                  (target_widths, true_values, "west1"),
                                  (target_widths, wrong_values, "west1")):
        visits = physical_visits(chartless_row_render(widths, values))
        assert tuple(visit.glyph for visit in visits) == tuple(values)
        tracks = placement(visits, anchor(visits, frame), swap, tuple(map(len, source)))
        rendered.append(slots(tracks, source, panel))
    train, correct, wrong = rendered
    positive = check_pair(train, correct, replay=True)
    negative = check_pair(train, wrong, replay=True)
    return {
        "seed": seed,
        "setting": setting_name(setting),
        "wrong_kind": kind,
        "training_widths": training_widths,
        "target_widths": target_widths,
        "physical_cells_checked": len(train_values) + len(true_values) + len(wrong_values),
        "positive": {"pass": positive[0], "stage": positive[1], "seed_forecasts": positive[3],
                     "suffix_forecasts": positive[4]},
        "wrong": {"pass": negative[0], "stage": negative[1], "seed_forecasts": negative[3],
                  "suffix_forecasts": negative[4]},
    }
