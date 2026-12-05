"""Exact distribution for the same-clock matched null in the repaired menu."""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, permutations
from math import comb
from random import Random
from time import perf_counter

import formulas as f
import replay
from repair import setting_rows, via_conflicts, via_join

MARKER = 66
TINY_SEED = 3662266600


def fall(n, k):
    out = 1
    for i in range(k):
        out *= n - i
    return out


def blocks(column):
    return {g: tuple(i for i, current in enumerate(column) if current == g)
            for g in sorted(set(column))}


def quotient_extensions(column, previous, used, alphabet):
    groups = blocks(column)
    variable = [(g, {previous[i] for i in positions}) for g, positions in groups.items() if g != MARKER]
    if MARKER in groups and any(previous[i] == MARKER for i in groups[MARKER]):
        return
    bindings = {MARKER: MARKER}

    def visit(i, named, assigned):
        if i == len(variable):
            yield tuple(bindings[g] for g in column), named, fall(alphabet - used, named - used)
            return
        raw, forbidden = variable[i]
        for g in range(min(named + 1, alphabet)):
            if g in assigned or g in forbidden:
                continue
            bindings[raw] = g
            yield from visit(i + 1, max(named, g + 1), assigned | {g})

    yield from visit(0, used, set())


def quotient(columns, alphabet):
    states = {((), 0): Fraction(1)}
    for i, column in enumerate(columns):
        out = defaultdict(Fraction)
        for (prefix, used), probability in states.items():
            previous = prefix[-1] if i else (MARKER,) * len(column)
            extensions = list(quotient_extensions(column, previous, used, alphabet))
            valid = sum(multiplicity for _, _, multiplicity in extensions)
            assert valid > 0
            for labels, now_used, multiplicity in extensions:
                out[prefix + (labels,), now_used] += probability * Fraction(multiplicity, valid)
        assert sum(out.values()) == 1
        states = out
    return {prefix: probability for (prefix, _), probability in states.items()}


def concrete_choices(column, previous, alphabet):
    raw_names = sorted(set(column) - {MARKER})
    for drawn in permutations(range(alphabet), len(raw_names)):
        transform = dict(zip(raw_names, drawn))
        transform[MARKER] = MARKER
        values = tuple(transform[g] for g in column)
        if all(a != b for a, b in zip(previous, values)):
            yield values


def concrete_prefix(columns, alphabet):
    states = {(): Fraction(1)}
    for column in columns:
        out = {}
        for prefix, probability in states.items():
            previous = prefix[-1] if prefix else (MARKER,) * len(column)
            valid = list(concrete_choices(column, previous, alphabet))
            assert valid
            for labels in valid:
                out[prefix + (labels,)] = probability / len(valid)
        states = out
    return states


def law(states, measure):
    distribution = defaultdict(Fraction)
    for columns, probability in states.items():
        distribution[measure(columns)] += probability
    return dict(distribution)


def tiny():
    state_counts = [0, 0]

    def measure(cols):
        return sum(a == c for a, c in zip(cols[0], cols[2]))

    for i in range(48):
        rng = Random(TINY_SEED + i)
        width = 3 + i % 2
        columns = [(MARKER,) * width]
        for clock in range(1, 4):
            column = []
            for j, prior in enumerate(columns[-1]):
                options = [x for x in (0, 1, 2, 3, MARKER) if x != prior]
                choice = MARKER if clock == 2 and j == i % width else rng.choice(options)
                column.append(choice)
            columns.append(tuple(column))
        first = quotient(columns[1:], 4)
        second = concrete_prefix(columns[1:], 4)
        assert law(first, measure) == law(second, measure)
        state_counts[0] += len(first)
        state_counts[1] += len(second)
    return state_counts


def decisions(columns, layouts, both_routes):
    packet = tuple((MARKER,) + tuple(column[i] for column in columns) for i in range(len(columns[0])))
    calls = []
    for plan in layouts:
        rows = setting_rows(packet, plan)
        checked = via_join(rows, 3, 4)
        if both_routes:
            primary, _ = via_conflicts(rows, 3, 4)
            assert primary == checked
        calls.append(checked[1] is not None)
    return tuple(calls)


def interpolation(values, start, target):
    offset, result = target - start, 0
    tail = values[:]
    for i in range(len(values)):
        result += comb(offset, i) * tail[0]
        tail = [b - a for a, b in zip(tail, tail[1:])]
    return result


def label_counts(columns, layouts, alphabet, cache):
    # One common first-column class. By symmetry all second-column classes are
    # distinct names other than that first name, so choose fixed representatives.
    first = (0,) * len(columns[0])
    names = {g: i for i, g in enumerate(sorted(set(columns[1])), 1)}
    second = tuple(names[g] for g in columns[1])
    counts = Counter()
    for last in concrete_choices(columns[2], second, alphabet):
        output = first, second, last
        # This cache uses only the equality structure of each concrete triple.
        signature = replay.signature(f.join(output))
        if signature not in cache:
            cache[signature] = decisions(output, layouts, False)
        counts[cache[signature]] += 1
    return counts


def replay_interpolation(columns, layouts, exact):
    assert len(set(columns[0])) == 1 and MARKER not in f.join(columns)
    k = len(set(columns[2]))
    start = len(set(f.join(columns[:2]))) + k
    # First- and second-clock classes are disjoint after the no-double check,
    # including when they had been represented by the same label in the input.
    start = 1 + len(set(columns[1])) + k
    cache = {}
    training = [label_counts(columns, layouts, n, cache) for n in range(start, start + k + 1)]
    all_outcomes = {outcome for counts in training for outcome in counts} | set(exact)
    for palette in (start + k + 1, start + k + 2, 82):
        predicted = {outcome: interpolation([counts[outcome] for counts in training], start, palette)
                     for outcome in all_outcomes}
        if palette == 82:
            assert {outcome: Fraction(n, sum(predicted.values())) for outcome, n in predicted.items()
                    if n} == exact
        else:
            measured = label_counts(columns, layouts, palette, cache)
            assert Counter({outcome: n for outcome, n in predicted.items() if n}) == measured
    return {"start": start, "degree_bound": k, "verified_outside_fit": [start + k + 1, start + k + 2],
            "concrete_totals_in_fit": [sum(c.values()) for c in training],
            "last_column_concrete_total": sum(predicted.values()),
            "labelings_by_call_count": sorted(Counter({q: sum(n for outcome, n in predicted.items()
                                                              if sum(outcome) == q)
                                                       for q in range(7)}).items()),
            "last_column_concrete_outcome_counts": [(list(k), n) for k, n in sorted(predicted.items())]}


def forced_conflicts(eyes, plan):
    positions = [(i, j, span.panel, span.start + j, token, glyph)
                 for i, span in enumerate(plan.spans)
                 for j, (token, glyph) in enumerate(zip(*f.cells(eyes, plan, span)))]
    edges = []
    for left, right in combinations(positions, 2):
        i, j, panel, clock, token, glyph = left
        a, b, q, time, other, code = right
        if clock == time or MARKER in (glyph, code):
            if (glyph == code) != (token == other):
                edges.append(((i, j), (a, b)))
        elif panel == q and abs(clock - time) == 1 and token == other:
            edges.append(((i, j), (a, b)))
    return edges


def cover_feasible(edges):
    if not edges:
        return True
    for i, j in edges[0]:
        keep = [pair for pair in edges if (i, j) not in pair]
        # Other cells in the same span become forbidden endpoints.
        filtered = [tuple(endpoint for endpoint in pair if endpoint[0] != i) for pair in keep]
        if all(filtered) and cover_feasible(filtered):
            return True
    return False


def cover_feasible_by_domains(edges, lengths):
    domains = [set(range(-1, n)) for n in lengths]
    for pair in edges:
        if pair[0][0] == pair[1][0]:
            domains[pair[0][0]].intersection_update(j for _, j in pair)

    def visit(i, chosen):
        if i == len(domains):
            return True
        for candidate in domains[i]:
            target = chosen + [candidate]
            if any(u <= i and v <= i and target[u] != j and target[v] != k for (u, j), (v, k) in edges):
                continue
            if visit(i + 1, target):
                return True
        return False

    return visit(0, [])


def letter_certificates(eyes, check_eyes, layouts):
    receipts = []
    for plan in layouts:
        best = 0
        for a, b in combinations(plan.spans, 2):
            if a.formula == b.formula and a.start == b.start:
                _, x = f.cells(eyes, plan, a)
                _, y = f.cells(eyes, plan, b)
                best = max(best, sum(g != h for g, h in zip(x, y)))
        graph = forced_conflicts(eyes, plan)
        checked = forced_conflicts(check_eyes, plan)
        assert graph == checked
        lengths = [len(f.TOKENS[plan.mode][span.formula]) for span in plan.spans]
        feasible = cover_feasible(graph)
        assert feasible == cover_feasible_by_domains(checked, lengths)
        assert not feasible or best <= 2
        receipts.append({"max_aligned_repeat_mismatches": best, "invariant_edges": len(graph),
                         "invariant_allows_repair": feasible})
    return receipts


def seam_anchor_replays(eyes, plans):
    reuses = []
    for plan in plans:
        rows = setting_rows(eyes, plan)
        training = [(span.start + j, eq.token, eq.glyph) for span, row in zip(plan.spans[:3], rows[:3])
                    for j, eq in enumerate(row) if eq.anchor]
        held = [(span.start + j, eq.token, eq.glyph) for span, row in zip(plan.spans[3:], rows[3:])
                for j, eq in enumerate(row) if eq.anchor]
        for _, name, _ in held:
            assert all(i == j for i, a, _ in training for j, b, _ in held if a == name and b == name)
        reuses.append(sum(row in training for row in held))
    return reuses


def fraction_rows(masses):
    return [(label, [mass.numerator, mass.denominator]) for label, mass in sorted(masses.items())]


def run(started_utc):
    started = perf_counter()
    protocol = f.NOTE.read_text().split("### Follow-up C —", 1)[1].split("\n### Follow-up", 1)[0]
    protocol = protocol.split("\n## What was run", 1)[0].split("\n#### Outcome", 1)[0]
    raw_csv, (raw_physical, _) = f.load_csv(), replay.load_physical()
    eyes, check_eyes = f.body_values(raw_csv), replay.body_values(raw_physical)
    plans = tuple(f.plans(raw_csv))
    assert raw_csv == raw_physical and plans == tuple(replay.plans(raw_physical))
    tiny_states = tiny()
    head_plans = tuple(plan for plan in plans if plan.mode and not plan.frame)
    assert len(head_plans) == 6 and all(span.start == 1 for plan in head_plans for span in plan.spans)
    columns = tuple(tuple(body[i] for body in eyes) for i in (1, 2, 3))
    assert columns == tuple(tuple(body[i] for body in check_eyes) for i in (1, 2, 3))
    states = quotient(columns, 82)
    outcomes = law(states, lambda labels: decisions(labels, head_plans, True))
    polynomial = replay_interpolation(columns, head_plans, outcomes)
    letter = letter_certificates(eyes, check_eyes, tuple(plan for plan in plans if not plan.mode))
    seam = seam_anchor_replays(eyes, tuple(plan for plan in plans if plan.frame and plan.mode))
    whole = not any(row["invariant_allows_repair"] for row in letter) and all(count == 0 for count in seam)
    sample = json.loads((f.RESULTS / "repair.json").read_text())
    number_counts = defaultdict(Fraction)
    for output, mass in outcomes.items():
        number_counts[sum(output)] += mass
    for row in sample["column_null"]:
        calls = tuple(row["repair"][i][1] is not None for i in range(6, 12))
        assert calls in outcomes
        if whole:
            assert sum(calls) == sum(q is not None for _, q in row["repair"])
    result = {"started_utc": started_utc, "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
              "tiny_seed": TINY_SEED, "tiny_states": tiny_states,
              "eye_columns": columns, "quotient_states": len(states), "outcomes": fraction_rows(outcomes),
              "call_number_distribution": fraction_rows(number_counts),
              "any_call_probability": fraction_rows({"p": 1 - number_counts.get(0, 0)}),
              "per_head_setting": fraction_rows({i + 6: sum(mass for out, mass in outcomes.items() if out[i])
                                                  for i in range(6)}),
              "polynomial_audit": polynomial, "letter_certificates": letter, "seam_raw_reuses": seam,
              "covers_full_menu": whole, "sampled_counts_replayed": len(sample["column_null"]),
              "elapsed_seconds": perf_counter() - started}
    (f.RESULTS / "conditional.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print({k: result[k] for k in ("call_number_distribution", "covers_full_menu", "quotient_states",
                                 "elapsed_seconds")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True)
    run(parser.parse_args().started_utc)
