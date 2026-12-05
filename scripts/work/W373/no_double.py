"""Check two fixed run treatments and the source-free geometry of transfer."""

import json
from collections import Counter
from itertools import combinations, groupby
import random
from time import perf_counter

from framing import PANELS, ROOT, load
from inscription import evaluate, inspect, menu, source
from primary import plant


OUT = ROOT / "results/work/W373/no_double.json"
LAWS = ("collapse", "tagged")
DRAWS = 999
NULL_SEED = 20261203375
PLANT_SEED = 20261203376


def transform(line, law):
    if law == "collapse":
        return tuple(unit for unit, _ in groupby(line))
    return tuple(unit if index % 2 == 0 else unit + "~"
                 for unit, copies in groupby(line) for index, _ in enumerate(copies))


def has_double(tape):
    return any(left == right for left, right in zip(tape, tape[1:]))


def shuffled_pair(lines, rng):
    tries = 0
    while True:
        a, b = map(list, lines)
        rng.shuffle(a)
        rng.shuffle(b)
        tries += 1
        if not has_double(a + b):
            return (tuple(a), tuple(b)), tries


def run_menu(bodies, breaks, units, record=False):
    return {law: {pair: evaluate(bodies, lines, menu(bodies, breaks, lines), "letter", record)
                  for pair, lines in units[law].items()} for law in LAWS}


def no_double_plant(bodies, cuts, lines, wrong, rng, disjoint):
    planted, positions, charts = plant(bodies, cuts, lines, rng, disjoint)
    details = []
    plain = lines[0] + lines[1]
    for index, position in enumerate(positions):
        body = list(planted[position.panel])
        for cell, neighbor in ((position.start - 1, position.start), (position.stop, position.stop - 1)):
            if 0 <= cell < len(body) and body[cell] == body[neighbor]:
                blocked = {body[n] for n in (cell - 1, cell + 1) if 0 <= n < len(body)}
                body[cell] = rng.choice([glyph for glyph in range(83) if glyph not in blocked])
        planted[position.panel] = tuple(body)
        assert not has_double(body)
        chart = charts[index if disjoint else 0]
        observed = planted[position.panel][position.start:position.stop]
        _, _, forecasts, conflict, recovered = inspect(lines, observed)
        assert conflict is None and recovered == chart
        wrong_tape = planted[position.panel][position.start:position.seam + len(wrong[1])]
        _, _, wrong_forecasts, wrong_conflict, _ = inspect(wrong, wrong_tape)
        details.append(dict(vars(position), tape=observed, forecasts=forecasts, wrong_tape=wrong_tape,
                            wrong_forecasts=wrong_forecasts, wrong_conflict=wrong_conflict))
    assert all(not has_double(body) for body in planted.values())
    result = evaluate(planted, lines, menu(planted, cuts, lines), "letter", True)
    transfer = [vars(p) for p in positions] in result["transfers"]
    assert transfer == (details[0]["forecasts"] >= 5 and not disjoint)
    return {"placements": details, "charts": charts, "transfer": transfer, "disjoint": disjoint}


def extents(a, cut_a, b, cut_b):
    left = right = 0
    while left < min(cut_a, cut_b) and a[cut_a - 1 - left] == b[cut_b - 1 - left]:
        left += 1
    while right < min(len(a) - cut_a, len(b) - cut_b) and a[cut_a + right] == b[cut_b + right]:
        right += 1
    return left, right


def geometry(bodies, vectors, indexed):
    candidates = [(panel, cut) for panel in PANELS for cut in indexed[panel]]
    comparisons = [(p, a, q, b, *extents(bodies[p], a, bodies[q], b))
                   for (p, a), (q, b) in combinations(candidates, 2) if p != q]
    pairs = sorted(set((left, right) for _, _, _, _, left, right in comparisons))
    frontier = [(left, right) for left, right in pairs
                if not any(x >= left and y >= right and (x, y) != (left, right) for x, y in pairs)]
    rows = {}
    for name, (left_width, right_width) in vectors.items():
        eligible = [(p, a, q, b, left, right) for p, a, q, b, left, right in comparisons
                    if min(a, b) >= left_width and len(bodies[p]) - a >= right_width
                    and len(bodies[q]) - b >= right_width]
        rows[name] = {"eligible": len(eligible), "identical": sum(left >= left_width and right >= right_width
                                                                  for *_, left, right in eligible)}
    return {"cuts": indexed, "cross_panel_pairs": len(comparisons), "frontier": frontier,
            "extent_histogram": [list(pair) + [n] for pair, n in sorted(Counter(row[-2:] for row in comparisons).items())],
            "by_vector": rows}


def counts(item):
    return [item[k] for k in ("compatible", "qualified", "unique_transfers")]


def run():
    start = perf_counter()
    _, literal, _ = source()
    literal = literal["letter"]
    units = {law: {pair: tuple(transform(line, law) for line in literal[pair]) for pair in "AB"} for law in LAWS}
    assert all(not has_double(a + b) for pairs in units.values() for a, b in pairs.values())
    wrong = {law: {pair: (pairs[pair][0], pairs[other][1]) for pair, other in ("AB", "BA")}
             for law, pairs in units.items()}
    tables, cuts = load()
    bodies = {panel: tuple(cell.value for cell in cells[1:]) for panel, cells in tables.items()}
    primary_cuts = {panel: tuple(sorted({24, *(cut for cut in cuts[panel] if 9 <= cut <= 48)})) for panel in PANELS}
    vectors = {f"{law}_{pair}": tuple(map(len, lines)) for law, pairs in (("literal", literal), *units.items())
               for pair, lines in pairs.items()}
    geometry_result = {"vectors": vectors, "primary_cuts": geometry(bodies, vectors, primary_cuts),
                       "all_native_cuts": geometry(bodies, vectors, cuts)}
    rng = random.Random(PLANT_SEED)
    plants = {law: {pair: [{"same": no_double_plant(bodies, cuts, units[law][pair], wrong[law][pair], rng, False),
                            "disjoint": no_double_plant(bodies, cuts, units[law][pair], wrong[law][pair], rng, True)}
                           for _ in range(6)] for pair in "AB"} for law in LAWS}
    actual = run_menu(bodies, cuts, units, True)
    wrong_observed = run_menu(bodies, cuts, wrong, True)
    observed_transfer = any(actual[law][pair]["unique_transfers"] for law in LAWS for pair in "AB")
    rng = random.Random(NULL_SEED)
    trials, draws = Counter(), []
    for _ in range(DRAWS):
        shuffled = {law: {} for law in LAWS}
        for law in LAWS:
            for pair in "AB":
                shuffled[law][pair], tries = shuffled_pair(units[law][pair], rng)
                trials[(law, pair)] += tries
        outcome = run_menu(bodies, cuts, shuffled)
        draws.append([counts(outcome[law][pair]) for law in LAWS for pair in "AB"])
    null_transfers = sum(any(row[2] for row in draw) for draw in draws)
    null = {"seed": NULL_SEED, "n": DRAWS, "attempts": {f"{law}_{pair}": n for (law, pair), n in trials.items()},
            "draw_counts": draws, "any_transfer": null_transfers,
            "tail": [1 + (null_transfers if observed_transfer else DRAWS), DRAWS + 1]}
    result = {"units": units, "geometry": geometry_result, "observed": actual, "wrong": wrong_observed,
              "plants": plants, "plant_seed": PLANT_SEED, "null": null, "runtime_seconds": perf_counter() - start}
    OUT.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({"geometry": geometry_result, "observed": {law: {pair: counts(actual[law][pair]) for pair in "AB"}
                                                               for law in LAWS},
                      "null_transfers": null_transfers, "runtime_seconds": result["runtime_seconds"]}))


if __name__ == "__main__":
    run()
