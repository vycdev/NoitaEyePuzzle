"""Audit four-card parity images under arbitrary F101 card values."""

from collections import Counter
from itertools import combinations_with_replacement, permutations
from math import comb
from random import Random
import json
from time import perf_counter

from adaptive_parity import hadamard_image
from block_images import dot, inverted_groups, literal_image, parity, parity_by_cycles, write_receipt
from fixed_block_parity import affine_class
from range_witnesses import assign_deck, control_vectors, position_layout, witnesses_from_sumsets


def affine_stabilizer(values, prime):
    a0, a1 = values[:2]
    inv = pow(a1 - a0, -1, prime)
    source = set(values)
    count = 0
    for b0, b1 in permutations(values, 2):
        scale = (b1 - b0) * inv
        offset = b0 - scale * a0
        count += {(scale * x + offset) % prime for x in values} == source
    return count


def orbit_census(prime):
    repetitions = Counter(
        affine_class((0, 1, x, y), prime) for x, y in permutations(range(2, prime), 2)
    )
    group_size = prime * (prime - 1)
    sizes = Counter()
    coverage = 0
    for rep, repeats in repetitions.items():
        stabilizer = affine_stabilizer(rep, prime)
        assert group_size % stabilizer == 0
        assert repeats * stabilizer == 24
        sizes[stabilizer] += 1
        coverage += group_size // stabilizer
    assert sum(repetitions.values()) == (prime - 2) * (prime - 3)
    assert coverage == comb(prime, 4)
    return sorted(repetitions), sizes, coverage


def literal_images(a, b, groups, prime):
    return tuple(
        {dot(a, tuple(b[i] for i in order), prime) for order in group}
        for group in groups
    )


def pair_census(representatives, prime, groups, start):
    cases = 0
    histogram = Counter()
    example = {}
    small_pairs = []
    for a, b in combinations_with_replacement(representatives, 2):
        if perf_counter() - start > 120:
            raise TimeoutError("UNKNOWN: arbitrary quartet budget exceeded")
        literal = literal_images(a, b, groups, prime)
        assert literal == tuple(hadamard_image(a, b, sign, prime) for sign in (0, 1))

        # Change both numeric alphabets and, in odd iterations, one local orientation.
        a1 = tuple((17 * x + 24) % prime for x in a)
        b1 = tuple((31 * x + 93) % prime for x in b)
        flip = cases % 2
        if flip:
            b1 = (b1[1], b1[0], b1[2], b1[3])
        shift = 17 * 93 * sum(a) + 31 * 24 * sum(b) + 4 * 24 * 93
        mapped = tuple({(17 * 31 * value + shift) % prime for value in literal[sign ^ flip]}
                       for sign in (0, 1))
        assert mapped == literal_images(a1, b1, groups, prime)

        sizes = tuple(map(len, literal))
        histogram[sizes] += 1
        if min(sizes) < 6:
            small_pairs.append({"coefficient_class": a, "card_class": b,
                                "images": [sorted(image) for image in literal]})
        example.setdefault(max(sizes), [a, b, [sorted(s) for s in literal]])
        cases += 1
    assert cases == comb(len(representatives) + 1, 2)
    minimum = min(example)
    return {
        "representative_pairs": cases,
        "affine_reorder_replays": 2 * cases,
        "hadamard_image_replays": 2 * cases,
        "joint_histogram": [[*sizes, count] for sizes, count in sorted(histogram.items())],
        "small_image_pairs": small_pairs,
        "minimum_of_larger_images": minimum,
        "first_minimum_witness_and_images": example[minimum],
    }


def check_full(decks, prime, groups):
    n, num_blocks = 83, 20
    results = []
    for case, (cards, a) in enumerate(zip(decks, control_vectors(n, prime))):
        assert len(set(cards)) == len(set(a)) == n
        positions = position_layout(n, num_blocks, interleaved=bool(case % 2))
        baseline_blocks = [cards[4 * j:4 * j + 4] for j in range(num_blocks)]
        baseline_tail = cards[80:]
        ranks = {card: rank for rank, card in enumerate(sorted(cards))}
        sign_base = parity(tuple(ranks[card] for card in
                                 assign_deck(n, positions, baseline_blocks, baseline_tail)))
        choices = []
        signs = []
        local_sizes = []
        for slots, b in zip(positions, baseline_blocks):
            coefficients = tuple(a[i] for i in slots)
            ev, od = literal_images(coefficients, b, groups, prime)
            sign = int(len(od) > len(ev))
            signs.append(sign)
            local_sizes.append(max(len(ev), len(od)))
            choices.append([tuple(b[i] for i in order) for order in groups[sign]])
        fixed_sign = (sign_base + sum(signs)) % 2
        witnesses, prefix_sizes = witnesses_from_sumsets(a, positions, choices, prime)
        for desired_sign in (0, 1):
            tail = baseline_tail
            if fixed_sign != desired_sign:
                tail = (tail[1], tail[0], tail[2])
            shift = dot(a[80:], tail, prime)
            for value, local_witnesses in witnesses.items():
                deck = assign_deck(n, positions, local_witnesses, tail)
                rank_deck = tuple(ranks[card] for card in deck)
                assert sorted(rank_deck) == list(range(n))
                assert parity_by_cycles(rank_deck) == desired_sign
                slot_of = dict(zip(deck, range(n)))
                actual = sum(a[slot_of[card]] * card for card in cards) % prime
                assert actual == (value + shift) % prime
        results.append({
            "cards": cards, "coefficient_head": a[:4], "smallest_chosen_block": min(local_sizes),
            "prefix_image_sizes": prefix_sizes, "witnesses_by_sign": [len(witnesses)] * 2,
        })
    return results


def control_codebooks(prime):
    return [
        tuple(x for x in range(prime) if x not in {i**3 % prime for i in range(18)}),
        tuple((27 * i + 2) % prime for i in range(83)),
        tuple(Random(8701).sample(range(prime), 83)),
        tuple(Random(8702).sample(range(prime), 83)),
    ]


def main():
    start = perf_counter()
    prime = 101
    groups = inverted_groups()
    representatives, stabilizers, coverage = orbit_census(prime)
    result = pair_census(representatives, prime, groups, start)
    full = check_full(control_codebooks(prime), prime, groups)
    result.update({
        "affine_classes": len(representatives),
        "stabilizer_size_histogram": dict(sorted(stabilizers.items())),
        "unordered_sets_in_orbit_coverage": coverage,
        "full_size_cases": full,
        "full_size_witnesses": sum(sum(row["witnesses_by_sign"]) for row in full),
        "eye_corpus_accessed": False,
        "runtime_seconds": round(perf_counter() - start, 6),
    })
    write_receipt("arbitrary_card_values.json", result)
    print(json.dumps({key: result[key] for key in (
        "affine_classes", "stabilizer_size_histogram", "unordered_sets_in_orbit_coverage",
        "representative_pairs", "minimum_of_larger_images", "first_minimum_witness_and_images",
        "full_size_witnesses", "runtime_seconds",
    )}))


if __name__ == "__main__":
    main()
