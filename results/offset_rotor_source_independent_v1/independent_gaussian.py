"""Independent sparse GF(p) source-window necessary checker.

This module does not import the producer's weighted-union-find code. A row is
built for every literal equation X[c_i] - Q[p_i] = i (mod p), reduced by sparse
Gaussian elimination, then back-substituted to find all same-type equalities
forced in every solution. Cross-component injectivity is not solved.
"""
from __future__ import annotations

from itertools import permutations, product
from math import prod
import json
from pathlib import Path


def _forms(cipher, plain, mod):
    if len(cipher) != len(plain):
        return None
    labels = []
    for kind, seq in (("x", cipher), ("q", plain)):
        for value in seq:
            name = (kind, value)
            if name not in labels:
                labels.append(name)
    col = {name: j for j, name in enumerate(labels)}
    pivots = {}
    for i, (c, q) in enumerate(zip(cipher, plain)):
        row = {col[("x", c)]: 1, col[("q", q)]: -1 % mod}
        rhs = i % mod
        while row:
            pivot = min(row)
            if pivot not in pivots:
                inv = pow(row[pivot], -1, mod)
                row = {j: (v * inv) % mod for j, v in row.items() if v % mod}
                rhs = rhs * inv % mod
                pivots[pivot] = (row, rhs)
                break
            basis, brhs = pivots[pivot]
            factor = row[pivot]
            for j, v in basis.items():
                nv = (row.get(j, 0) - factor * v) % mod
                if nv:
                    row[j] = nv
                else:
                    row.pop(j, None)
            rhs = (rhs - factor * brhs) % mod
        else:
            if rhs:
                return None
    free = [j for j in range(len(labels)) if j not in pivots]
    forms = {j: (0, {j: 1}) for j in free}
    for pivot in sorted(pivots, reverse=True):
        row, rhs = pivots[pivot]
        constant = rhs
        coeffs = {}
        for j, value in row.items():
            if j == pivot:
                continue
            if j not in forms:
                raise AssertionError("non-echelon row encountered")
            cst, terms = forms[j]
            constant = (constant - value * cst) % mod
            for free_col, coefficient in terms.items():
                nv = (coeffs.get(free_col, 0) - value * coefficient) % mod
                if nv:
                    coeffs[free_col] = nv
                else:
                    coeffs.pop(free_col, None)
        forms[pivot] = (constant % mod, coeffs)
    return labels, forms


def analyze(cipher, plain, mod=83):
    """Return exact linear consistency and forced same-type collisions.

    This is a necessary test for an injective X and Q. It does not search free
    offsets across components to establish global injective feasibility.
    """
    result = _forms(cipher, plain, mod)
    if result is None:
        return {"consistent": False, "forced_collisions": [], "necessary_compatible": False}
    labels, forms = result
    collisions = []
    for i, left in enumerate(labels):
        for right in labels[i + 1:]:
            if left[0] == right[0] and forms[labels.index(left)] == forms[labels.index(right)]:
                collisions.append([list(left), list(right)])
    return {
        "consistent": True,
        "forced_collisions": collisions,
        "necessary_compatible": not collisions,
        "variables": len(labels),
    }


def _exact_injective(cipher, plain, p):
    """Tiny full assignment oracle; only used for p=5 synthetic sequences."""
    if len(cipher) != len(plain):
        return False
    cs = list(dict.fromkeys(cipher))
    ps = list(dict.fromkeys(plain))
    if len(cs) > p or len(ps) > p:
        return False
    for xv in permutations(range(p), len(cs)):
        x = dict(zip(cs, xv))
        for qv in permutations(range(p), len(ps)):
            q = dict(zip(ps, qv))
            if all((x[c] - q[v]) % p == i % p for i, (c, v) in enumerate(zip(cipher, plain))):
                return True
    return False


def synthetic_controls():
    p = 5
    checked = exact_yes = necessary_yes = relaxed_false_positive = 0
    for n in range(1, 6):
        for c in product((0, 1), repeat=n):
            for q in product((0, 1), repeat=n):
                exact = _exact_injective(c, q, p)
                result = analyze(c, q, p)
                checked += 1
                exact_yes += int(exact)
                necessary_yes += int(result["necessary_compatible"])
                relaxed_false_positive += int(result["necessary_compatible"] and not exact)
                if exact and not result["necessary_compatible"]:
                    raise AssertionError(("false rejection", c, q, result))

    # A planted exact witness with X_c=c and injective Q passes.
    qvals = {0: 10, 1: 20, 2: 30}
    plain = [0, 1, 0, 2]
    cipher = [(i + qvals[pv]) % 83 for i, pv in enumerate(plain)]
    positive = analyze(cipher, plain, 83)
    assert positive["necessary_compatible"] and not positive["forced_collisions"]

    # A four-edge cycle has inconsistent index differences.
    cycle = analyze([0, 1, 1, 0], [0, 0, 1, 1], 83)
    assert not cycle["consistent"]

    # Same plaintext at positions 0 and 83 forces X[0] = X[1] mod 83.
    collision_cipher = [0] + list(range(2, 84)) + [1]
    collision_plain = [0] * len(collision_cipher)
    collision = analyze(collision_cipher, collision_plain, 83)
    assert collision["consistent"]
    assert [list(("x", 0)), list(("x", 1))] in collision["forced_collisions"] or \
        [list(("x", 1)), list(("x", 0))] in collision["forced_collisions"]
    assert not collision["necessary_compatible"]

    # Symmetric case: repeated cipher at positions 0 and 83 forces Q[0]=Q[1].
    q_collision_cipher = [0] + list(range(2, 84)) + [0]
    q_collision_plain = [0] * 83 + [1]
    q_collision = analyze(q_collision_cipher, q_collision_plain, 83)
    assert q_collision["consistent"]
    assert [list(("q", 0)), list(("q", 1))] in q_collision["forced_collisions"] or \
        [list(("q", 1)), list(("q", 0))] in q_collision["forced_collisions"]
    assert not q_collision["necessary_compatible"]

    return {
        "oracle_modulus": p,
        "oracle_cases": checked,
        "oracle_exact_injective_witnesses": exact_yes,
        "necessary_checker_survivors": necessary_yes,
        "relaxed_false_positives_vs_full_injective_oracle": relaxed_false_positive,
        "positive_witness": "passed",
        "inconsistent_cycle": "rejected",
        "forced_same_type_collision": "rejected",
        "forced_plaintext_coordinate_collision": "rejected",
        "scope": "linear consistency plus forced same-type collisions; global injectivity across disconnected components is not established"
    }


if __name__ == "__main__":
    print(json.dumps(synthetic_controls(), sort_keys=True, indent=2))
