"""Certify injectivity failures by exact affine plane covers in a small nullspace."""

import argparse
import json
import math
import resource
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations, product
from random import Random
from time import process_time

from commute_linear import (
    BudgetReached, Echelon, checkpoint, prefix_system, replay_deck, scalar_witness,
)
from commute_pack import components, value
from run_commute import (
    CATALOGUE_CPU, PRIME, RECIPES, RESULTS, TARGET, catalogue_inputs, eye_inputs, save,
)
from graph import action_words, build_graph, replay_incidence


def effective(forms, visible):
    used = tuple(i for i in range(1, len(next(iter(forms.values()))))
                 if any(forms[col][i] for col in visible))
    return tuple(tuple(forms[col][i] for i in (0, *used)) for col in visible), used


def normalized_pairs(forms, prime):
    differences = set()
    for first, second in combinations(forms, 2):
        diff = tuple((a - b) % prime for a, b in zip(first, second))
        pivot = next((coef for coef in reversed(diff[1:]) if coef), 0)
        if not pivot:
            if not diff[0]:
                return None
        else:
            scale = pow(pivot, -1, prime)
            differences.add(tuple(scale * c % prime for c in diff))
    return tuple(sorted(differences))


def choose_order(differences, dimension):
    supports = [tuple(i for i in range(dimension) if row[i + 1]) for row in differences]

    def profile(order):
        inverse = {col: i for i, col in enumerate(order)}
        last = Counter(max(inverse[col] for col in support) for support in supports)
        return (sum(last[i] for i in range(dimension - 2)),
                *tuple(last[i] for i in range(dimension - 2)), tuple(-i for i in order))

    return max(permutations(range(dimension)), key=profile)


@lru_cache(maxsize=200)
def plane_masks(slope, prime, transposed):
    masks = []
    for intercept in range(prime):
        if slope == prime:
            cells = ((intercept, v) for v in range(prime))
        else:
            cells = ((u, (slope * u + intercept) % prime) for u in range(prime))
        masks.append(sum(1 << (v * prime + u if transposed else u * prime + v) for u, v in cells))
    return tuple(masks)


def cover(forms, prime, transposed, deadline=float("inf")):
    dimension = len(forms[0]) - 1
    differences = normalized_pairs(forms, prime)
    assignment, counts = cover_differences(differences, dimension, prime, transposed, deadline)
    if assignment is not None:
        assert len({value(form, assignment, prime) for form in forms}) == len(forms)
    return assignment, counts


def cover_differences(differences, dimension, prime, transposed, deadline=float("inf")):
    counts = {"dimension": dimension, "possible_assignments": prime ** dimension}
    if differences is None:
        return None, {**counts, "forced_pair": True}
    if dimension < 2:
        checked = 0
        for assignment in product(range(prime), repeat=dimension):
            checked += 1
            if all(value(row, assignment, prime) for row in differences):
                return assignment, {**counts, "literal_assignments": checked}
        return None, {**counts, "literal_assignments": checked}

    order = choose_order(differences, dimension)
    head = dimension - 2
    restrictions = defaultdict(list)
    forbidden_lines = defaultdict(list)
    for row in differences:
        coeffs = tuple(row[i + 1] for i in order)
        last = next(i for i in range(dimension - 1, -1, -1) if coeffs[i])
        scale = -pow(coeffs[last], -1, prime)
        constant = scale * row[0] % prime
        if last < head:
            restrictions[last].append((constant, tuple((i, scale * c % prime)
                                                       for i, c in enumerate(coeffs[:last]) if c)))
        else:
            slope = scale * coeffs[-2] % prime if last == dimension - 1 else prime
            expression = (constant, *(scale * c % prime for c in coeffs[:head]), *([0] * (3 - head)))
            forbidden_lines[slope].append(expression)
    lines = []
    for slope, expressions in sorted(forbidden_lines.items(), key=lambda item: (-len(item[1]), item[0])):
        masks = plane_masks(slope, prime, transposed)
        for c, a, b, d in sorted(set(expressions)):
            lines.append((c, a, b, d, masks))
    counts.update({"coefficient_order": order, "head_only_constraints": sum(map(len, restrictions.values())),
                   "plane_constraints": len(lines), "blocked_heads": 0, "planes_checked": 0})

    full = (1 << (prime ** 2)) - 1
    coordinates = [0, 0, 0]

    def visit(depth):
        if depth == head:
            counts["planes_checked"] += 1
            if counts["planes_checked"] % 16 == 1:
                checkpoint(deadline)
            x, y, z = coordinates
            blocked = 0
            for c, a, b, d, masks in lines:
                blocked |= masks[(c + a * x + b * y + d * z) % prime]
                if blocked == full:
                    return None
            available = full ^ blocked
            first = (available & -available).bit_length() - 1
            row, col = divmod(first, prime)
            tail = (col, row) if transposed else (row, col)
            return (*coordinates[:head], *tail)
        checkpoint(deadline)
        forbidden = {(constant + sum(coordinates[i] * c for i, c in terms)) % prime
                     for constant, terms in restrictions[depth]}
        counts["blocked_heads"] += len(forbidden) * prime ** (head - depth - 1)
        for v in range(prime):
            if v not in forbidden:
                coordinates[depth] = v
                result = visit(depth + 1)
                if result is not None:
                    return result
        return None

    found = visit(0)
    if found is None:
        assert counts["blocked_heads"] + counts["planes_checked"] == prime ** head
        return None, counts
    assignment = [0] * dimension
    for col, coordinate in zip(order, found):
        assignment[col] = coordinate
    assert all(value(row, assignment, prime) for row in differences)
    return tuple(assignment), counts


def other_parameterization(words, rows, factor, cards, prime, deadline):
    """Project the independently reduced literal prefix row space onto the factor."""
    full, _, _ = prefix_system(words, rows, prime, deadline)
    variables = set(factor.forms)
    visible = sorted(variables - {0})
    system = Echelon(prime)
    for pivot, (row, _) in full.pivots.items():
        if pivot <= len(cards):
            system.insert({i: c for i, c in row.items() if i in variables})
    system.insert({visible[-2]: 1})
    system.insert({visible[-1]: 1, -1: prime - 1})
    free = sorted(variables - set(system.pivots))
    forms = {}
    for col in visible:
        residual, _ = system.reduce({col: 1})
        forms[col] = tuple(residual.get(i, 0) for i in (-1, *free))
    return effective(forms, visible)[0]


def controls():
    rng = Random(33380)
    cases = []
    for prime, dimension in product((3, 5, 7), range(5)):
        for _ in range(4):
            cases.append((prime, ((0, *([0] * dimension)), (1, *([0] * dimension)),
                                  *(tuple(rng.randrange(prime) for _ in range(dimension + 1))
                                    for _ in range(prime - 2)))))
    cases.append((5, ((0, 0), (1, 0), (0, 1), (1, 1), (2, 3))))
    counts = Counter()
    for prime, forms in cases:
        d = len(forms[0]) - 1
        expected = any(len({value(form, params, prime) for form in forms}) == len(forms)
                       for params in product(range(prime), repeat=d))
        for transposed in (False, True):
            got, _ = cover(forms, prime, transposed)
            assert (got is not None) == expected
        counts["injective" if expected else "excluded"] += 1
    return counts


def singleton_lift(factors, chosen, active, assignment, cards, prime):
    effective_assignment = dict(zip(active, assignment))
    full_dimension = len(next(iter(chosen.forms.values()))) - 1
    coefficients = tuple(effective_assignment.get(i, 0) for i in range(1, full_dimension + 1))
    values = {var: value(form, coefficients, prime) for var, form in chosen.forms.items()}
    occupied = {value for var, value in values.items() if var}
    leftovers = iter(sorted(set(range(prime)) - occupied))
    for other in factors:
        if other is chosen:
            continue
        assert len(other.forms) == 1
        var = next(iter(other.forms))
        values[var] = next(leftovers) if var else 0
    assert len(values) == len(cards) + 1
    return [values[i] for i in range(len(values))]


def run_scope(framed, csv, patterns, scope, pattern_result, packing_result, deadline):
    maximum = pattern_result["collision_free_maximum"]
    if packing_result.get("already_witnessed", packing_result.get("witnessed_lower_bound")) == maximum:
        return {"already_witnessed": maximum}
    rows = tuple(row[1:] for row in framed)
    other_rows = tuple(row[1:] for row in csv)
    cards = sorted(set().union(*rows))
    menu = []
    for subset in pattern_result["collision_free_maxima"]:
        checkpoint(deadline)
        selected = tuple(patterns[i] for i in subset)
        graph = build_graph(framed, selected, scope, TARGET, False)
        incidence = replay_incidence(csv, selected, scope, TARGET, False)
        assert graph.labels == incidence.labels and graph.components[TARGET] == (TARGET,)
        words = action_words(framed, graph.labels)
        other_words = action_words(csv, incidence.labels)
        factors = components(words, rows, cards, PRIME)
        chosen = max(factors, key=lambda component: (len(set(component.forms) - {0}), -min(component.forms)))
        visible = sorted(set(chosen.forms) - {0})
        forms, active = effective(chosen.forms, visible)
        menu.append((len(active), tuple(subset), factors, chosen, forms, active, words, other_words))
    attempts = []
    data = {"upper_before": maximum, "attempts": attempts}
    for d, subset, factors, chosen, forms, active, words, other_words in sorted(menu):
        attempt = {"patterns": subset, "visible_glyphs": len(forms), "dimension": d, "status": "UNKNOWN"}
        attempts.append(attempt)
        if d > 5:
            attempt["above_dimension_limit"] = True
            continue
        start = process_time()
        try:
            primary, first = cover(forms, PRIME, False, min(deadline, start + 140))
            attempt["primary"] = first
            if primary is not None:
                if all(len(comp.forms) == 1 for comp in factors if comp is not chosen):
                    lifted = singleton_lift(factors, chosen, active, primary, cards, PRIME)
                    witness = scalar_witness(lifted, cards, words, rows, PRIME)
                    attempt.update({"status": "FEASIBLE", "witness": witness,
                                    "replay": replay_deck(witness, other_words, other_rows, PRIME)})
                    data["maximum_feasible"] = maximum
                    break
                attempt["factor_injective"] = True
            else:
                replay_deadline = min(deadline, process_time() + 140)
                alternative = other_parameterization(other_words, other_rows, chosen, cards, PRIME,
                                                       replay_deadline)
                assert len(alternative[0]) - 1 == d
                found, second = cover(alternative, PRIME, True, replay_deadline)
                assert found is None
                attempt.update({"status": "EXHAUSTED", "independent": second})
        except BudgetReached:
            attempt["capped"] = True
        attempt["cpu_seconds"] = process_time() - start
    if all(attempt["status"] == "EXHAUSTED" for attempt in attempts):
        data["new_upper_bound"] = maximum - 1
    return data


def run_catalogue(catalogue):
    start = process_time()
    previous = {suffix: json.loads((RESULTS / f"{catalogue}{suffix}.json").read_text())
                for suffix in ("", "_short", "_intervals", "_patterns", "_integer", "_packing", "_connectivity")}
    remaining = math.floor(CATALOGUE_CPU - sum(item["cpu_seconds"] for item in previous.values()))
    resource.setrlimit(resource.RLIMIT_CPU, (remaining, remaining))
    deadline = start + remaining - 30
    data = {"catalogue": catalogue, "scopes": {}, "capped": False}
    try:
        framed, csv = eye_inputs()
        _, _, _, patterns, _ = catalogue_inputs(framed, csv, catalogue)
        for scope in ("all", "anchor"):
            checkpoint(deadline)
            data["scopes"][scope] = run_scope(framed, csv, patterns, scope,
                                              previous["_patterns"]["scopes"][scope],
                                              previous["_packing"]["scopes"][scope], deadline)
    except BudgetReached:
        data["capped"] = True
    data["cpu_seconds"] = process_time() - start
    save(f"{catalogue}_cover", data)
    print(catalogue, {key: [(i["dimension"], i["status"]) for i in val.get("attempts", [])]
                      for key, val in data["scopes"].items()}, data["cpu_seconds"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "september_100_3", "constructive_100_2"))
    stage = parser.parse_args().stage
    if stage == "controls":
        save("cover_controls", controls())
    else:
        run_catalogue(stage)
