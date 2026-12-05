"""Check every smaller abelian read-orbit type for linear/coset obstructions."""

from collections import Counter, defaultdict
from itertools import product
from math import gcd, prod
from random import Random
from time import process_time

from classify import RESULTS, load, store, transitions, words_from_audit
from repair_audit import archive_eye
from split_start import add_scaled, checkpoint
from tagged_decks import make_witness, verify_physical


def prime_factors(number):
    factors = Counter()
    p = 2
    while p * p <= number:
        while number % p == 0:
            number //= p
            factors[p] += 1
        p += 1
    if number > 1:
        factors[number] += 1
    return factors


def partitions(total, maximum):
    if total == 0:
        yield ()
    for first in range(1, min(total, maximum) + 1):
        for tail in partitions(total - first, first):
            yield (first, *tail)


def group_types(order):
    menus = [tuple(tuple(p ** power for power in row) for row in partitions(e, e))
             for p, e in sorted(prime_factors(order).items())]
    return sorted({tuple(sorted(q for part in pieces for q in part)) for pieces in product(*menus)})


def chain_forms(equations, width, modulus, deadline=float("inf")):
    """Every pivot divides the residual matrix over a prime-power cyclic factor."""
    factors = prime_factors(modulus)
    assert len(factors) == 1
    p = next(iter(factors))
    divisor = [gcd(a, modulus) for a in range(modulus)]
    rows = [{v: c % modulus for v, c in raw.items() if c % modulus} for raw in equations]
    rows = [row for row in rows if row]
    pivots = []
    while rows:
        checkpoint(deadline)
        best, chosen, chosen_row = modulus, -1, -1
        for i, row in enumerate(rows):
            scale, pivot = min((divisor[c], -v) for v, c in row.items())
            if (scale, pivot) < (best, -chosen):
                best, chosen, chosen_row = scale, -pivot, i
        assert chosen_row >= 0
        equation = rows.pop(chosen_row)
        invert = pow(equation[chosen] // best, -1, modulus)
        equation = {v: c * invert % modulus for v, c in equation.items()}
        assert equation[chosen] == best and all(c % best == 0 for c in equation.values())
        for row in rows:
            if chosen in row:
                slope = row[chosen]
                assert slope % best == 0
                add_scaled(row, equation, -slope // best, modulus)
                assert chosen not in row
        rows = [row for row in rows if row]
        pivots.append((chosen, best, equation))
    pivot_indices = {v for v, _, _ in pivots}
    forms = {v: {v: 1} for v in range(1, width + 1) if v not in pivot_indices}
    for v, scale, row in reversed(pivots):
        expr = {v: modulus // scale} if scale > 1 else {}
        for other, coefficient in row.items():
            if other != v:
                add_scaled(expr, forms[other], -coefficient // scale, modulus)
        forms[v] = expr
    for equation in equations:
        expr = {}
        for v, c in equation.items():
            add_scaled(expr, forms[v], c, modulus)
        assert not expr
    assert p > 1 and len(forms) == width
    return forms, {"rank": len(pivots), "nonunit_pivots": sum(scale > 1 for _, scale, _ in pivots),
                  "pivot_divisors": dict(Counter(scale for _, scale, _ in pivots))}


def read_forms(audit, kept, q, deadline):
    words = words_from_audit(audit, kept)
    cards = tuple((p, glyph) for p, row in enumerate(audit.rows) for glyph in sorted(set(row)))
    glyph_index = {card: col for col, card in enumerate(cards, 1)}
    equations, _ = transitions(words, audit.rows, cards, retag=True)
    equations.extend({glyph_index[p, row[0]]: 1} for p, row in enumerate(audit.rows))
    forms, details = chain_forms(equations, len(cards), q, deadline)
    return {card: forms[col] for card, col in glyph_index.items()}, details


def action_prefix_forms(audit, kept, q, deadline):
    words = words_from_audit(audit, kept)
    names = {action: i for i, action in enumerate(sorted(set().union(*words)), 1)}
    equations, first = [], {}
    for p, (row, word) in enumerate(zip(audit.rows, words)):
        running = {}
        for t, (glyph, action) in enumerate(zip(row, word)):
            if t:
                add_scaled(running, {names[action]: 1}, 1, q)
            if (p, glyph) in first:
                delta = running.copy()
                add_scaled(delta, first[p, glyph], -1, q)
                if delta:
                    equations.append(delta)
            else:
                first[p, glyph] = running.copy()
    forms, details = chain_forms(equations, len(names), q, deadline)
    out = {}
    for card, raw in sorted(first.items()):
        out[card] = {}
        for action, coeff in raw.items():
            add_scaled(out[card], forms[action], coeff, q)
    return out, details


def quotient_key(form, modulus):
    return tuple(sorted((v, c % modulus) for v, c in form.items() if c % modulus))


def profile(factors, forms):
    """A bucket necessarily lies in one coset of dG for every assignment."""
    order = prod(factors)
    exponent = 1
    for modulus in factors:
        exponent = exponent * modulus // gcd(exponent, modulus)
    overloads = []
    for d in range(2, exponent + 1):
        if exponent % d:
            continue
        quotient = [gcd(q, d) for q in factors]
        capacity = order // prod(quotient)
        buckets = defaultdict(list)
        for card in forms[factors[0]]:
            key = tuple(quotient_key(forms[q][card], mod) for q, mod in zip(factors, quotient))
            buckets[card[0], key].append(card[1])
        for (panel, _), glyphs in buckets.items():
            if len(glyphs) > capacity:
                overloads.append((d, capacity, panel, tuple(sorted(glyphs))))
    return sorted(overloads)


def exhaustive(q, equations, width):
    forms, details = chain_forms(equations, width, q)
    variables = sorted(set().union(*(row.keys() for row in forms.values())))
    assert len(variables) <= width
    from_forms = set()
    for pick in product(range(q), repeat=len(variables)):
        parameters = dict(zip(variables, pick))
        from_forms.add(tuple(sum(c * parameters[v] for v, c in forms[i].items()) % q
                             for i in range(1, width + 1)))
    direct = {pick for pick in product(range(q), repeat=width)
              if all(sum(c * pick[v - 1] for v, c in row.items()) % q == 0 for row in equations)}
    assert from_forms == direct
    return len(direct), details["nonunit_pivots"]


def qualify():
    rng = Random(422082)
    cases = []
    for q in (4, 8, 9):
        for trial in range(25):
            factor = min(prime_factors(q)) if trial % 2 == 0 else 1
            equations = [{i: factor * rng.randrange(q) for i in (1, 2, 3)}
                         for _ in range(trial % 5)]
            cases.append(exhaustive(q, equations, 3))
    left, _ = exhaustive(2, [{1: 1, 2: -1}], 2)
    right, _ = exhaustive(4, [{1: 1, 2: -1}], 2)
    tuples = list(product(range(2), range(4)))
    direct = [pair for pair in product(tuples, repeat=2) if pair[0] == pair[1]]
    assert left * right == len(direct) == 8
    # The five even-valued positions of C8 cannot be injected into its four-site coset.
    forms = {8: {(0, g): {v: 2 for v in range(1, g + 1)} for g in range(5)}}
    assert (2, 4, 0, (0, 1, 2, 3, 4)) in profile((8,), forms)
    assert not any(d == 8 for d, *_ in profile((8,), forms))
    supported = {8: {(0, g): {v: 1 for v in range(1, g + 1)} for g in range(5)}}
    assert not profile((8,), supported)
    rows = ((0, 1, 2, 3, 4, 5, 6, 7), (0, 2, 1, 3, 5, 4, 7, 6))
    words = ((0,) * 8,) * 2
    coords = {(p, glyph): t for p, row in enumerate(rows) for t, glyph in enumerate(row)}
    witness = make_witness(words, rows, coords, 8, list(range(8)))
    assert verify_physical(witness, words, rows, list(range(8)))["reachable_orbit_size"] == 8
    return {"exhaustive_systems": len(cases), "nonunit_systems": sum(bool(n) for _, n in cases),
            "product_oracle_solutions": len(direct), "coset_controls": 2, "legal_reset_decks": 2}


def run():
    began = process_time()
    controls = qualify()
    deadline = began + 150
    audit, _ = archive_eye()
    frontier = load(RESULTS / "frontier.json")
    minimum = max(frontier["original_inventory"])
    menu = {n: group_types(n) for n in range(minimum, 83)}
    all_factors = sorted({q for types in menu.values() for g in types for q in g})
    masks = []
    for mask in frontier["combined_masks"]:
        kept = set(audit.columns) - set(mask)
        projected = {q: read_forms(audit, kept, q, deadline) for q in all_factors}
        forms = {q: result[0] for q, result in projected.items()}
        outcomes = []
        for n, types in menu.items():
            outcomes.extend((n, factors, profile(factors, forms)) for factors in types)
        masks.append({"mask": mask, "factor_stats": {q: result[1] for q, result in projected.items()},
                      "overloads": [(n, factors, reasons) for n, factors, reasons in outcomes if reasons],
                      "open_groups": [(n, factors) for n, factors, reasons in outcomes if not reasons]})
        print(mask, sum(bool(reasons) for _, _, reasons in outcomes), "obstructed group types", flush=True)
    search_time = process_time() - began
    replay_deadline = process_time() + 100
    replayed = 0
    for index, row in enumerate(masks):
        if index != 0 and not row["overloads"]:
            continue
        kept = set(audit.columns) - set(row["mask"])
        groups = [(n, factors) for n, factors, _ in row["overloads"]]
        if index == 0:
            groups.extend(row["open_groups"])
        relevant = sorted({q for _, factors in groups for q in factors})
        forms = {q: action_prefix_forms(audit, kept, q, replay_deadline)[0] for q in relevant}
        expected = {(n, factors): reasons for n, factors, reasons in row["overloads"]}
        for n, factors in groups:
            assert profile(factors, forms) == expected.get((n, factors), [])
            replayed += 1
    store(RESULTS / "smaller.json", {"controls": controls, "groups": menu, "masks": masks,
                                   "search_cpu": search_time,
                                   "replay_cpu": process_time() - began - search_time,
                                   "replayed_group_decisions": replayed})


if __name__ == "__main__":
    run()
