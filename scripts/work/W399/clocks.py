"""Finite-difference certificates for clocked literal W399 charts."""

from __future__ import annotations

import json
import random
from collections import Counter
from functools import lru_cache
from itertools import combinations
from math import comb
from time import perf_counter
from typing import NamedTuple

from scripts.work.W399 import homophones, screen as run

MOD = 83
LAWS = ("shared", "independent")


class System(NamedTuple):
    variables: tuple
    rows: dict
    relations: tuple


def scaled_subtract(target, factor, source, modulus):
    return [(x - factor * y) % modulus for x, y in zip(target, source)]


def difference_weights(order, modulus=MOD):
    return [(-1) ** (order - j) * comb(order, j) % modulus for j in range(order + 1)]


def chart_key(side, text, law):
    return tuple((side if law == "independent" else 0, c) for c in text)


@lru_cache(maxsize=None)
def compile_system(first, second, law, degree, training=False, modulus=MOD):
    words = first, second
    keys = [chart_key(side, word, law) for side, word in enumerate(words)]
    variables = tuple(sorted(set(keys[0] + keys[1])))
    cols = {key: i for i, key in enumerate(variables)}
    ys = tuple(part[:18] if training else part for part in keys)
    width = sum(map(len, ys))
    order = degree + 1
    weight = difference_weights(order, modulus)
    rows = {}
    relations = []
    offset = 0
    for cell_keys in ys:
        for start in range(len(cell_keys) - order):
            chart = [0] * len(variables)
            observed = [0] * width
            for j, value in enumerate(weight):
                k = start + j
                col = cols[cell_keys[k]]
                chart[col] = (chart[col] + value) % modulus
                observed[offset + k] = value
            for pivot in sorted(rows):
                factor = chart[pivot]
                if factor:
                    before, rhs = rows[pivot]
                    chart = scaled_subtract(chart, factor, before, modulus)
                    observed = scaled_subtract(observed, factor, rhs, modulus)
            lead = next((i for i, value in enumerate(chart) if value), None)
            if lead is None:
                relations.append(tuple((i, value) for i, value in enumerate(observed) if value))
            else:
                reciprocal = pow(chart[lead], -1, modulus)
                rows[lead] = ([x * reciprocal % modulus for x in chart], [y * reciprocal % modulus for y in observed])
        offset += len(cell_keys)
    return System(variables, rows, tuple(relations))


def obstruction(system, observations, modulus=MOD):
    for ordinal, terms in enumerate(system.relations):
        residual = sum(observations[i] * coef for i, coef in terms) % modulus
        if residual:
            return ordinal, residual
    return None


def degree_floor(words, law, observed):
    low, high = 0, 38
    while low < high:
        middle = (low + high) // 2
        if obstruction(compile_system(*words, law, middle), observed):
            low = middle + 1
        else:
            high = middle
    return low


def lagrange_nodes(degree, site, modulus=MOD):
    weights = []
    for j in range(degree + 1):
        numerator = denominator = 1
        for k in range(degree + 1):
            if k != j:
                numerator = numerator * (site - k) % modulus
                denominator = denominator * (j - k) % modulus
        weights.append(numerator * pow(denominator, -1, modulus) % modulus)
    return weights


def forecast(words, law, degree, observed):
    """Return only ranks forced by the complete teacher equations."""
    system = compile_system(*words, law, degree, training=True)
    if obstruction(system, observed):
        return None
    col = {key: i for i, key in enumerate(system.variables)}
    forecasts = []
    for side, word in enumerate(words):
        keys = chart_key(side, word, law)
        estimates = {}
        for site in range(18, 39):
            coefs = lagrange_nodes(degree, site)
            variables = [0] * len(col)
            right = [0] * 36
            variables[col[keys[site]]] = 1
            for j, coef in enumerate(coefs):
                variables[col[keys[j]]] = (variables[col[keys[j]]] - coef) % MOD
                right[18 * side + j] = coef
            for pivot in sorted(system.rows):
                before, rhs = system.rows[pivot]
                factor = variables[pivot]
                if factor:
                    variables = scaled_subtract(variables, factor, before, MOD)
                    right = scaled_subtract(right, -factor, rhs, MOD)
            if not any(variables):
                estimates[site] = sum(a * b for a, b in zip(right, observed)) % MOD
        forecasts.append(estimates)
    return forecasts


def unique_chart(system, observed, words, law):
    if len(system.rows) != len(system.variables):
        return None
    values = [0] * len(system.rows)
    for pivot in sorted(system.rows, reverse=True):
        coefs, weights = system.rows[pivot]
        inferred = sum(a * b for a, b in zip(weights, observed))
        inferred -= sum(coef * known for coef, known in zip(coefs, values))
        values[pivot] = inferred % MOD
    chart = dict(zip(system.variables, values))
    for side, word in enumerate(words):
        letters = {chart[key] for key in chart_key(side, word, law)}
        domain = set(word) if law == "independent" else set("".join(words))
        if law == "shared":
            letters = set(values)
        if len(letters) != len(domain):
            return False
    return chart


def exact_reencoding(words, law, level, chart, glyphs):
    for side, (word, tape) in enumerate(zip(words, glyphs)):
        letters = [chart[key] for key in chart_key(side, word, law)]
        corrections = [(value - letter) % MOD for value, letter in zip(tape[:level + 1], letters)]
        for index, (letter, rank) in enumerate(zip(letters, tape)):
            predicted = sum(a * b for a, b in zip(lagrange_nodes(level, index), corrections))
            if (predicted + letter) % MOD != rank:
                return False
    return True


def screen_cell(words, law, glyphs):
    all_values = glyphs[0] + glyphs[1]
    ceiling_obstruction = obstruction(compile_system(*words, law, 17), all_values)
    if ceiling_obstruction:
        return ceiling_obstruction, [], []
    teacher = glyphs[0][:18] + glyphs[1][:18]
    hits = []
    unresolved = []
    for degree in range(18):
        system = compile_system(*words, law, degree)
        if obstruction(system, all_values):
            continue
        predictions = forecast(words, law, degree, teacher)
        if not predictions or min(map(len, predictions)) < 5:
            continue
        if any(tape[i] != value for tape, leg in zip(glyphs, predictions) for i, value in leg.items()):
            continue
        chart = unique_chart(system, all_values, words, law)
        if chart is None:
            # The fixed local protocol does not select a chart in a many-solution space.
            unresolved.append(degree)
        elif chart and exact_reencoding(words, law, degree, chart, glyphs):
            hits.append({"degree": degree, "forecasts": list(map(len, predictions)),
                         "chart": [[side, letter, rank] for (side, letter), rank in chart.items()]})
    return None, hits, unresolved


def poly_value(coefficients, i):
    total = 0
    for coef in reversed(coefficients):
        total = (total * i + coef) % MOD
    return total


def make_controls(quotes, index):
    rng = random.Random(39920261208)
    ordered = homophones.ordered_quotes(quotes)
    for degree in (1, 2, 4, 8, 18, 24, 38):
        for ordinal in range(24 if degree < 18 else 8):
            order = run.ORDERS[ordinal % 2]
            direction = (ordinal // 2) % 2
            law = LAWS[(ordinal // 4) % 2]
            choice = rng.choice([key for key in index if key[1] == direction and key[2] == order])
            heads, tails = ordered[order]
            words = [head + tail for head, tail in zip(heads, tails)]
            charts = [dict(zip(run.ALPHABET, rng.sample(range(MOD), len(run.ALPHABET))))
                      for _ in range(2 if law == "independent" else 1)]
            if law == "shared":
                charts *= 2
            for _ in range(500):
                coefs = [[rng.randrange(MOD) for _ in range(degree)] + [rng.randrange(1, MOD)] for _ in range(2)]
                glyphs = [[(chart[c] + poly_value(clock, i)) % MOD for i, c in enumerate(word)]
                          for chart, clock, word in zip(charts, coefs, words)]
                if all(all(a != b for a, b in zip(tape, tape[1:])) for tape in glyphs):
                    break
            else:
                raise ValueError("Failed to draw a no-double clock plant within 500 attempts")
            full = glyphs[0] + glyphs[1]
            if obstruction(compile_system(*words, law, degree), full):
                raise ValueError("Legal planted clock received a finite-difference contradiction")
            changes = []
            if degree < 18:
                predictions = forecast(words, law, degree, glyphs[0][:18] + glyphs[1][:18])
                if predictions is None:
                    raise ValueError("Legal planted clock has inconsistent teachers")
                for side, (leg, tape) in enumerate(zip(predictions, glyphs)):
                    if any(tape[i] != rank for i, rank in leg.items()):
                        raise ValueError("False forecast on legal planted clock")
                    if len(leg) >= 5:
                        i = min(leg)
                        banned = {tape[i - 1], tape[i]}
                        if i + 1 < len(tape):
                            banned.add(tape[i + 1])
                        new_value = next(rank for rank in range(MOD) if rank not in banned)
                        damaged = [row.copy() for row in glyphs]
                        damaged[side][i] = new_value
                        if not obstruction(compile_system(*words, law, degree), damaged[0] + damaged[1]):
                            raise ValueError("A forced forecast mutation did not break full consistency")
                        changes.append((side, i, new_value))
            else:
                predictions = [{}, {}]
            yield {"key": choice, "degree": degree, "law": law, "charts": charts, "clocks": coefs,
                   "glyphs": glyphs, "predictions": predictions, "mutations": changes}


def packet(quotes, index, bodies, diagnostics=False):
    crib = {order: tuple(a + b for a, b in zip(*parts))
            for order, parts in homophones.ordered_quotes(quotes).items()}
    complete = []
    hits = {law: [] for law in LAWS}
    unresolved = 0
    certificates = {}
    for key, window in index.items():
        words = crib[key[2]]
        glyphs = homophones.tapes(window, bodies)
        rows = {}
        for law in LAWS:
            conflict, valid, unknown = screen_cell(words, law, glyphs)
            if diagnostics:
                degree = degree_floor(words, law, glyphs[0] + glyphs[1])
                rows[law] = {"least_linear_degree": degree, "deg17_obstruction": conflict,
                             "hits": valid, "unresolved": unknown}
                if conflict is not None:
                    field = f"{key[2]}/{law}"
                    certificates.setdefault(field, {})[conflict[0]] = compile_system(*words, law, 17).relations[conflict[0]]
            if valid:
                hits[law].append(key)
            unresolved += len(unknown)
        if diagnostics:
            complete.append({"key": key, "laws": rows})
    summary = {}
    for law, keys in hits.items():
        for order in run.ORDERS:
            same = [key for key in keys if key[2] == order]
            pair = next(([a, b] for a, b in combinations(same, 2)
                         if run.disjoint(index[a].spans, index[b].spans)), None)
            summary[f"{order}/{law}"] = {"score": int(bool(same)) + int(bool(pair)), "pairs": pair,
                                         "windows": len(same)}
    return summary, unresolved, complete, certificates


def main():
    start = perf_counter()
    quotes, atlas, bodies = run.read_quotes(), run.read_atlas(), run.read_csv()
    index = {window.key: window for window in homophones.geometry(atlas, {p: len(tape) for p, tape in bodies.items()})}
    controls_path = run.GENERATED / "clock_controls.json"
    controls = list(make_controls(quotes, index))
    run.write_json(controls_path, controls)
    summary, unresolved, complete, certificates = packet(quotes, index, bodies, diagnostics=True)
    rng = random.Random(399225308)
    others = [label for label in range(MOD) if label != 66]
    nulls = []
    for _ in range(399):
        permutation = dict(zip(others, rng.sample(others, len(others))))
        permutation[66] = 66
        relabeled = {panel: [permutation[value] for value in position] for panel, position in bodies.items()}
        comparison, ungraded, _, _ = packet(quotes, index, relabeled)
        nulls.append([run.menu_score(comparison), ungraded])
    match = max(summary[f"matched/{law}"]["score"] for law in LAWS)
    result = {"summary": summary, "unresolved_low_degree_rows": unresolved,
              "matched_inclusive_tail_numerator": 1 + sum(score >= match for score, _ in nulls),
              "matched_inclusive_tail_denominator": 400, "rows": complete, "certificates": certificates,
              "degree_floor_histograms": {law: dict(Counter(row["laws"][law]["least_linear_degree"] for row in complete))
                                          for law in LAWS},
              "nulls": nulls, "controls_checksum": run.digest(controls_path),
              "runtime_seconds": perf_counter() - start}
    run.write_json(run.OUT / "CLOCKS.json", result)
    print(json.dumps({key: value for key, value in result.items() if key not in ("rows", "certificates", "nulls")}))


if __name__ == "__main__":
    main()
