"""Find a cyclic position orbit at the panel inventory lower bound."""

import argparse
from itertools import product
import json
from math import gcd
import resource
from time import process_time

from screen import RECIPES, RESULTS, graph_inputs, save
from split_start import BudgetReached, add_scaled, build_integers, checkpoint, transitions
from tagged_controls import focused
from tagged_decks import make_witness, solve_projected, tagged_data, value, verify_physical


def extended_gcd(a, b):
    old_r, r = a, b
    old_s, s = 1, 0
    old_t, t = 0, 1
    while r:
        quotient = old_r // r
        old_r, r = r, old_r - quotient * r
        old_s, s = s, old_s - quotient * s
        old_t, t = t, old_t - quotient * t
    assert old_s * a + old_t * b == old_r == gcd(a, b)
    return old_r, old_s, old_t


def one_congruence(row, forms, modulus):
    pivot, *tail = sorted(row)
    divisibility = row[pivot]
    changes = []
    for col in tail:
        other = row[col]
        divisor, a, b = extended_gcd(divisibility, other)
        changes.append((col, a, b, other // divisor, -divisibility // divisor))
        divisibility = divisor
    period = modulus // gcd(divisibility, modulus)
    forms[pivot] = {pivot: period} if period < modulus else {}
    for col, a, b, u, v in reversed(changes):
        left, right = forms[pivot], forms[col]
        forms[pivot], forms[col] = {}, {}
        add_scaled(forms[pivot], left, a, modulus)
        add_scaled(forms[pivot], right, u, modulus)
        add_scaled(forms[col], left, b, modulus)
        add_scaled(forms[col], right, v, modulus)


def modular_forms(rows, width, modulus, deadline=float("inf")):
    """Use unit pivots first, then handle zero or one remaining congruence exactly."""
    current = [{i: coeff % modulus for i, coeff in row.items() if coeff % modulus} for row in rows]
    current = [row for row in current if row]
    pivots = []
    while current:
        checkpoint(deadline)
        pivot, at = max(((i, -n) for n, row in enumerate(current) for i, c in row.items()
                         if gcd(c, modulus) == 1), default=(0, 0))
        if not pivot:
            break
        row = current.pop(-at)
        inverse = pow(row[pivot], -1, modulus)
        normalized = {i: coeff * inverse % modulus for i, coeff in row.items()}
        for other in current:
            if pivot in other:
                add_scaled(other, normalized, -other[pivot], modulus)
        current = [other for other in current if other]
        pivots.append((pivot, normalized))
    if len(current) > 1:
        return None, {"unit_pivots": len(pivots), "residual_congruences": len(current)}
    free = sorted(set(range(1, width + 1)) - {col for col, _ in pivots})
    forms = {col: {col: 1} for col in free}
    if current:
        one_congruence(current[0], forms, modulus)
    for col, row in reversed(pivots):
        expression = {}
        for i, coeff in row.items():
            if i != col:
                add_scaled(expression, forms[i], -coeff, modulus)
        forms[col] = expression
    for row in rows:
        expression = {}
        for i, coeff in row.items():
            add_scaled(expression, forms[i], coeff, modulus)
        assert not expression
    return forms, {"unit_pivots": len(pivots), "residual_congruences": len(current)}


def controls():
    settings = (
        (4, ({1: 2, 2: 2, 3: 2},)),
        (6, ({1: 2, 2: 3}, {1: 1, 3: -1})),
        (8, ({1: 4, 2: 4}, {1: 1, 2: -1, 3: 1})),
        (8, ({1: 4, 2: 4},)),
        (4, ({1: 2}, {2: 2})),
        (5, ({1: 1, 2: -1}, {2: 2, 3: 1})),
    )
    qualified = []
    for modulus, rows in settings:
        forms, stats = modular_forms(rows, 3, modulus)
        universe = tuple(product(range(modulus), repeat=3))
        literal = {coords for coords in universe if all(
            sum(v * coords[i - 1] for i, v in row.items()) % modulus == 0 for row in rows)}
        if forms is not None:
            generated = {tuple(value(forms[i], dict(enumerate(params, 1)), modulus) for i in range(1, 4))
                         for params in universe}
            assert generated == literal
        else:
            assert stats["residual_congruences"] > 1
        qualified.append({"modulus": modulus, "cases": len(universe), "solutions": len(literal),
                          "covered": forms is not None, **stats})
    return {"modular_controls": qualified, "physical": focused()["composite_orbit"]}


def run(name, scope):
    start = process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (200, 200))
    old = json.loads((RESULTS / f"{name}_{scope}_tagged.json").read_text())
    assert old["status"] == "FEASIBLE"
    words, rows, other_words, other_rows, graph = graph_inputs(name, scope)
    alphabet = tuple(sorted(set().union(*rows)))
    _, cards = tagged_data(rows)
    indices = {card: i for i, card in enumerate(cards, 1)}
    generators, _ = transitions(words, rows, cards, retag=True)
    gauges = [{indices[p, row[0]]: 1} for p, row in enumerate(rows)]
    deadline = start + 195
    lattice = build_integers(generators + gauges, deadline)
    basis = [row for row, _ in lattice.basis.values()]
    minimum = max(len(set(row)) for row in rows)
    attempts = []
    data = {"catalogue": name, "scope": scope, "lower_bound": minimum,
            "upper_bound": 83, "attempts": attempts, "checked_links": graph["direct_links"]}
    for m in range(minimum, 83):
        if process_time() >= deadline:
            data["capped"] = True
            break
        limit = min(deadline, process_time() + 20)
        attempt = {"modulus": m, "seed": old["seed"] + 100 + m}
        attempts.append(attempt)
        try:
            forms, reduction = modular_forms(basis, len(cards), m, limit)
            attempt.update(reduction)
            if forms is None:
                attempt["status"] = "UNSUPPORTED_RESIDUAL"
                continue
            forms = {card: forms[i] for card, i in indices.items()}
            coords, attempt["completion"] = solve_projected(forms, cards, m, attempt["seed"], limit)
            if coords is None:
                attempt["status"] = "UNKNOWN"
                continue
            witness = make_witness(words, rows, coords, m, alphabet)
            replay = verify_physical(witness, other_words, other_rows, alphabet)
            assert replay["reachable_orbit_size"] >= minimum
            data.update(upper_bound=replay["reachable_orbit_size"], witness=witness, replay=replay)
            attempt["status"] = "FEASIBLE"
            break
        except BudgetReached:
            attempt["status"] = "CAPPED"
    data["exact"] = data["upper_bound"] == minimum
    data["cpu_seconds"] = process_time() - start
    save(f"{name}_{scope}_orbit", data)
    print(name, scope, data["lower_bound"], data["upper_bound"], data["cpu_seconds"], data["attempts"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", *RECIPES))
    parser.add_argument("scope", nargs="?", choices=("all", "anchor"))
    args = parser.parse_args()
    if args.stage == "controls":
        data = controls()
        save("orbit_controls", data)
        print(data)
    else:
        run(args.stage, args.scope)


if __name__ == "__main__":
    main()
