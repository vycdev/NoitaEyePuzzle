#!/usr/bin/env python3
"""Paired supported one-rule and arbitrary-replacement W303 calibration."""

import random
from collections import Counter
from time import perf_counter

from screen import (
    GENERATED, HOLD, OUT, TRAIN, Screen, blocks, digest, digits, geometry, label_of, local_flanks,
    null_draws, rank, read_rows, save, shuffle, stamp,
)

DISTINCT = {"P01": 22, "P02": 20, "P03": 21, "P06": 25, "P07": 25, "P08": 25,
            "P09": 27, "P18": 27}
LENGTH = 144


def choose(rng, candidates, exclude):
    return rng.choice([candidate for candidate in candidates if candidate not in exclude])


def fill(sequence, palette, rng):
    for i, value in enumerate(sequence):
        if value is None:
            neighbors = sequence[max(i - 1, 0):i] + sequence[i + 1:i + 2]
            sequence[i] = choose(rng, palette, neighbors)
    assert all(a != b for a, b in zip(sequence, sequence[1:]))
    return tuple(sequence)


def create(case, atlas, seed=None):
    rng = random.Random(3031200 + case if seed is None else seed)
    digit = rng.randrange(3)
    old, new = rng.sample(range(5), 2)
    truth = (digit, old, new)
    lengths = {leg[0]: LENGTH for row in atlas.values() for leg in row}
    mask, _ = geometry(atlas, lengths)
    rows, panels, orientations = {}, {}, {}
    placements = {}
    for row in TRAIN + HOLD:
        (_, s0, s1), (_, t0, t1) = atlas[row]
        source, target = f"{row}s", f"{row}t"
        rows[row] = ((source, s0, s1), (target, t0, t1))
        clean_s = [None] * LENGTH
        clean_t = [None] * LENGTH
        ori = tuple((i + 1) % 2 for i in range(LENGTH))
        orientations[source] = orientations[target] = ori
        eligible_positions = [(loc[2][1], loc[3][1]) for loc in mask[row]]
        sites = rng.sample(eligible_positions, 3) if len(eligible_positions) >= 3 else []
        predicted = rng.sample([g for g in range(125) if digits(g)[digit] == old], len(sites))
        replacement = []
        for glyph in predicted:
            pupils = list(digits(glyph))
            pupils[digit] = new
            replacement.append(label_of(pupils))
        reserved = set(predicted + replacement)
        palette = sorted(reserved | set(rng.sample(
            [g for g in range(125) if g not in reserved], 83 - len(reserved)
        )))
        core_target = predicted + rng.sample(
            [g for g in palette if g not in reserved], DISTINCT[row] - len(predicted)
        )
        rng.shuffle(core_target)
        core_source = rng.sample(range(125), DISTINCT[row])
        chart = dict(zip(core_target, core_source))
        core_trace = list(core_target)
        planted_by_target = {j: glyph for (_, j), glyph in zip(sites, predicted)}
        if core_trace[0] == planted_by_target.get(t0 - 1):
            core_trace[0], core_trace[1] = core_trace[1], core_trace[0]
        while len(core_trace) < s1 - s0:
            excluded = core_trace[-1:]
            if len(core_trace) == s1 - s0 - 1:
                excluded = excluded + [planted_by_target.get(t1)]
            core_trace.append(choose(rng, core_target, excluded))
        clean_s[s0:s1] = [chart[glyph] for glyph in core_trace]
        clean_t[t0:t1] = core_trace
        expected_trace = [None] * LENGTH
        expected_trace[t0:t1] = core_trace
        placements[row] = []
        for (i, j), expected, changed in zip(sites, predicted, replacement):
            clean_s[i] = chart[expected]
            clean_t[j] = changed
            expected_trace[j] = expected
            placements[row].append((i, j, expected, changed))
        # Fill the clean aligned flanks before replacing the registered edit targets.
        for _, _, (_, i), (_, j) in local_flanks(rows[row], {source: LENGTH, target: LENGTH}):
            if expected_trace[j] is None:
                nearby = expected_trace[max(0, j - 1):j] + expected_trace[j + 1:j + 2]
                expected_trace[j] = choose(rng, core_target, nearby)
                clean_s[i] = chart[expected_trace[j]]
                clean_t[j] = expected_trace[j]
        distant = [i for i in range(LENGTH) if i < t0 - 4 or i >= t1 + 4]
        decoys = sorted(set(palette) - set(core_target) - set(replacement))
        for site, glyph in zip(rng.sample(distant, len(decoys)), decoys):
            clean_t[site] = glyph
        panels[source] = fill(clean_s, core_source, rng)
        panels[target] = fill(clean_t, core_target, rng)
        assert len(set(panels[target])) == 83
    kept = {
        row: [(side, offset, (rows[row][0][0], first[1]), (rows[row][1][0], second[1]))
              for side, offset, first, second in mask[row]]
        for row in rows
    }
    test = Screen(rows, kept, {}, Screen.build(rows, panels).pairs)
    return test, panels, orientations, truth, placements


def flag(observed, comparisons, tail):
    return (
        observed["support"]["pass"] and bool(observed["positive_pairs"])
        and comparisons["sample_proves_mobility"]
        and tail is not None and tail <= .05
    )


def run():
    started, tick = stamp(), perf_counter()
    atlas = read_rows()
    pairs, fixtures = [], []
    for case in range(1, 25):
        test, positive, orientations, truth, placements = create(case, atlas)
        conditional = blocks(positive, orientations, test.rows)
        arbitrary = shuffle(positive, conditional, random.Random(3032200 + case))
        # Support is checked on both arms before the selector runs.
        support_pos, support_arbitrary = test.support(positive), test.support(arbitrary)
        assert support_pos == support_arbitrary and support_pos["pass"]
        expected_changed = sum(map(len, placements.values()))
        results = {"case": case, "planted_rule": truth, "support": support_pos,
                   "changed_sites": expected_changed}
        fixture = {"case": case, "rows": test.rows, "kept": test.kept, "true_rule": truth,
                   "placements": placements, "orientation": orientations, "positive": positive,
                   "arbitrary": arbitrary}
        for name, packet, seed in (
            ("positive", positive, 3033200 + case),
            ("arbitrary", arbitrary, 3034200 + case),
        ):
            observed = test.score(packet, details=True)
            moves = blocks(packet, orientations, test.rows)
            assert moves == conditional
            draws = null_draws(test, packet, moves, seed)
            tail = rank(observed["selected"], draws)
            comparison_count = Counter(
                "different" if row[5] != row[6] else "same"
                for batch in observed["comparisons"].values() for row in batch
            )
            assert comparison_count["different"] == expected_changed
            results[name] = {
                "selected": observed["selected"], "positive_pairs": observed["positive_pairs"],
                "train_rules": observed["train_rules"], "null": tail,
                "flag": flag(observed, tail, tail["inclusive_tail_if_sample_mobile"]),
            }
            fixture[f"{name}_comparison_digest"] = digest(observed["comparisons"])
        pairs.append(results)
        fixtures.append(fixture)
    signals = sum(pair["positive"]["flag"] and pair["positive"]["selected"][0] == pair["planted_rule"]
                  for pair in pairs)
    false = sum(pair["arbitrary"]["flag"] for pair in pairs)
    output = {"started_utc": started, "finished_utc": stamp(), "wall_seconds": perf_counter() - tick,
              "positive_flags_with_true_rule": signals, "arbitrary_flags": false,
              "passed": signals >= 18 and false <= 2, "pairs": pairs}
    save(GENERATED / "plant_packets.json", fixtures)
    save(OUT / "plants.json", output)
    print({key: value for key, value in output.items() if key != "pairs"})


if __name__ == "__main__":
    run()
