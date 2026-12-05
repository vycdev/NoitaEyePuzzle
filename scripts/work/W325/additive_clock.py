"""Exhaust fixed additive clocks using rates forced by repeated crib letters."""

import json
import random
from itertools import product
from time import perf_counter
from typing import NamedTuple

from scripts.work.W325 import fixed_clocks, replay, screen


MODULUS = 83
INVERSES = {k: pow(k, -1, MODULUS) for k in range(1, MODULUS)}


class HeadFit(NamedTuple):
    panel: str
    start: int
    rate: int
    corrected: tuple
    bindings: dict
    reverse: dict


def repeats(head, period):
    groups = {}
    links = []
    for i, letter in enumerate(head):
        key = (i % period, letter)
        if key in groups:
            j = groups[key]
            links.append((j, i, INVERSES[i - j]))
        else:
            groups[key] = i
    assert links
    return links


def shift(span, start, rate):
    return tuple((glyph - rate * i) % MODULUS
                 for i, glyph in enumerate(span, start))


def exhaustive_rates(glyphs, start, period, head_kernels):
    results = []
    for rate in range(MODULUS):
        corrected = shift(glyphs, start, rate)
        if all(fixed_clocks.head_kernel(corrected[k::period]) == expected
               for k, expected in enumerate(head_kernels)):
            results.append(rate)
    return results


def prepare(positions, bodies, head, period, verify=False):
    links = repeats(head, period)
    kernels = [fixed_clocks.head_kernel(head[k::period]) for k in range(period)]
    result = []
    rate_conflicts, collisions = 0, 0
    for panel, start in positions:
        raw = bodies[panel][start:]
        rates = {(raw[j] - raw[i]) * inv % MODULUS for i, j, inv in links}
        legal = []
        if len(rates) == 1:
            rate = rates.pop()
            corrected = shift(raw, start, rate)
            chart, _ = screen.bind(head, corrected, start, period)
            if chart is not None:
                reverse = {(phase, glyph): letter for (phase, letter), glyph in chart.items()}
                result.append(HeadFit(panel, start, rate, corrected, chart, reverse))
                legal.append(rate)
            else:
                collisions += 1
        else:
            rate_conflicts += 1
        if verify:
            assert exhaustive_rates(raw[:len(head)], start, period, kernels) == legal
    return tuple(result), rate_conflicts, collisions


def complete(fit, text, head_size, period):
    bindings = fit.bindings.copy()
    reverse = fit.reverse.copy()
    for i, (letter, glyph) in enumerate(zip(text, fit.corrected[head_size:]), head_size):
        phase = (fit.start + i) % period
        old_glyph = bindings.get((phase, letter))
        if old_glyph is not None:
            if old_glyph != glyph:
                return False
        else:
            if (phase, glyph) in reverse:
                return False
            bindings[phase, letter] = glyph
            reverse[phase, glyph] = letter
    return True


def grade(fits, head, tails, period):
    continuation = tuple(map("".join, tails))
    available = [tuple(v for v, text in enumerate(continuation)
                       if len(fit.corrected) >= len(head) + len(text)) for fit in fits]
    exact_legs = [tuple(i for i, (fit, allowed) in enumerate(zip(fits, available))
                        if v in allowed and complete(fit, text, len(head), period))
                  for v, text in enumerate(continuation)]
    triples = {}
    exact_triples = 0
    same_rate = 0
    for selected in product(*exact_legs):
        if len({fits[i].panel for i in selected}) != 3:
            continue
        exact_triples += 1
        same_rate += int(len({fits[i].rate for i in selected}) == 1)
        indices = tuple(sorted(selected))
        triples[indices] = tuple(order for order in screen.ORDERS
                                 if all(v in available[i] for i, v in zip(indices, order)))
    positions = tuple((fit.panel, fit.start) for fit in fits)
    active = tuple(sorted(triples.items()))
    layout = screen.Geometry(positions, active, len(active), {})
    prepared = ([fit.corrected for fit in fits], [fit.bindings for fit in fits], (), active)
    result = screen.grade(layout, prepared, head, tails, period)
    assert len(result["exact"]) == exact_triples
    return result, exact_legs, same_rate


def supplied_chart(rng, text, cross, start, period, rate):
    alphabet = sorted(set(text + cross))
    for _ in range(1000):
        charts = [dict(zip(alphabet, rng.sample(screen.LABELS, len(alphabet))))
                  for _ in range(period)]
        raw = [tuple((value + rate * t) % MODULUS
                     for t, value in enumerate(screen.encode(source, charts, start, period), start))
               for source in (text, cross)]
        if all(a != b for glyphs in raw for a, b in zip(glyphs, glyphs[1:])):
            return raw
    raise RuntimeError("additive-clock control sampling cap")


def control(case, lengths, head, tails, period, registered, rng):
    legs = fixed_clocks.choose_placement(lengths, head, tails, registered, rng)
    order = screen.ORDERS[case % 6]
    shared = case < 12
    if shared:
        rate = (0, 1, 41, 82)[case] if case < 4 else rng.randrange(MODULUS)
        rates = (rate,) * 3
    else:
        rates = tuple(rng.randrange(MODULUS) for _ in legs)
    fix = {}
    verified = 0
    for (panel, start), v, rate in zip(legs, order, rates):
        w = (v + 1 + (case // 6) % 2) % 3
        texts = (head + "".join(tails[v]), head + tails[v][0] + tails[w][1])
        a, b = supplied_chart(rng, *texts, start, period, rate)
        for text, glyphs in zip(texts, (a, b)):
            residual = tuple((glyph - t * rate) % MODULUS for t, glyph in enumerate(glyphs, start))
            verified += replay.read_exact(text, residual, period, start)
        fix[panel] = (start, a, b)
    positive, mixed = screen.carriers(rng, lengths, fix)
    return positive, mixed, legs, order, rates, verified


def controls(positions, lengths, registered, head, tails, period):
    rng = random.Random(3256000 + period)
    rows = []
    checked_cells = 0
    for case in range(24):
        a, b, legs, order, rates, n = control(case, lengths, head, tails, period, registered, rng)
        checked_cells += n
        grades = []
        for body in (a, b):
            fits, _, _ = prepare(positions, body, head, period)
            available = {(fit.panel, fit.start): fit.rate for fit in fits}
            assert [available[leg] for leg in legs] == list(rates)
            grades.append(grade(fits, head, tails, period)[0])
        passed = screen.is_true_winner(grades[0], {"legs": legs, "order": order})
        rows.append((passed, grades[1]["score"] > 0, grades[0]["score"], grades[1]["score"], rates))
    return dict(passed=sum(row[0] for row in rows), false_calls=sum(row[1] for row in rows),
                rows=rows, independent_literal_cells=checked_cells)


def audit_full_legs(fits, head, tails, period, frames, exact_legs):
    labels = [tuple(indices) for indices in exact_legs]
    total = 0
    for v, tail in enumerate(tails):
        text = head + "".join(tail)
        independent = []
        for i, fit in enumerate(fits):
            _, start, rate, residual, _, _ = fit
            if len(residual) < len(text):
                continue
            # Compare equality kernels, then replay each observed physical value.
            if any(fixed_clocks.head_kernel(text[p::period])
                   != fixed_clocks.head_kernel(residual[p:len(text):period]) for p in range(period)):
                continue
            independent.append(i)
            total += replay.read_exact(text, residual[:len(text)], period, start)
            actual = frames[fit.panel][start + 1:start + 1 + len(text)]
            assert all((g + rate * t) % MODULUS == tri["value"]
                       for t, (g, tri) in enumerate(zip(residual, actual), start))
        assert tuple(independent) == labels[v]
    return total


def main():
    started = perf_counter()
    base = json.loads((screen.OUT / "SCREEN.json").read_text(encoding="utf-8"))
    head, tails, _ = replay.book_text(base["source"])
    bodies, frames = replay.physical_data()
    lengths = {panel: len(body) for panel, body in bodies.items()}
    registered = {tuple(x[0]) for x in base["registrations"]}
    positions = fixed_clocks.all_positions(lengths, len(head) + min(sum(map(len, t)) for t in tails))
    results = []
    for period in fixed_clocks.PERIODS:
        positive = controls(positions, lengths, registered, head, tails, period)
        fits, wrong_rate, collisions = prepare(positions, bodies, head, period, verify=True)
        result, exact_legs, common_rate = grade(fits, head, tails, period)
        assert len(fits) + wrong_rate + collisions == len(positions)
        replayed = audit_full_legs(fits, head, tails, period, frames, exact_legs)
        rng = random.Random(3255000 + period)
        null = []
        for _ in range(399):
            decoy = screen.shuffle_tails(head, tails, rng, period)
            null.append(grade(fits, head, decoy, period)[0]["score"])
        p = (1 + sum(n >= result["score"] for n in null)) / (1 + len(null))
        row = dict(period=period, head_rate_conflicts=wrong_rate,
                   corrected_collisions=collisions, legal_heads=[x[:3] for x in fits],
                   exact_legs=[[fits[i][:3] for i in group] for group in exact_legs],
                   exact_cells_replayed=replayed, common_rate_triples=common_rate,
                   observed=result, null_scores=null, raw_tail=p,
                   corrected_tail=min(1., p * len(fixed_clocks.PERIODS)), controls=positive)
        results.append(row)
        print(period, len(fits), [len(g) for g in exact_legs], len(result["exact"]),
              positive["passed"], positive["false_calls"], flush=True)
    result = dict(positions=len(positions), independent_head_rates_checked=83 * len(positions)
                  * len(results), periods=results, wall_seconds=perf_counter() - started)
    screen.dump(screen.OUT / "ADDITIVE_CLOCK.json", result)
    print(result["wall_seconds"])


if __name__ == "__main__":
    main()
