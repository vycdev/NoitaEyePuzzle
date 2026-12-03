"""Exact no-double collision expectation, with the 83-label support filter."""
from __future__ import annotations

from collections import Counter
import itertools
from fractions import Fraction
from functools import lru_cache
import json
import math

import slots


def choose(n, k):
    return math.comb(n, k) if 0 <= k <= n else 0


@lru_cache(maxsize=None)
def stirling(n, k):
    if n == 0:
        return int(k == 0)
    if k <= 0 or k > n:
        return 0
    return stirling(n - 1, k - 1) + k * stirling(n - 1, k)


def repeat_partitions(length, symbols):
    if symbols > length - 2:
        return 0
    repeated_occurrences = length - symbols + 1
    return stirling(length - 1, symbols - 1) - choose(symbols, repeated_occurrences)


def scaled_signature_collision(length, alphabet):
    """Match numerator with two fixed-start factors of alphabet cancelled."""
    assert alphabet >= 2
    total = 0
    used_names = 1
    for symbols in range(1, min(length - 2, alphabet) + 1):
        total += repeat_partitions(length, symbols) * used_names ** 2
        used_names *= alphabet - symbols
    return total


def eligible_lengths():
    out = {}
    for n in range(slots.MIN_WINDOW, slots.MAX_WINDOW + 1):
        starts = [body - slots.TAIL_START - n + 1 for body in slots.LENGTHS]
        out[n] = sum(a * b - min(a, b) for a, b in itertools.combinations(starts, 2))
    assert sum(out.values()) == slots.eligible_menu()
    return out


def accepted_expectation(alphabet, total_symbols, lengths_and_counts):
    """Inclusion-exclusion over label subsets containing the shared head."""
    acceptance_count = match_weighted = 0
    for labels in range(2, alphabet + 1):
        q = (-1) ** (alphabet - labels) * math.comb(alphabet - 1, labels - 1)
        acceptance_count += q * (labels - 1) ** total_symbols
        match_weighted += q * sum(
            menu * scaled_signature_collision(length, labels)
            * (labels - 1) ** (total_symbols - 2 * (length - 1))
            for length, menu in lengths_and_counts.items()
        )
    return (Fraction(acceptance_count, (alphabet - 1) ** total_symbols),
            Fraction(match_weighted, acceptance_count))


def first_occurrence(word):
    names = {}
    return tuple(names.setdefault(value, len(names)) for value in word)


def tiny_checks():
    partition_cases = 0
    for length in range(3, 10):
        for alphabet in (2, 3, 4):
            words = [
                word for word in itertools.product(range(alphabet), repeat=length)
                if all(x != y for x, y in zip(word, word[1:]))
            ]
            classes = Counter(first_occurrence(word) for word in words)
            eligible = Counter()
            for code, count in classes.items():
                frequencies = Counter(code)
                if sum(n > 1 for n in frequencies.values()) >= 2:
                    eligible[len(frequencies)] += 1
                    assert count == math.prod(range(alphabet - len(frequencies) + 1, alphabet + 1))
            assert all(repeat_partitions(length, k) == eligible[k] for k in range(1, alphabet + 1))
            numerator = sum(count ** 2 for code, count in classes.items()
                            if sum(n > 1 for n in Counter(code).values()) >= 2)
            assert numerator == alphabet ** 2 * scaled_signature_collision(length, alphabet)
            partition_cases += len(words)

    toy_words = [
        word for word in itertools.product(range(4), repeat=4)
        if all(x != y for x, y in zip((0,) + word, word))
    ]
    accepted = matching = 0
    for left, right in itertools.product(toy_words, repeat=2):
        if {0}.union(left, right) != set(range(4)):
            continue
        accepted += 1
        left_groups = Counter(left)
        if sum(n >= 2 for n in left_groups.values()) >= 2:
            matching += first_occurrence(left) == first_occurrence(right)
    acceptance, expectation = accepted_expectation(4, 8, {4: 1})
    assert acceptance == Fraction(accepted, len(toy_words) ** 2)
    assert expectation == Fraction(matching, accepted)
    return {"enumerated_words": partition_cases, "enumerated_two_body_packets": len(toy_words) ** 2}


def exact_triples():
    output = {}
    for name in ("primary", "followups"):
        receipt = json.loads((slots.RESULTS / f"{name}.json").read_text())
        for arm, scores in receipt["scores"].items():
            exact = [r for r in scores if sum(len(g) == 3 for g in r["groups"]) >= 2]
            output[arm] = {"accepted": len(scores), "exact_three_opening": len(exact),
                           "exact_three_joint": sum(r["late"] for r in exact)}
    return output


def main():
    menu = eligible_lengths()
    letters = slots.GLYPHS
    total = sum(slots.LENGTHS)
    p_by_length = {
        length: Fraction(scaled_signature_collision(length, letters),
                         (letters - 1) ** (2 * (length - 1)))
        for length in menu
    }
    unconditional = sum(count * p_by_length[length] for length, count in menu.items())
    acceptance, conditioned = accepted_expectation(letters, total, menu)
    lower = 1 - (letters - 1) * Fraction(letters - 2, letters - 1) ** total
    assert lower <= acceptance <= 1
    assert conditioned <= unconditional / acceptance

    count_by_length = Counter()
    by_packet = []
    baseline = slots.load_packets("primary")["baseline"]
    for row in baseline:
        counts = Counter(match[-1] for match in slots.matching_windows(row["bodies"]))
        for length, count in counts.items():
            count_by_length[length] += count
        by_packet.append(sum(counts.values()))
    receipt = {"menu_by_length": menu,
               "unconditional_prob_by_length": {k: float(p) for k, p in p_by_length.items()},
               "unconditional_expected_addresses": float(unconditional),
               "acceptance_probability": float(acceptance),
               "acceptance_union_lower": float(lower),
               "conditional_expected_addresses": float(conditioned),
               "conditional_expected_total": float(conditioned * len(baseline)),
               "observed_addresses": sum(by_packet),
               "observed_addresses_by_length": dict(sorted(count_by_length.items())),
               "address_count_histogram": slots.histogram(by_packet),
               "tiny_controls": tiny_checks(), "exact_three_sensitivity": exact_triples()}
    slots.save_json(slots.RESULTS / "null_expectation.json", receipt)
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
