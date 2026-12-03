"""Exact nulls for the original independent-chart calibration packets."""
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
from math import prod
from random import Random
from time import perf_counter

import replay
import seam_transfer as main


def units(score):
    if score is None:
        return None
    scaled = tuple(main.SCALE * value for value in score)
    assert all(value.denominator == 1 for value in scaled)
    return tuple(int(value) for value in scaled)


def chart_distributions(flanks, left, chart):
    strata = [sorted(a for a in chart if left.count(a) == count)
              for count in sorted({left.count(a) for a in chart})]
    permuted_images = [list(permutations(chart[a] for a in keys)) for keys in strata]
    counts = Counter()
    for orders in product(*permuted_images):
        permuted = {a: b for keys, values in zip(strata, orders) for a, b in zip(keys, values)}
        counts[units(replay.direct_roles(flanks, permuted)[0])] += 1
    return counts


def shifted_distributions(tapes, site):
    counts = Counter()
    for d in site.shifts:
        outside, flanks, _, _ = replay.window_context(tapes, site, 6, d)
        counts[units(replay.direct_roles(flanks, replay.edges_outside(outside))[0])] += 1
    return counts


def selector(state):
    if state is None:
        return None
    return max(main.SIGNS, key=lambda pick: pick[1] * state[pick[0]])


def training_choices(distributions):
    counts = Counter({None: 1})
    for chart in distributions:
        new = Counter()
        for prior, n in counts.items():
            for score, m in chart.items():
                if prior is None or score is None:
                    combined = prior if score is None else score
                else:
                    combined = tuple(a + b for a, b in zip(prior, score))
                new[combined] += n * m
        counts = new
    selected = Counter()
    for state, n in counts.items():
        selected[selector(state)] += n
    assert sum(selected.values()) == prod(sum(table.values()) for table in distributions)
    return selected, len(counts)


def two_successes(distributions, selection, threshold):
    index, sign = selection
    zero, one, several = 1, 0, 0
    for table in distributions:
        n = sum(table.values())
        p = sum(weight for score, weight in table.items()
                if score is not None and sign * score[index] >= threshold)
        zero, one, several = zero * (n - p), one * (n - p) + zero * p, several * n + one * p
    assert zero + one + several == prod(sum(table.values()) for table in distributions)
    return several


def exact_tail(training, held, threshold):
    choices, state_count = training_choices(training)
    denominator = sum(choices.values()) * prod(sum(table.values()) for table in held)
    if threshold == -2 * main.SCALE:
        return Fraction(1), denominator, state_count
    weighted = sum(weight * two_successes(held, chosen, threshold)
                   for chosen, weight in choices.items() if chosen is not None)
    return Fraction(weighted, denominator), denominator, state_count


def exhaustive_control():
    rng = Random(20261203169401)
    states = [None, (0, 0, 0), (12, -6, -6), (-12, 0, 12), (24, -12, -12), (-24, 16, 8)]
    cases = 96
    total_assignments = 0
    for case in range(cases):
        nt, nh = rng.randint(1, 3), rng.randint(2, 4)
        decks = [rng.choices(states, k=rng.randint(1, 4)) for _ in range(nt + nh)]
        threshold = rng.choice((-240, -12, 0, 12, 24))
        training = [Counter(deck) for deck in decks[:nt]]
        held = [Counter(deck) for deck in decks[nt:]]
        outcome = exact_tail(training, held, threshold)[0]
        u = 0
        for draws in product(*decks):
            t = {str(i): tuple(map(Fraction, v)) for i, v in enumerate(draws[:nt]) if v is not None}
            h = {str(i): tuple(map(Fraction, v)) for i, v in enumerate(draws[nt:]) if v is not None}
            truth_choice = replay.winner(t)[0]
            direct = replay.held_stat(h, truth_choice)
            if direct == replay.MISSING and (not t or len(h) < 2):
                direct = -240
            u += direct >= threshold
        denominator = prod(map(len, decks))
        total_assignments += denominator
        assert Fraction(u, denominator) == outcome, case
    return {"reduced_menus": cases, "joint_assignments": total_assignments}


def exact_case(bodies, passages, report):
    tapes = {k: b.labels for k, b in bodies.items()}
    active = main.geometry(bodies, passages)
    assert len({name for s in active for name in (s.passage.left, s.passage.right)}) == 2 * len(active)
    tables = {"arrows": {"train": [], "held": []}, "displacement": {"train": [], "held": []}}
    total_chart_options = {}
    for item in active:
        row = item.passage
        site = replay.Site(row.name,
                           (replay.Leg(row.left, row.a, row.a + row.length),
                            replay.Leg(row.right, row.b, row.b + row.length)),
                           (item.x, item.y), row.split, item.shifts)
        outside, flanks, left, _ = replay.window_context(tapes, site, 6)
        arrow_table = chart_distributions(flanks, left, replay.edges_outside(outside))
        displacement_table = shifted_distributions(tapes, site)
        tables["arrows"][row.split].append(arrow_table)
        tables["displacement"][row.split].append(displacement_table)
        total_chart_options[row.name] = [sum(displacement_table.values()), sum(arrow_table.values())]
    threshold = int(Fraction(report["observed"]) * main.SCALE)
    output = {"options_per_chart_displacement_then_arrow": total_chart_options}
    for method, partitions in tables.items():
        p, count, states = exact_tail(partitions["train"], partitions["held"], threshold)
        output[method] = {"p": str(p), "decimal": float(p), "joint_assignments": count,
                          "training_sum_states": states}
    output["exact_call"] = threshold > 0 and all(
        Fraction(output[m]["p"]) <= Fraction(1, 20) for m in tables)
    output["sampled_call"] = report["call"]
    return output


def exact_eye():
    tapes, physical, passages = replay.independent_inputs()
    settings = [s for s in replay.sites_at(physical, passages) if s.split != "crossed"]
    blocks = replay.seam_components(settings)
    partitions = []
    anchor_empty = []
    for group, menu in blocks:
        table = {}
        for d in menu:
            block = []
            for index in group:
                site = settings[index]
                outside, flanks, _, _ = replay.window_context(tapes, site, 6, d)
                score, coverage = replay.direct_roles(flanks, replay.edges_outside(outside))
                block.append((index, score))
                if d == 0:
                    anchor_empty.extend(coverage)
            table[d] = block
        partitions.append(table)
    tally = Counter()
    for selection in product(*(list(table) for table in partitions)):
        scores = [None] * len(settings)
        for table, d in zip(partitions, selection):
            for index, value in table[d]:
                scores[index] = value
        tally[str(replay.refit(settings, scores))] += 1
    assert not any(anchor_empty)
    assert tally == {"-2": 126}
    return {"displacement_histogram": tally, "displacement_tail": "1",
            "arrow_invariant_tested_positions": len(anchor_empty) * 6,
            "arrow_tail": "1"}


def run():
    start = perf_counter()
    controls = exhaustive_control()
    sampled = main.RESULTS / "calibration.json"
    import json
    receipt = json.loads(sampled.read_text())
    output = []
    for case, (expected, with_role, without_role, passages) in zip(receipt["cases"],
                                                                    main.calibration_packets()):
        positive = exact_case(with_role, passages, case["yes"])
        negative = exact_case(without_role, passages, case["no"])
        output.append({"case": case["case"], "expected_class_sign": main.choice_record(expected),
                       "positive": positive, "negative": negative})
    summary = {
        "positive": sum(case["positive"]["exact_call"] for case in output),
        "false": sum(case["negative"]["exact_call"] for case in output),
        "changed": [[case["case"], arm] for case in output for arm in ("positive", "negative")
                    if case[arm]["exact_call"] != case[arm]["sampled_call"]],
    }
    exact = exact_eye()
    main.write("exact_nulls.json", {"controls": controls, "eye": exact, "calibration": output,
                                   "summary": summary, "seconds": perf_counter() - start,
                                   "finished_utc": main.utc()})
    print(summary)


if __name__ == "__main__":
    run()
