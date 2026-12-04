#!/usr/bin/env python3
"""Exact conditional pupil-role control for the sealed W324 sparse plants."""

import json
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
from math import comb
from time import perf_counter

from plants import BODY_ROWS, MASKS, decode
from trial import GENERATED, OUT, Layout, digits, label_of, save, score, stamp


def exact_tail():
    started, tick = stamp(), perf_counter()
    plants = json.loads((GENERATED / "packets.json").read_text())
    grade = json.loads((OUT / "plants.json").read_text())
    replay = json.loads((OUT / "plants_replay.json").read_text())
    assert replay["verified"]
    layout = Layout.build(BODY_ROWS, MASKS)
    role_orders = tuple(permutations(range(3)))
    results = {}
    for case, pair in plants.items():
        labels = {p: decode(rows) for p, rows in pair["continuation"].items()}
        observed = grade["records"][case]["scores"]["continuation"]["observed"]
        one_pupil = [(split, b[0], tuple(rule))
                     for split, batch in observed["observations"].items()
                     for _, b, _, _, rule in batch if rule is not None]
        assert [x[0] for x in one_pupil] == ["hold", "hold", "train"]
        assert {rule for _, _, rule in one_pupil} == {tuple(observed["rule"])}
        targets = [panel for _, panel, _ in one_pupil]
        assert len(set(targets)) == 3
        renamed = {}
        for panel in targets:
            for roles in role_orders:
                renamed[panel, roles] = {
                    i: label_of([digits(label)[c] for c in roles])
                    for i, label in labels[panel].items()
                }
        scores, coordinate_recurrences = Counter(), 0
        for orders in product(role_orders, repeat=3):
            alternative = labels.copy()
            alternative.update({panel: renamed[panel, roles] for panel, roles in zip(targets, orders)})
            _, statistic = score(layout, alternative)
            scores[statistic] += 1
            old_slot = observed["rule"][0]
            destinations = [roles.index(old_slot) for roles in orders]
            agrees = len(set(destinations)) == 1
            coordinate_recurrences += agrees
            assert statistic == (observed["score"] if agrees else 0)
        tail = Fraction(sum(n for val, n in scores.items() if val >= observed["score"]), 216)
        assert tail == Fraction(1, 9) and coordinate_recurrences == 24
        results[case] = {"target_panels": targets, "histogram": scores,
                         "exact_tail": str(tail), "coordinate_recurrences": coordinate_recurrences}
    false_ids = [case for case, r in grade["records"].items() if r["scores"]["roles"]["call"]]
    false_probability = Fraction(1, 9)
    binomial_at_least_six = sum(
        comb(24, n) * false_probability ** n * (1 - false_probability) ** (24 - n)
        for n in range(6, 25)
    )
    binomial_pass_floor = sum(
        comb(24, n) * false_probability ** n * (1 - false_probability) ** (24 - n)
        for n in range(3)
    )
    result = {
        "started_utc": started, "finished_utc": stamp(), "wall_seconds": perf_counter() - tick,
        "cases": len(results), "role_assignments": 216 * len(results),
        "false_call_ids": false_ids,
        "ideal_sparse_independent_role_probability": str(false_probability),
        "ideal_sparse_binomial_probability_at_least_six": float(binomial_at_least_six),
        "ideal_sparse_binomial_probability_at_most_two": float(binomial_pass_floor),
        "results": results,
    }
    save(OUT / "role_orbit.json", result)
    print(json.dumps({k: v for k, v in result.items() if k != "results"}))


if __name__ == "__main__":
    exact_tail()
