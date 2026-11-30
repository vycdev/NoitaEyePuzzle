"""Hand examples and a Cartesian reference counter for the return test."""

from fractions import Fraction
from random import Random

from sr2120_model import branch_maps
from sr2120_score import AGE_BIN, AGE_MAX_SHIFT, CHANNELS, DEPTHS, HORIZONS, WEIGHTS, measure, view


def recount(bodies, layout):
    expected_views = {}
    n = layout["n"]
    excluded = {(body, t + k) for i, s, j, u, widths in layout["windows"]
                for body, t in ((i, s), (j, u)) for k in range(widths)}
    for horizon in HORIZONS:
        group_counts = {group: [[0, 0, Fraction(0)] for _ in CHANNELS]
                        for group in ("all", *DEPTHS)}
        for i, j, fork, _ in layout["opening_pairs"]:
            rows = [[(t, glyph) for t, glyph in enumerate(bodies[body])
                     if t > fork and (horizon is None or t <= fork + horizon)
                     and (body, t) not in excluded and glyph not in bodies[i][:fork]]
                    for body in (i, j)]
            opportunities = len(rows[0]) * len(rows[1])
            if not opportunities:
                continue
            total_matches = 0
            channels = [[0, 0] for _ in CHANNELS]
            for (t, a) in rows[0]:
                for (u, b) in rows[1]:
                    total_matches += a == b
                    gap = abs(t - u)
                    if gap == n:
                        channel = 2
                    else:
                        if not 0 < gap < n:
                            continue
                        distance = min(gap, n - gap)
                        if distance > 2:
                            continue
                        channel = distance - 1
                    age = (t - fork - 1) + (u - fork - 1)
                    weight = 2 ** max(AGE_MAX_SHIFT - age // AGE_BIN, 0)
                    channels[channel][0] += weight * (a == b)
                    channels[channel][1] += weight
            depth_group = "early" if fork in DEPTHS["early"] else "late"
            for group in ("all", depth_group):
                for aggregate, (hits, cells) in zip(group_counts[group], channels, strict=True):
                    aggregate[0] += hits
                    aggregate[1] += cells
                    aggregate[2] += Fraction(cells * total_matches, opportunities)
        scores = {}
        for group, totals in group_counts.items():
            numerator = 1000 * sum(WEIGHTS[k] * (r[0] - r[2]) for k, r in enumerate(totals))
            exposure = sum(abs(WEIGHTS[k]) * r[1] for k, r in enumerate(totals))
            ratio = numerator / exposure if exposure else Fraction(0)
            scores[group] = dict(score=float(ratio), exact=[ratio.numerator, ratio.denominator],
                                 exposure=exposure, lags={name: [h, c, float(e)] for name, (h, c, e)
                                                          in zip(CHANNELS, totals, strict=True)})
        expected_views[view(horizon)] = scores
    return expected_views


def toy():
    # Mask C[3] and the already-excluded A[0]. AB has two neighboring hits and
    # expects one. AC has one distance-two hit. BC has no glyphs in common.
    bodies = [[0, 1, 2, 4, 6], [0, 1, 3, 6, 4], [0, 7, 8, 9, 2]]
    layout = dict(n=10, lengths=[5, 5, 5], windows=[[0, 0, 2, 3, 1]],
                  opening_pairs=[[0, 1, 2, 5], [0, 2, 1, 5], [1, 2, 1, 5]])
    score = measure(bodies, layout, (None,), {"early": (1,), "late": (2,)})["full"]
    assert {group: result["exact"] for group, result in score.items()} == {
        "early": [750, 7], "late": [-500, 1], "all": [-1000, 19]
    }
    assert score["early"]["lags"]["distance_two"][:2] == [256, 4 * 256]
    assert score["late"]["lags"]["neighbors"] == [512, 512, 256.0]

    # The leading branch's clock-1 name can change from H1. The two later
    # children inherit that realized name and split at clock 2.
    tree = [[1, [[0, 1], [2]]], [2, [[0], [1]]]]
    mappings, attempts = branch_maps(bodies, tree, Random(2121), lambda: None, cards=10)
    own_prefix = mappings[0][0][1][1]
    assert own_prefix != 1
    assert mappings[0][-1][1][1] == mappings[1][-1][1][1] == own_prefix
    null = [[history[-1][1][glyph] for glyph in row] for row, history in zip(bodies, mappings, strict=True)]
    assert null[0][:1] == null[1][:1] == null[2][:1] == [0]
    assert null[0][:2] == null[1][:2] and null[0][1] != null[2][1] and null[0][2] != null[1][2]

    # The 10-card identity deck advances one site per clock. Both readers
    # are at site 0 except B uses site 2 at the fork. Card 2 returns at 2 and 12.
    ring_bodies = [list(range(10)) + [0, 1, 2], [0, 3, *range(2, 10), 0, 1, 2]]
    ring_layout = dict(n=10, lengths=[13, 13], windows=[], opening_pairs=[[0, 1, 1, 13]])
    whole_turn = measure(ring_bodies, ring_layout, (None,))["full"]["all"]["lags"]["full_turn"]
    assert whole_turn == [512, 512, 61.44]
    return dict(three_body_score=score, null_rows=null, inherited_clock_1=own_prefix,
                null_draw_attempts=attempts, full_turn_weighted_counts=whole_turn)
