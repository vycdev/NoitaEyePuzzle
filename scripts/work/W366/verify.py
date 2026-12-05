"""Replay saved physical witnesses and all 6,481 concrete conditional labelings."""

import argparse
import hashlib
import json
from collections import Counter
from fractions import Fraction
from time import perf_counter

import conditional as conditional
import damage
import formulas as f
import forecast
import replay


def load(name):
    return json.loads((f.RESULTS / f"{name}.json").read_text(encoding="utf-8"))


def exact_comparison(encoded, plain):
    pairs = set(zip(encoded, plain))
    assert len(set(encoded)) == len(pairs) == len(set(plain))
    key = dict(zip(plain, encoded))
    assert tuple(key[token] for token in plain) == tuple(encoded)


def retained_rows(check_eyes, plan, erased):
    rows, _ = damage.from_physical(check_eyes, plan)
    erased = {tuple(pair) for pair in erased}
    return rows, {(i, j): equation for i, row in enumerate(rows) for j, equation in enumerate(row)
                  if (i, j) not in erased}


def check_repair(receipt, plans, check_eyes):
    count, predictions = 0, 0
    for plan, (minima, witness) in zip(plans, receipt["eye"]):
        if witness is None:
            assert minima[1] is None
            continue
        erased = witness["erased"]
        assert len({i for i, _ in erased}) == len(erased) == minima[1]
        _, retained = retained_rows(check_eyes, plan, erased)
        plain, encoded = zip(*retained.values())
        exact_comparison(encoded, plain)
        training = {pair for (span, _), pair in retained.items() if span < 3}
        allowed_positions = {(i, j, name) for i, span in enumerate(plan.spans) if i >= 3
                             for j, name in f.anchor_cells(plan.mode, span.formula)
                             if (i, j) in retained and retained[i, j] in training}
        assert len(allowed_positions) == len(witness["forecasts"]) >= (8, 4)[plan.mode]
        for i, j, name, token, glyph, guide in witness["forecasts"]:
            assert (i, j, name) in allowed_positions
            assert guide[0] < 3 and retained[tuple(guide)] == (token, glyph) == retained[i, j]
        count += 1
        predictions += len(allowed_positions)
    return count, predictions


def check_damage(receipt, plans, check_eyes):
    count, predictions = 0, 0
    for plan, trial in zip(plans, receipt["eyes"]):
        witness = trial["both_and_floor_witness"]
        if witness is None:
            assert trial["both_and_floor_min"] is None
            continue
        rows, retained = retained_rows(check_eyes, plan, witness["erased"])
        _, runs = damage.from_physical(check_eyes, plan)
        coded = tuple(pair[1] for pair in retained.values())
        plain = tuple(pair[0] for pair in retained.values())
        exact_comparison(coded, plain)
        assert sum(map(len, rows)) - len(coded) == trial["both_and_floor_min"]
        observed, whole = 0, set()
        for run in runs:
            offsets = [tuple(j for j, name in f.anchor_cells(plan.mode, plan.spans[k].formula)
                             if name == run.family) for k in (run.train_span, run.held_span)]
            known = sum((run.train_span, t) in retained and (run.held_span, h) in retained and
                        retained[run.train_span, t] == retained[run.held_span, h]
                        for t, h in zip(*offsets))
            observed += known
            if known == len(run.text):
                whole.add((run.family, run.held_span))
        assert observed >= (8, 4)[plan.mode]
        assert all((anchor, witness[f"{anchor}_held_span"]) in whole for anchor in ("BI", "SHMAKH"))
        count += 1
        predictions += observed
    return count, predictions


def remainder_certificates(eyes, all_plans):
    counts = Counter()
    for plan in all_plans:
        layout = plan.layout
        if layout.mode and not layout.frame:
            continue
        training = [layout.spans[i] for i in plan.training]
        if not layout.mode:
            if any(span.formula == 2 for span in training):
                assert f.LITERALS[2][5:7] == "LL"
                counts["adjacent_LL"] += 1
                continue
            a, b = training
            assert a.start == b.start
            x, y = eyes[a.panel], eyes[b.panel]
            plaintext_a, plaintext_b = f.TOKENS[0][a.formula], f.TOKENS[0][b.formula]
            conflicts = [j for j, (u, v) in enumerate(zip(plaintext_a, plaintext_b))
                         if (u == v) != (x[a.start + j] == y[b.start + j])]
            assert conflicts
            counts["same_clock_letter_conflict"] += 1
            continue
        mismatched = False
        for i, _, donor, indexes in plan.predicted:
            if i != plan.omit:
                continue
            held, train = layout.spans[i], layout.spans[donor]
            assert held.start == train.start
            mismatched |= any(eyes[held.panel][held.start + j] != eyes[train.panel][train.start + j] for j in indexes)
        assert mismatched
        counts["seam_chunk_anchor_conflict"] += 1
    assert sum(counts.values()) == 54
    return dict(counts)


def direct_formula_qualification(eyes, head_plans):
    """Use only the first two clock partitions and all collisions in two-form training."""
    possible = []
    for i, plan in enumerate(head_plans):
        training = [plan.layout.spans[j] for j in plan.training]
        omitted = plan.layout.spans[plan.omit]
        if omitted.formula != 1:
            # AL in training would have to own the first clock, already assigned to BI.
            assert {span.formula for span in training} & {0, 2}
            assert eyes[training[0].panel][1] == eyes[training[1].panel][1]
            continue
        a = next(span for span in training if span.formula == 0)
        c = next(span for span in training if span.formula == 2)
        number_a, number_c = eyes[a.panel][2], eyes[c.panel][2]
        if number_a == number_c:
            continue
        # All first-clock BI forecasts already match. SHMAKH comes solely from A.
        targets_b = [span for j, span in enumerate(plan.layout.spans)
                     if j not in plan.training and span.formula == 1]
        early = eyes[omitted.panel][2] == number_a
        cross = early and all(eyes[span.panel][2] == number_a for span in targets_b)
        if early:
            possible.append((i, cross, number_c))
    assert [(i, cross) for i, cross, _ in possible] == [(1, False), (7, True)]
    assert len({glyph for _, _, glyph in possible}) == 1
    assert eyes[head_plans[7].layout.spans[2].panel][2] == possible[-1][-1]
    return possible


def enumerate_all(columns, head_layouts, head_plans):
    first, second, third = columns
    assert len(set(first)) == 1 and len(set(second)) == len(set(third)) == 2
    assert replay.signature(second) == replay.signature(third)
    assert conditional.MARKER not in f.join(columns)
    names = {glyph: 1 + i for i, glyph in enumerate(sorted(set(second)))}
    first, second = (0,) * len(first), tuple(names[g] for g in second)
    cache, outcomes_d, outcomes_c = {}, Counter(), Counter()
    for last in conditional.concrete_choices(third, second, 82):
        cols = first, second, last
        signature = replay.signature(f.join(cols))
        if signature not in cache:
            packet = tuple((conditional.MARKER,) + tuple(column[i] for column in cols)
                           for i in range(len(first)))
            cache[signature] = (forecast.count(packet, packet, head_plans),
                                conditional.decisions(cols, head_layouts, True))
        stage, repaired = cache[signature]
        outcomes_d[stage] += 1
        outcomes_c[sum(repaired)] += 1
    return outcomes_d, outcomes_c, len(cache)


def run(started_utc):
    started = perf_counter()
    protocol = f.NOTE.read_text().split("### Follow-up E —", 1)[1].split("\n### Follow-up", 1)[0]
    protocol = protocol.split("\n## What was run", 1)[0]
    physical, _ = replay.load_physical()
    csv = f.load_csv()
    assert csv == physical
    eyes, check_eyes = f.body_values(csv), replay.body_values(physical)
    assert eyes == check_eyes
    layouts = tuple(f.plans(csv))
    assert layouts == tuple(replay.plans(physical))
    all_plans = tuple(forecast.plan_menu(layouts))
    certificates = remainder_certificates(check_eyes, all_plans)
    head_layouts = tuple(plan for plan in layouts if plan.mode and not plan.frame)
    head = tuple(forecast.plan_menu(head_layouts))
    direct = direct_formula_qualification(check_eyes, head)
    columns = tuple(tuple(body[i] for body in check_eyes) for i in range(1, 4))
    d, c, patterns = enumerate_all(columns, head_layouts, head)
    denom = (82 - 1) ** 2 - (82 - 2)
    allowed = (82 - 3) * (82 - 2)
    assert d == {(0, 0, 0): denom - allowed, (2, 1, 0): allowed}
    assert {q: Fraction(n, denom) for q, n in c.items()} == {
        q: Fraction(*ratio) for q, ratio in load("conditional")["call_number_distribution"]}
    assert all(tuple(trial) in d for trial in load("forecast")["column"])
    assert all(sum(x[1] is not None for x in trial["repair"]) in c for trial in load("repair")["column_null"])
    replayed_a = check_repair(load("repair"), layouts, check_eyes)
    replayed_b = check_damage(load("damage"), layouts, check_eyes)
    data = {"started_utc": started_utc, "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
            "stages": sorted(d.items()), "repair_counts": sorted(c.items()), "legal_labelings": denom,
            "distinct_equality_patterns": patterns, "outside_head_certificates": certificates,
            "analytic_head_configurations": direct, "repair_witnesses_forecasts": replayed_a,
            "damage_witnesses_forecasts": replayed_b, "active_anchor_tail": [allowed, denom],
            "elapsed_seconds": perf_counter() - started}
    (f.RESULTS / "verify.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")
    print(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True)
    run(parser.parse_args().started_utc)
