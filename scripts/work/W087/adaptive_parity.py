"""Audit the local parity repair using three pairwise-sum coordinates."""

from collections import Counter
from itertools import permutations, product
import json
from time import perf_counter

from block_images import (
    IDENTITY, dot, inverted_groups, literal_image, parity, parity_by_cycles, write_receipt,
)
from range_witnesses import (
    assign_deck, control_vectors, position_layout, repair_order, witnesses_from_sumsets,
)


SIGN_PATTERNS = ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))


def hadamard(values):
    a, b, c, d = values
    return (a + b + c + d, a + b - c - d, a - b + c - d, a - b - c + d)


def hadamard_image(a, b, sign, prime):
    total_a, u, v, w = hadamard(a)
    total_b, x, y, z = hadamard(b)
    axes = (x, z, y) if sign else (x, y, z)
    shift = total_a * total_b
    inverse_four = pow(4, -1, prime)
    return {
        (shift + s * u * axes[i] + t * v * axes[(i + 1) % 3]
         + r * w * axes[(i + 2) % 3]) * inverse_four % prime
        for i in range(3)
        for s, t, r in SIGN_PATTERNS
    }


def select_layout(coefficients, prime, positions, groups, larger=True):
    selected, ranks, sizes = [], [], []
    for j, slots in enumerate(positions):
        a = tuple(coefficients[i] for i in slots)
        options = [tuple(tuple(4 * j + card for card in order) for order in group)
                   for group in groups]
        local_sizes = tuple(len(literal_image(a, option, prime)) for option in options)
        sign = int(larger and local_sizes[1] > local_sizes[0])
        selected.append(options[sign])
        ranks.append(sign)
        sizes.append(local_sizes)
    return selected, ranks, sizes


def check_layout(coefficients, positions, groups, prime):
    n = len(coefficients)
    num_blocks = len(positions)
    tail_start = 4 * num_blocks
    selected, ranks, local_sizes = select_layout(coefficients, prime, positions, groups)
    neutral = [tuple(range(4 * j, 4 * j + 4)) for j in range(num_blocks)]
    straight_tail = tuple(range(tail_start, n))
    baseline = parity(assign_deck(n, positions, neutral, straight_tail))
    fixed_parity = (baseline + sum(ranks)) % 2
    representative = assign_deck(n, positions, (options[0] for options in selected), straight_tail)
    assert parity_by_cycles(representative) == fixed_parity
    if sum(ranks) % 2:
        wrong_tail = repair_order(n, baseline, 0, num_blocks)
        wrong_deck = assign_deck(n, positions, (b[0] for b in selected), wrong_tail)
        assert parity_by_cycles(wrong_deck) == 1
    assert min(max(sizes) for sizes in local_sizes) >= 6
    witnesses, prefix_sizes = witnesses_from_sumsets(coefficients, positions, selected, prime)
    for sign in (0, 1):
        repair = repair_order(n, fixed_parity, sign, num_blocks)
        offset = dot(coefficients[tail_start:], repair, prime)
        expected = {(value + offset) % prime for value in witnesses}
        if n == 7:
            choices = set(product(*selected))
            literal = {
                q for q in permutations(range(n))
                if (tuple(q[i] for i in positions[0]),) in choices
                and q[tail_start:] == repair and parity(q) == sign
            }
            assert len(literal) == 12
            assert expected == {dot(coefficients, q, prime) for q in literal}
        else:
            assert len(expected) == prime
        for value, cards in witnesses.items():
            deck = assign_deck(n, positions, cards, repair)
            assert sorted(deck) == list(range(n))
            assert parity_by_cycles(deck) == sign
            slot_of = {card: slot for slot, card in enumerate(deck)}
            score = sum(card * coefficients[slot_of[card]] for card in range(n)) % prime
            assert score == (value + offset) % prime
    return {
        "coefficient_head": coefficients[:4],
        "positions_head": positions[0],
        "all_even_sizes": [sizes[0] for sizes in local_sizes],
        "chosen_local_signs": ranks,
        "chosen_sizes": [sizes[sign] for sizes, sign in zip(local_sizes, ranks)],
        "prefix_image_sizes": prefix_sizes,
        "literal_witnesses": 2 * len(witnesses),
        "ignore_local_sign_mutant_detected": bool(sum(ranks) % 2),
    }


def main():
    start = perf_counter()
    prime = 101
    groups = inverted_groups()
    counts = Counter()
    first_by_maximum = {}
    seen = 0
    for x, y in permutations(range(2, prime), 2):
        if perf_counter() - start > 120:
            raise TimeoutError("UNKNOWN: adaptive block budget exceeded")
        coefficients = (0, 1, x, y)
        literal = tuple(literal_image(coefficients, group, prime) for group in groups)
        analytic = tuple(hadamard_image(coefficients, IDENTITY, sign, prime) for sign in (0, 1))
        assert analytic == literal
        sizes = tuple(map(len, literal))
        counts[sizes] += 1
        first_by_maximum.setdefault(max(sizes), [coefficients, [sorted(s) for s in literal]])
        seen += 1
    assert seen == 9702

    vectors = control_vectors(83, prime)
    all_bad = tuple(4 * j + i for j in range(20) for i in (0, 1, 3, 2)) + (80, 81, 82)
    one_even = (0, 1, 2, 3) + all_bad[4:]
    vectors.extend((all_bad, one_even))
    full = []
    for coefficients in vectors:
        assert len(set(coefficients)) == 83
        for interleaved in (False, True):
            full.append(check_layout(coefficients, position_layout(83, 20, interleaved),
                                     groups, prime))
    assert full[8]["all_even_sizes"] == [5] * 20
    assert full[8]["chosen_local_signs"] == [1] * 20
    assert full[10]["ignore_local_sign_mutant_detected"]
    tiny = check_layout((0, 1, 3, 2, 4, 5, 6), position_layout(7, 1, False), groups, prime)
    assert tiny["all_even_sizes"] == [5]
    assert tiny["chosen_local_signs"] == [1]
    assert tiny["ignore_local_sign_mutant_detected"]

    minimum = min(first_by_maximum)
    receipt = {
        "quadruples": seen,
        "exact_images_replayed_by_hadamard": 2 * seen,
        "minimum_of_larger_images": minimum,
        "first_minimum_witness_and_images": first_by_maximum[minimum],
        "joint_histogram": [[*sizes, count] for sizes, count in sorted(counts.items())],
        "tiny_repaired_block": tiny,
        "full_size_controls": full,
        "full_size_literal_witnesses": sum(row["literal_witnesses"] for row in full),
        "all_larger_local_images_at_least_six": minimum >= 6,
        "runtime_seconds": round(perf_counter() - start, 6),
        "eye_corpus_accessed": False,
    }
    write_receipt("adaptive_parity.json", receipt)
    print(json.dumps({key: receipt[key] for key in (
        "quadruples", "minimum_of_larger_images", "first_minimum_witness_and_images",
        "joint_histogram", "full_size_literal_witnesses", "runtime_seconds",
    )}))


if __name__ == "__main__":
    main()
