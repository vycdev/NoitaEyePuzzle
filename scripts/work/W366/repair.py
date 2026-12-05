"""One erased equation per fixed span, independently audited over two null laws."""

import argparse
import hashlib
import json
from itertools import combinations, product
from random import Random
from time import perf_counter
from typing import NamedTuple

import formulas as f
import replay
from run import NULL_COUNT, menu, plant, shuffle_suffix

TINY_SEED = 3662266300
COLUMN_SEED = 3662266400


class Equation(NamedTuple):
    token: str
    glyph: int
    anchor: str


def setting_rows(bodies, plan):
    rows = []
    for span in plan.spans:
        tokens, glyphs = f.cells(bodies, plan, span)
        anchors = dict(f.anchor_cells(plan.mode, span.formula))
        rows.append(tuple(Equation(token, glyph, anchors.get(i, ""))
                          for i, (token, glyph) in enumerate(zip(tokens, glyphs))))
    return tuple(rows)


def score(rows, omitted, train_count):
    positions = [(i, j, equation) for i, span in enumerate(rows)
                 for j, equation in enumerate(span) if (i, j) not in omitted]
    seen = {}
    forecasts = []
    for i, j, (token, glyph, anchor) in positions:
        if i < train_count:
            seen.setdefault((token, glyph), (i, j))
        elif anchor and (token, glyph) in seen:
            forecasts.append((i, j, anchor, token, glyph, seen[token, glyph]))
    return forecasts


def conflicts(rows):
    positions = [(i, j) for i, span in enumerate(rows) for j in range(len(span))]
    edges = []
    for u, v in combinations(positions, 2):
        left, right = rows[u[0]][u[1]], rows[v[0]][v[1]]
        if (left.token == right.token) != (left.glyph == right.glyph):
            edges.append((u, v))
    return edges


def via_conflicts(rows, train_count, floor):
    edges = conflicts(rows)
    explored = set()
    best, qualified, witness = None, None, None

    def visit(omitted):
        nonlocal best, qualified, witness
        if omitted in explored:
            return
        explored.add(omitted)
        size = len(omitted)
        if qualified is not None and size >= qualified:
            return
        occupied = {i for i, _ in omitted}
        eligible = None
        for pair in edges:
            if any(cell in omitted for cell in pair):
                continue
            options = tuple(cell for cell in pair if cell[0] not in occupied)
            if not options:
                return
            if eligible is None or len(options) < len(eligible):
                eligible = options
        if eligible is None:
            if best is None or size < best:
                best = size
            forecasts = score(rows, omitted, train_count)
            if len(forecasts) >= floor:
                qualified = size
                witness = {"erased": sorted(omitted), "forecasts": forecasts}
            return
        for cell in eligible:
            visit(omitted | {cell})

    visit(frozenset())
    if witness is not None:
        retained = [equation for i, span in enumerate(rows) for j, equation in enumerate(span)
                    if (i, j) not in witness["erased"]]
        chart = {r.token: r.glyph for r in retained}
        assert len(set(chart.values())) == len(chart)
        assert all(chart[r.token] == r.glyph for r in retained)
    return (best, qualified), witness


def local_choices(span):
    options = []
    for erase in (-1, *range(len(span))):
        keep = tuple(row for i, row in enumerate(span) if i != erase)
        text, encoded = zip(*[(row.token, row.glyph) for row in keep])
        if replay.signature(text) == replay.signature(encoded):
            options.append((int(erase >= 0), set(zip(text, encoded)), keep))
    return options


def via_join(rows, train_count, floor):
    choices = tuple(local_choices(span) for span in rows)
    best, qualified = None, None

    def visit(i, forward, inverse, trained, correct, cost):
        nonlocal best, qualified
        if qualified is not None and cost >= qualified:
            return
        if i == len(choices):
            if best is None or cost < best:
                best = cost
            if correct >= floor:
                qualified = cost
            return
        for erased, equations, keep in choices[i]:
            if any(forward.get(w, g) != g or inverse.get(g, w) != w for w, g in equations):
                continue
            next_forward = {**forward, **dict(equations)}
            next_inverse = {**inverse, **{g: w for w, g in equations}}
            next_train = trained if i >= train_count else trained | equations
            increment = 0 if i < train_count else sum(
                bool(row.anchor) and (row.token, row.glyph) in trained for row in keep)
            visit(i + 1, next_forward, next_inverse, next_train, correct + increment, cost + erased)

    visit(0, {}, {}, set(), 0, 0)
    return best, qualified


def tiny_oracle(rows, floor):
    any_min, qualified_min = [], []
    for omitted in product(*(range(-1, len(span)) for span in rows)):
        keep = [tuple(eq for i, eq in enumerate(span) if i != skip) for span, skip in zip(rows, omitted)]
        coded = f.join(keep)
        pair_count = len({(row.token, row.glyph) for row in coded})
        if pair_count != len({row.token for row in coded}) or pair_count != len({row.glyph for row in coded}):
            continue
        cost = sum(i >= 0 for i in omitted)
        any_min.append(cost)
        correct = sum(any((row.token, row.glyph) == (train.token, train.glyph)
                          for train in f.join(keep[:2])) for row in f.join(keep[2:]))
        if correct >= floor:
            qualified_min.append(cost)
    return min(any_min, default=None), min(qualified_min, default=None)


def run_tiny():
    categories = [0, 0]
    for i in range(96):
        rng = Random(TINY_SEED + i)
        rows = tuple(tuple(Equation(rng.choice("ABC"), rng.randrange(4), "anchor")
                           for _ in range(rng.randrange(2, 4))) for _ in range(4))
        route, _ = via_conflicts(rows, 2, 2)
        assert route == via_join(rows, 2, 2) == tiny_oracle(rows, 2)
        categories[0] += route[0] is not None
        categories[1] += route[1] is not None
    return categories


def controls(lengths, plans):
    cases = []
    for i, plan in enumerate(plans):
        base, _, _, _ = plant(lengths, plan, i + 100)
        rows = setting_rows(base, plan)
        unavailable = {eq.glyph for row in rows for eq in row} | {66}
        fresh = iter(g for g in range(83) if g not in unavailable)
        a, other_a = [span for span in plan.spans[3:] if span.formula == 0]
        c = next(span for span in plan.spans[6:] if span.formula == 2)
        training_b = next(span for span in plan.spans[:3] if span.formula == 1)
        held_b = next(span for span in plan.spans[3:] if span.formula == 1)
        positive = [list(body) for body in base]
        for span, j in ((a, 0), (c, -1), (training_b, -1)):
            j %= len(f.TOKENS[plan.mode][span.formula])
            positive[span.panel][span.start + j] = next(fresh)
        adverse = [body.copy() for body in positive]
        extra_span, indexes = (other_a, (0, 1)) if plan.mode else (held_b, (5, 7))
        for j in indexes:
            adverse[extra_span.panel][extra_span.start + j] = next(fresh)
        positive_menu, adverse_menu = (repair_menu(packet, plans) for packet in (positive, adverse))
        cases.append({"setting": i, "plant": [x[0] for x in positive_menu],
                      "adverse": [x[0] for x in adverse_menu]})
    return cases


def active_columns(plans):
    return sorted({i for plan in plans for span in plan.spans
                   for i in range(span.start, span.start + len(f.TOKENS[plan.mode][span.formula]))})


def column_shuffle(eyes, clocks, replica):
    rng = Random(COLUMN_SEED + replica)
    bodies = [list(body) for body in eyes]
    changed = set(clocks)
    max_attempts = 0
    movable = tuple(g for g in range(83) if g != 66)
    for clock in clocks:
        for trial in range(1, 257):
            permuted = list(movable)
            rng.shuffle(permuted)
            mapping = dict(zip(movable, permuted))
            mapping[66] = 66
            column = [mapping[body[clock]] for body in eyes]
            if any(g == body[clock - 1] or
                   (clock + 1 not in changed and g == body[clock + 1])
                   for g, body in zip(column, bodies)):
                continue
            for g, body in zip(column, bodies):
                body[clock] = g
            max_attempts = max(trial, max_attempts)
            break
        else:
            raise RuntimeError(f"Column shuffle capped at replicate {replica}, clock {clock}")
    return tuple(map(tuple, bodies)), max_attempts


def verify_columns(before, after, clocks):
    assert all(f.no_doubles(row) for row in after)
    unchanged = set(range(min(map(len, before)))) - set(clocks)
    for original, randomized in zip(before, after):
        assert [x for x, g in enumerate(original) if g == 66] == [x for x, g in enumerate(randomized) if g == 66]
        assert all(original[i] == randomized[i] for i in unchanged)
        assert original[max(clocks) + 1:] == randomized[max(clocks) + 1:]
    for i in clocks:
        assert replay.signature([body[i] for body in before]) == replay.signature([body[i] for body in after])


def repair_menu(bodies, plans, check_bodies=None):
    check_bodies = bodies if check_bodies is None else check_bodies
    outcomes = []
    for plan in plans:
        floor = (8, 4)[plan.mode]
        route, witness = via_conflicts(setting_rows(bodies, plan), 3, floor)
        assert route == via_join(setting_rows(check_bodies, plan), 3, floor), (plan, route)
        outcomes.append((route, witness))
    return outcomes


def run(started_utc):
    started = perf_counter()
    protocol = f.NOTE.read_text().split("### Follow-up A —", 1)[1].split("\n### Follow-up", 1)[0]
    protocol = protocol.split("\n## What was run", 1)[0].split("\n#### Outcome", 1)[0]
    csv = f.load_csv()
    physical, _ = replay.load_physical()
    assert csv == physical
    eyes, check_eyes = f.body_values(csv), replay.body_values(physical)
    plans = tuple(f.plans(csv))
    assert plans == tuple(replay.plans(physical))
    tiny = run_tiny()
    plants = controls(tuple(map(len, eyes)), plans)
    observed = repair_menu(eyes, plans, check_eyes)
    exact = [row["exact"] for row in menu(eyes, plans, check_eyes)]
    clocks = active_columns(plans)
    column, suffix = [], []
    for i in range(NULL_COUNT):
        packet, attempts = column_shuffle(eyes, clocks, i)
        verify_columns(check_eyes, packet, clocks)
        column.append({"attempts": attempts, "exact": [row["exact"] for row in menu(packet, plans)],
                       "repair": [x[0] for x in repair_menu(packet, plans)]})
        packet, _ = shuffle_suffix(eyes, i)
        replay.verify_shuffle(check_eyes, packet)
        suffix.append([x[0] for x in repair_menu(packet, plans)])
    positive = sum(case["plant"][case["setting"]][1] is not None for case in plants)
    adverse = sum(case["adverse"][case["setting"]][1] is not None for case in plants)
    repair_stat = any(route[1] is not None for route, _ in observed)
    denominator = 1 + NULL_COUNT
    tails = {"column_exact": [1 + sum(any(row["exact"]) >= any(exact) for row in column), denominator],
             "column_repair": [1 + sum(any(q is not None for _, q in row["repair"]) >= repair_stat
                                       for row in column), denominator],
             "suffix_repair": [1 + sum(any(q is not None for _, q in row) >= repair_stat
                                       for row in suffix), denominator]}
    result = {"started_utc": started_utc, "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
              "seeds": {"tiny": TINY_SEED, "column_shuffle": COLUMN_SEED},
              "tiny": tiny, "plant_true_calls": positive, "plant_adverse_calls": adverse,
              "plants": plants, "eye": observed, "eye_exact": exact, "column_clocks": clocks,
              "column_null": column, "suffix_null": suffix, "tails": tails,
              "elapsed_seconds": perf_counter() - started}
    (f.RESULTS / "repair.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print({"tiny": tiny, "plants": [positive, adverse], "observed": [x[0] for x in observed],
           "tails": tails, "seconds": result["elapsed_seconds"]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True)
    run(parser.parse_args().started_utc)
