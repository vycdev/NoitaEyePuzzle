#!/usr/bin/env python3
"""Exact tiny checks for a fixed-key, depth-one recency channel likelihood."""
from __future__ import annotations

import itertools
import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Sequence


def require(ok: bool, message: str) -> None:
    if not ok:
        raise RuntimeError(message)


def pool_counts(mapping: Sequence[int]) -> dict[int, int]:
    counts: dict[int, int] = {}
    for symbol in mapping:
        counts[symbol] = counts.get(symbol, 0) + 1
    return counts


def sequence_probability(plain_bodies: list[list[int]], cipher_bodies: list[list[int]],
                         mapping: Sequence[int]) -> Fraction:
    """P(C|P,map) for uniform legal transitions, with memory reset per body."""
    if len(plain_bodies) != len(cipher_bodies):
        raise ValueError("body count mismatch")
    m = pool_counts(mapping)
    prob = Fraction(1, 1)
    for plain, cipher in zip(plain_bodies, cipher_bodies):
        if len(plain) != len(cipher):
            raise ValueError("body length mismatch")
        last: dict[int, int] = {}
        for p, c in zip(plain, cipher):
            size = m.get(p, 0)
            if size == 0 or c >= len(mapping) or mapping[c] != p:
                return Fraction(0, 1)
            if p not in last:
                prob *= Fraction(1, size)
            else:
                if size <= 1 or c == last[p]:
                    return Fraction(0, 1)
                prob *= Fraction(1, size - 1)
            last[p] = c
    return prob


def closed_form_probability(plain_bodies: list[list[int]], cipher_bodies: list[list[int]],
                            mapping: Sequence[int]) -> Fraction:
    m = pool_counts(mapping)
    value = Fraction(1, 1)
    for plain, cipher in zip(plain_bodies, cipher_bodies):
        counts: dict[int, int] = {}
        last: dict[int, int] = {}
        for p, c in zip(plain, cipher):
            size = m.get(p, 0)
            if size == 0 or mapping[c] != p:
                return Fraction(0, 1)
            if p in last and (size <= 1 or last[p] == c):
                return Fraction(0, 1)
            last[p] = c
            counts[p] = counts.get(p, 0) + 1
        for p, n in counts.items():
            size = m[p]
            if size == 1 and n > 1:
                return Fraction(0, 1)
            value *= Fraction(1, size) * (Fraction(1, size - 1) ** (n - 1) if n > 1 else 1)
    return value


def enumerate_all(plain_bodies: list[list[int]], mapping: Sequence[int]) -> tuple[Fraction, int, int]:
    total_positions = sum(map(len, plain_bodies))
    alphabet_size = len(mapping)
    mass = Fraction(0, 1)
    positive = 0
    for flat in itertools.product(range(alphabet_size), repeat=total_positions):
        at = 0
        c_bodies = []
        for body in plain_bodies:
            c_bodies.append(list(flat[at:at + len(body)]))
            at += len(body)
        p = sequence_probability(plain_bodies, c_bodies, mapping)
        mass += p
        positive += p > 0
    return mass, positive, alphabet_size ** total_positions


def failure_outcome_mass(plain_bodies: list[list[int]], mapping: Sequence[int]) -> Fraction:
    """Mass assigned to FAIL when a class pool is empty or exhausted."""
    m = pool_counts(mapping)
    for body in plain_bodies:
        counts: dict[int, int] = {}
        for p in body:
            counts[p] = counts.get(p, 0) + 1
        if any(m.get(p, 0) == 0 or (m[p] == 1 and n > 1) for p, n in counts.items()):
            return Fraction(1, 1)
    return Fraction(0, 1)


def main() -> int:
    if sys.flags.optimize != 0:
        raise RuntimeError("optimized Python disables intended controls")
    # Fixed two-class, three-label pool; body reset is part of the model.
    mapping = [0, 0, 1]
    plain = [[0, 1, 0], [1, 0]]
    mass, positive_sequences, total_sequences = enumerate_all(plain, mapping)
    require(mass == 1, "enumerated probability does not normalize for fixed encodable plaintext")
    m = pool_counts(mapping)
    expected = Fraction(1, 1)
    for body in plain:
        counts: dict[int, int] = {}
        for p in body:
            counts[p] = counts.get(p, 0) + 1
        for p, n in counts.items():
            expected *= Fraction(1, m[p]) * (Fraction(1, m[p] - 1) ** (n - 1) if n > 1 else 1)
    # Every sequence with positive probability has this same product likelihood.
    first_valid = [[0, 2, 1], [2, 0]]
    first_probability = sequence_probability(plain, first_valid, mapping)
    require(first_probability == expected, "closed form differs from eventwise channel probability")
    checked = 0
    for flat in itertools.product(range(len(mapping)), repeat=sum(map(len, plain))):
        at = 0
        c_bodies = []
        for body in plain:
            c_bodies.append(list(flat[at:at + len(body)]))
            at += len(body)
        require(sequence_probability(plain, c_bodies, mapping)
                == closed_form_probability(plain, c_bodies, mapping),
                "eventwise and closed-form probabilities differ")
        checked += 1

    # Recency is per plaintext class and resets at each body boundary.
    reset_map = [0, 0]
    reset_plain, reset_cipher = [[0], [0]], [[0], [0]]
    reset_probability = sequence_probability(reset_plain, reset_cipher, reset_map)
    joined_probability = sequence_probability([[0, 0]], [[0, 0]], reset_map)
    require(reset_probability == Fraction(1, 4) and joined_probability == 0,
            "per-body memory-reset control failed")
    illegal_same_class = sequence_probability([[0, 0]], [[0, 0]], mapping)
    require(illegal_same_class == 0, "same-class immediate repeat should have zero probability")

    # An exhausted singleton pool or absent class is a failure outcome, not a
    # ciphertext with an invented denominator.
    singleton_map = [0]
    singleton_plain = [[0, 0]]
    singleton_mass, singleton_positive, singleton_total = enumerate_all(singleton_plain, singleton_map)
    singleton_failure = failure_outcome_mass(singleton_plain, singleton_map)
    absent_failure = failure_outcome_mass([[1]], singleton_map)
    require(singleton_mass == 0 and singleton_positive == 0 and singleton_failure == 1,
            "singleton exhaustion failure control failed")
    require(absent_failure == 1, "empty class-pool failure control failed")

    result = {
        "schema": "recency-channel-likelihood-review-v1",
        "status": "PASS_SYNTHETIC_MATH_CHECKS",
        "fixed_key_likelihood": "P(C|P,map)=product over bodies/classes of 1/m_s for the first occurrence and 1/(m_s-1) for each later occurrence, provided every emitted label maps to s and each later label differs from the prior label for s; otherwise probability 0.",
        "formula_log": "-sum_{b,s:n_bs>0}[log(m_s)+(n_bs-1)log(m_s-1)] for encodable P and recency-legal C; m_s=1,n_bs>1 or m_s=0,n_bs>0 means failure/probability 0.",
        "brute_enumeration": {"cipher_alphabet_size": 3, "mapping": mapping,
            "plain_bodies": plain, "m_by_class": m, "enumerated_sequences": total_sequences,
            "positive_probability_sequences": positive_sequences,
            "sum_probability_over_cipher_sequences": str(mass),
            "eventwise_closed_form_comparisons": checked,
            "closed_form_example_probability": str(expected)},
        "reset_control": {"separate_body_probability": str(reset_probability),
            "joined_body_probability_for_same_emissions": str(joined_probability)},
        "impossible_pool_controls": {"singleton_pool_repeated_class": {
            "successful_ciphertext_mass": str(singleton_mass), "successful_sequences": singleton_positive,
            "enumerated_cipher_sequences": singleton_total, "failure_outcome_mass": str(singleton_failure)},
            "absent_plaintext_class_failure_outcome_mass": str(absent_failure)},
        "assumptions_and_caveats": [
            "Uniform selection among all labels in the mapped pool on first use and all labels except the previous label on later uses is an extra stochastic assumption; legality alone specifies only zero-probability forbidden repeats.",
            "m_s counts the full ciphertext-label pool in the fixed map domain. If the model instead conditions on observed-label coverage or excludes unobserved labels, the normalization and m_s values change.",
            "If conditioning on successful encoding or coverage, use the corresponding map-dependent normalizer; unencodable plaintext has a failure outcome rather than a finite ciphertext likelihood.",
            "Comparing maps requires an explicit key/map prior. The joint ranking also needs a calibrated plaintext model P_L(P); maximizing over maps is not the same as marginalizing them.",
            "No Eye data, candidate maps, plaintexts, private fixtures, raw input, or ninth message were read."
        ],
        "surrogate_count": 0
    }
    out = Path(__file__).resolve().parent / "RESULT.json"
    with out.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps({"status": result["status"], "enumerated_sequences": total_sequences,
                      "positive_probability_sequences": positive_sequences,
                      "normalization": str(mass), "singleton_failure_mass": str(singleton_failure)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
