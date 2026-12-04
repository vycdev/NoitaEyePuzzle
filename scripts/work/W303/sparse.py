#!/usr/bin/env python3
"""Calibrate sparse plants with realistic eligibility and competing one-pupil errors."""

import json
import random
from collections import Counter
from time import perf_counter

from followups import direction_draws, direction_renaming, geometry_signature, passes
from plants import create
from screen import GENERATED, HOLD, OUT, TRAIN, blocks, digits, edit_rule, null_draws, rank, read_rows, save, stamp

COVERAGE = {"P03": 1, "P06": 4, "P07": 4, "P08": 4, "P01": 2, "P02": 0, "P09": 2, "P18": 4}
SIGNALS = ("P08", "P01", "P18")


def distance(a, b):
    return sum(left != right for left, right in zip(digits(a), digits(b)))


def nearby(sequence, i):
    return set(sequence[max(i - 1, 0):i]) | set(sequence[i + 1:i + 2])


def keep_palette(sequence, palette, rng):
    counts = Counter(sequence)
    for absent in sorted(palette - counts.keys()):
        options = [i for i in range(24) if counts[sequence[i]] > 1]
        assert options
        i = rng.choice(options)
        counts[sequence[i]] -= 1
        sequence[i] = absent
    assert set(sequence) == palette
    assert all(a != b for a, b in zip(sequence, sequence[1:]))


def setup(case, atlas):
    test, base, orientation, rule, original = create(case, atlas, seed=3039200 + case)
    rng = random.Random(3039300 + case)
    panels = {p: list(body) for p, body in base.items()}
    given = test.observe(base)
    chosen = {row: rng.choice(original[row]) for row in SIGNALS}
    eligible, palettes = {}, {}
    for row in TRAIN + HOLD:
        _, target_leg = test.rows[row]
        target = target_leg[0]
        palettes[target] = set(base[target])
        extra = ((chosen[row][0], chosen[row][1]),) if row in chosen else ()
        candidates = [((a[1], b[1]), expected) for _, _, a, b, _, expected, _, _ in given[row]]
        retained = set(extra) | set(rng.sample(
            [site for site, _ in candidates if site not in extra], COVERAGE[row] - len(extra)
        ))
        eligible[row] = []
        for _, _, (source, i), (_, j), _, predicted, _, _ in given[row]:
            assert predicted is not None
            if (i, j) in retained:
                eligible[row].append((i, j, predicted))
            else:
                start, end = test.rows[row][0][1:]
                known = set(base[source][start:end])
                options = sorted(set(range(125)) - known - nearby(panels[source], i))
                panels[source][i] = rng.choice(options)
            if (i, j) in extra:
                _, _, before, after = chosen[row]
                assert predicted == before
                panels[target][j] = after
            else:
                forbidden = nearby(panels[target], j)
                preferred = rng.choice((2, 3))
                legal = sorted(palettes[target] - forbidden)
                options = [glyph for glyph in legal if distance(predicted, glyph) == preferred]
                if not options:
                    options = [glyph for glyph in legal if distance(predicted, glyph) == 5 - preferred]
                assert options
                panels[target][j] = rng.choice(options)
        keep_palette(panels[target], palettes[target], rng)
    targets = {legs[1][0] for legs in test.rows.values()}
    assert all(a != b for body in panels.values() for a, b in zip(body, body[1:]))
    assert test.support(panels)["counts"] == COVERAGE
    assert test.support(panels)["pass"]
    positive = {p: tuple(line) for p, line in panels.items()}
    nuisance_rules = {rule}
    nuisance_sites = {}
    for row in ("P03", "P06"):
        i, j, predicted = rng.choice(eligible[row])
        target = test.rows[row][1][0]
        options = sorted(
            name for name in palettes[target] - nearby(panels[target], j)
            if (candidate := edit_rule(predicted, name)) is not None and candidate not in nuisance_rules
        )
        assert options
        picked = rng.choice(options)
        panels[target][j] = picked
        editing = edit_rule(predicted, picked)
        nuisance_rules.add(editing)
        nuisance_sites[row] = (i, j, editing)
        keep_palette(panels[target], palettes[target], rng)
    nuisance = {p: tuple(line) for p, line in panels.items()}
    negative = direction_renaming(positive, random.Random(3039400 + case), targets, (rule[0],))
    return test, orientation, rule, chosen, nuisance_sites, positive, nuisance, negative


def run():
    start, tick = stamp(), perf_counter()
    atlas = read_rows()
    cases, packets = [], []
    for case in range(1, 25):
        test, orientation, truth, signals, decoys, positive, nuisance, negative = setup(case, atlas)
        results = {"case": case, "true_rule": truth, "signals": signals, "nuisance_sites": decoys}
        saved = {"case": case, "orientation": orientation, "rows": test.rows,
                 "kept": test.kept, "positive": positive, "nuisance": nuisance, "negative": negative}
        for name, packet, seed_occ, seed_dir in (
            ("positive", positive, 3039500, 3039800),
            ("nuisance", nuisance, 3039600, 3039900),
            ("negative", negative, 3039700, 3040000),
        ):
            support = test.support(packet)
            assert support["counts"] == COVERAGE and support["pass"]
            observed = test.score(packet, details=True)
            shapes = geometry_signature(observed)
            if name == "positive":
                old_geometry = shapes
            if name == "negative":
                assert shapes == old_geometry
            hit_count = {
                row: sum(rec[-1] == truth for rec in obs) for row, obs in observed["comparisons"].items()
            }
            if name != "negative":
                assert {row for row, count in hit_count.items() if count} == set(SIGNALS)
                assert max(hit_count.values()) == 1
                training_total = sum(sum(rec[-1] is not None for rec in observed["comparisons"][row])
                                     for row in TRAIN)
                assert training_total == (3 if name == "nuisance" else 1)
            strata = blocks(packet, orientation, test.rows)
            occurrence = rank(observed["selected"], null_draws(test, packet, strata, seed_occ + case))
            direction = rank(observed["selected"], direction_draws(test, packet, seed_dir + case))
            flags = passes(observed, occurrence) and passes(observed, direction)
            results[name] = {
                "picked": observed["selected"], "positive_pairs": observed["positive_pairs"],
                "occurrence": occurrence, "direction": direction, "both_flag": flags,
                "selected_truth": observed["selected"][0] == truth, "literal_true_hits": hit_count,
            }
        cases.append(results)
        packets.append(saved)
    save(GENERATED / "sparse_packets.json", packets)
    summaries = {
        name: {
            "selected_truth": sum(item[name]["selected_truth"] for item in cases),
            "flags": sum(item[name]["both_flag"] for item in cases),
            "true_flags": sum(item[name]["both_flag"] and item[name]["selected_truth"] for item in cases),
        } for name in ("positive", "nuisance", "negative")
    }
    output = {"started_utc": start, "finished_utc": stamp(), "wall_seconds": perf_counter() - tick,
              "eligibility": COVERAGE, "counts": summaries, "cases": cases}
    save(OUT / "sparse.json", output)
    print(json.dumps({key: value for key, value in output.items() if key != "cases"}))


if __name__ == "__main__":
    run()
