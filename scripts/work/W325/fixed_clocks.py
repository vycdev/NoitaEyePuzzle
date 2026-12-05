"""All-start search for the W325 cribs over forecast-capable fixed phase clocks."""

import json
import math
import random
from collections import Counter
from itertools import combinations
from time import perf_counter

from scripts.work.W325 import replay, screen


PERIODS = (*range(1, 15), 16)


def all_positions(lengths, size):
    return tuple((panel, i) for panel, n in lengths.items() for i in range(n - size + 1))


def menu_count(lengths, head, tails):
    n = [len(head) + sum(map(len, tail)) for tail in tails]
    starts = {panel: tuple(max(0, length - size + 1) for size in n)
              for panel, length in lengths.items()}
    nominal = two_orders = six_orders = bounded = 0
    for panels in combinations(lengths, 3):
        a = [starts[panel] for panel in panels]
        nominal += math.prod(max(counts) for counts in a)
        full = math.prod(counts[0] for counts in a)
        six_orders += full
        two_orders += sum((counts[1] - counts[0]) * math.prod(a[j][0]
                                                             for j in range(3) if j != i)
                          for i, counts in enumerate(a))
        bounded += sum(math.prod(counts[v] for counts, v in zip(a, order))
                       for order in screen.ORDERS)
    assert n[1] < n[0] == n[2]
    assert bounded == 2 * two_orders + 6 * six_orders
    return dict(nominal_placements=nominal, nominal_assignments=6 * nominal,
                two_orders=two_orders, six_orders=six_orders, bounded_assignments=bounded)


def head_kernel(values):
    first = {}
    return tuple(first.setdefault(v, i) for i, v in enumerate(values))


def kernel_starts(positions, bodies, head, period):
    keys = [head_kernel(head[p::period]) for p in range(period)]
    return tuple((panel, start) for panel, start in positions if
                 all(head_kernel(bodies[panel][start + p:start + len(head):period]) == key
                     for p, key in enumerate(keys)))


def prepare(positions, bodies, lengths, head, tails, period, audit=False):
    legal = tuple((panel, start) for panel, start in positions
                  if screen.bind(head, bodies[panel][start:], start, period)[0] is not None)
    if audit:
        assert legal == kernel_starts(positions, bodies, head, period)
    layout = screen.geometry(legal, lengths, head, tails)
    prepared = screen.prepare(layout, bodies, head, period)
    return layout, prepared


def choose_placement(lengths, head, tails, registered, rng):
    widest = len(head) + max(len(a[0]) + len(b[1]) for a in tails for b in tails)
    stops = {panel: length - widest + 1 for panel, length in lengths.items()}
    panels = list(combinations(lengths, 3))
    weights = [math.prod(max(0, stops[panel]) for panel in p) for p in panels]
    for _ in range(1000):
        selected = rng.choices(panels, weights=weights, k=1)[0]
        places = tuple((p, rng.randrange(stops[p])) for p in selected)
        if not set(places) <= registered:
            return places
    raise RuntimeError("all-start placement sampling cap")


def plant(case, period, lengths, head, tails, registered, rng):
    legs = choose_placement(lengths, head, tails, registered, rng)
    order = screen.ORDERS[case % 6]
    shift = 1 + (case // 6) % 2
    inject = {}
    replayed = 0
    for (panel, start), v in zip(legs, order):
        good = head + "".join(tails[v])
        cross = head + tails[v][0] + tails[(v + shift) % 3][1]
        _, a, b, _ = screen.sample_leg(rng, good, cross, start, period)
        inject[panel] = (start, a, b)
        replayed += replay.read_exact(good, a, period, start)
        replayed += replay.read_exact(cross, b, period, start)
    positive, mixed = screen.carriers(rng, lengths, inject)
    return positive, mixed, legs, order, replayed


def audit_score(positions, bodies, lengths, head, tails, period, result):
    legal = kernel_starts(positions, bodies, head, period)
    geometries, _ = replay.roster(legal, lengths, head, tails)
    audited, _, _ = replay.grade(bodies, geometries, head, tails, period)
    assert screen.simple_counts(result) == audited
    return len(geometries)


def controls(positions, lengths, head, tails, period, registered):
    rng = random.Random(3254000 + period)
    scores = []
    replayed_cells = independent_placements = 0
    for case in range(24):
        positive, mixed, legs, order, replayed = plant(case, period, lengths, head, tails, registered, rng)
        replayed_cells += replayed
        grades = []
        for bodies in (positive, mixed):
            layout, prepared = prepare(positions, bodies, lengths, head, tails, period)
            score = screen.grade(layout, prepared, head, tails, period)
            if case == 0:
                independent_placements += audit_score(positions, bodies, lengths, head, tails,
                                                       period, score)
            grades.append(score)
        passed = screen.is_true_winner(grades[0], {"legs": legs, "order": order})
        scores.append((passed, grades[1]["score"] > 0, grades[0]["score"], grades[1]["score"]))
    return dict(positive_calls=sum(row[0] for row in scores),
                false_calls=sum(row[1] for row in scores), scores=scores,
                literal_replay_cells=replayed_cells, independent_placements=independent_placements)


def null_draws(layout, prepared, head, tails, period):
    scores, distinct = [], set()
    rng = random.Random(3253000 + period)
    for _ in range(399):
        draw = screen.shuffle_tails(head, tails, rng, period)
        distinct.add(draw)
        for original, shuffled in zip(tails, draw):
            for a, b in zip(original, shuffled):
                assert len(a) == len(b)
                assert all(Counter(a[i::period]) == Counter(b[i::period])
                           for i in range(period))
        scores.append(screen.grade(layout, prepared, head, draw, period)["score"])
    return scores, len(distinct)


def main():
    started = perf_counter()
    primary = json.loads((screen.OUT / "SCREEN.json").read_text(encoding="utf-8"))
    head, tails, _ = replay.book_text(primary["source"])
    bodies, frames = replay.physical_data()
    lengths = {panel: len(body) for panel, body in bodies.items()}
    assert lengths == primary["lengths"]
    registered = {tuple(record[0]) for record in primary["registrations"]}
    sizes = [len(head) + sum(map(len, tail)) for tail in tails]
    positions = all_positions(lengths, min(sizes))
    menu = menu_count(lengths, head, tails)
    oracle = {}
    sufficient = []
    for period in range(1, max(sizes)):
        result = screen.check_formula(head, tails, period)
        support = [(len(row), len({letter for _, letter in row})) for row in result["predictable"]]
        oracle[period] = dict(support=support, contrasts=[len(pair[2]) for pair in result["contrasts"]])
        if all(n >= 4 and d >= 3 for n, d in support):
            sufficient.append(period)
    assert tuple(sufficient) == PERIODS

    periods = []
    for period in PERIODS:
        control = controls(positions, lengths, head, tails, period, registered)
        layout, prepared = prepare(positions, bodies, lengths, head, tails, period, audit=True)
        exact_physical_cells = 0
        observed = screen.grade(layout, prepared, head, tails, period)
        n_audited = audit_score(positions, bodies, lengths, head, tails, period, observed)
        for legs, order, _ in observed["exact"]:
            for (panel, start), v in zip(legs, order):
                text = head + "".join(tails[v])
                actual = [cell["value"] for cell in frames[panel][start + 1:start + 1 + len(text)]]
                exact_physical_cells += replay.read_exact(text, actual, period, start)
        prereg_exact = sum({tuple(leg) for leg in record[0]} <= registered
                           for record in observed["exact"])
        null, distinct = null_draws(layout, prepared, head, tails, period)
        p = (1 + sum(value >= observed["score"] for value in null)) / (1 + len(null))
        summary = dict(period=period, viable_heads=layout.positions, observed=observed,
                       registered_exact=prereg_exact, audited_placements=n_audited,
                       exact_physical_cells=exact_physical_cells,
                       null_scores=null, distinct_decoys=distinct, raw_tail=p,
                       corrected_tail=min(1., p * len(PERIODS)), control=control)
        periods.append(summary)
        print(period, len(layout.positions), screen.simple_counts(observed),
              control["positive_calls"], control["false_calls"], flush=True)
    result = dict(positions=len(positions), menu=menu, oracle=oracle, periods=periods,
                  wall_seconds=perf_counter() - started)
    screen.dump(screen.OUT / "FIXED_CLOCKS.json", result)
    print(menu, result["wall_seconds"])


if __name__ == "__main__":
    main()
