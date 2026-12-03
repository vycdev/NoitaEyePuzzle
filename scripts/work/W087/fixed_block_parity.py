"""Check pair sumsets for consecutive four-card blocks with fixed local signs."""

from collections import Counter
from itertools import combinations_with_replacement, permutations
import json
from time import perf_counter

from adaptive_parity import hadamard_image
from block_images import IDENTITY, dot, inverted_groups, literal_image, parity, parity_by_cycles, write_receipt
from range_witnesses import assign_deck, position_layout, witnesses_from_sumsets


def affine_class(values, prime):
    """Normalize an ordered pair from the set to 0 and 1, then minimize."""
    representative = tuple(range(prime - len(values), prime))
    forward = None
    for origin, next_value in permutations(values, 2):
        scale = pow(next_value - origin, -1, prime)
        normalized = tuple(sorted((value - origin) * scale % prime for value in values))
        if normalized < representative:
            representative = normalized
            forward = (origin, scale)
    assert forward is not None
    origin, scale = forward
    assert {(value * pow(scale, -1, prime) + origin) % prime for value in representative} == set(values)
    return representative


def sumset(a, b, prime):
    return {(x + y) % prime for x in a for y in b}


def sumset_by_rotations(a, b, prime):
    mask = (1 << prime) - 1
    bits = sum(1 << x for x in a)
    result = 0
    for y in b:
        result |= ((bits << y) | (bits >> (prime - y))) & mask
    return {i for i in range(prime) if (result >> i) & 1}


def small_images(prime, groups, start):
    classes_by_size = {5: Counter(), 6: Counter()}
    checked = 0
    for x, y in permutations(range(2, prime), 2):
        if perf_counter() - start > 120:
            raise TimeoutError("UNKNOWN: fixed parity image budget exceeded")
        coefficients = (0, 1, x, y)
        for sign, group in enumerate(groups):
            values = literal_image(coefficients, group, prime)
            assert values == hadamard_image(coefficients, IDENTITY, sign, prime)
            assert len(values) >= 5
            if len(values) <= 6:
                classes_by_size[len(values)][affine_class(values, prime)] += 1
            checked += 1
    assert checked == 2 * 9702
    return classes_by_size, checked


def check_relative_scales(classes_by_size, prime):
    class_pairs = list(combinations_with_replacement(sorted(classes_by_size[5]), 2))
    class_pairs.extend((a, b) for a in sorted(classes_by_size[5])
                       for b in sorted(classes_by_size[6]))
    cases = []
    for a, b in class_pairs:
        counts = Counter()
        minimum = prime + 1
        witness = None
        for scale in range(1, prime):
            scaled = {value * scale % prime for value in b}
            combined = sumset(a, scaled, prime)
            assert combined == sumset_by_rotations(a, scaled, prime)
            counts[len(combined)] += 1
            if len(combined) < minimum:
                minimum = len(combined)
                witness = {"scale": scale, "values": sorted(combined)}
        cases.append({
            "representatives": [a, b],
            "range_size_histogram": dict(sorted(counts.items())),
            "minimum": minimum,
            "first_minimum": witness,
        })
    return cases


def selected_blocks(groups, signs):
    return [tuple(tuple(4 * j + card for card in order) for order in groups[sign])
            for j, sign in enumerate(signs)]


def check_eight_card_case(prime, groups):
    a = (0, 1, 3, 2, 4, 5, 6, 7)
    n, num_blocks = len(a), 2
    positions = position_layout(n, num_blocks, False)
    by_signs = {(sign1, sign2): set() for sign1 in (0, 1) for sign2 in (0, 1)}
    counts = Counter()
    for deck in permutations(range(n)):
        first, second = deck[:4], deck[4:]
        if set(first) == set(range(4)) and set(second) == set(range(4, 8)):
            signs = (parity(first), parity(second))
            assert parity_by_cycles(deck) == sum(signs) % 2
            by_signs[signs].add(dot(a, deck, prime))
            counts[signs] += 1
    assert counts == {signs: 144 for signs in by_signs}
    results = []
    for signs, expected in by_signs.items():
        blocks = selected_blocks(groups, signs)
        witnesses, _ = witnesses_from_sumsets(a, positions, blocks, prime)
        assert set(witnesses) == expected
        results.append({"local_signs": signs, "decks": counts[signs], "image_size": len(expected)})
    return results


def check_full_controls(prime, groups):
    n, num_blocks = 83, 20
    straight = tuple(range(n))
    all_bad_even = tuple(4 * j + i for j in range(num_blocks) for i in (0, 1, 3, 2)) + (80, 81, 82)
    controls = [
        ("even", all_bad_even, (0,) * num_blocks, False, (80, 81, 82)),
        ("odd", straight, (1,) * num_blocks, False, (80, 81, 82)),
        ("alternating", straight, (0, 1) * 10, True, (81, 80, 82)),
        ("mixed", tuple((i + 11)**3 % prime for i in range(n)),
         tuple(int(j % 3 == 0) for j in range(num_blocks)), True, (80, 81, 82)),
    ]
    receipt = []
    for name, a, signs, interleaved, tail in controls:
        assert len(set(a)) == n
        positions = position_layout(n, num_blocks, interleaved)
        blocks = selected_blocks(groups, signs)
        base_blocks = [tuple(range(4 * j, 4 * j + 4)) for j in range(num_blocks)]
        reference = assign_deck(n, positions, base_blocks, tail)
        expected_sign = (parity(reference) + sum(signs)) % 2
        witnesses, prefix_sizes = witnesses_from_sumsets(a, positions, blocks, prime)
        offset = dot(a[80:], tail, prime)
        for target, cards in witnesses.items():
            deck = assign_deck(n, positions, cards, tail)
            assert sorted(deck) == list(range(n))
            assert parity_by_cycles(deck) == expected_sign
            locations = {card: slot for slot, card in enumerate(deck)}
            score = sum(card * a[locations[card]] for card in range(n)) % prime
            assert score == (target + offset) % prime
        if name in ("even", "odd"):
            assert all(len(literal_image(tuple(a[i] for i in slots), options, prime)) == 5
                       for slots, options in zip(positions, blocks))
        receipt.append({"control": name, "fixed_global_sign": expected_sign,
                        "local_signs": signs, "prefix_image_sizes": prefix_sizes,
                        "literal_witnesses": len(witnesses)})
    return receipt


def main():
    start = perf_counter()
    prime = 101
    groups = inverted_groups()
    classes, checked = small_images(prime, groups, start)
    pairs = check_relative_scales(classes, prime)
    minimum = min(case["minimum"] for case in pairs)
    tiny = check_eight_card_case(prime, groups)
    full = check_full_controls(prime, groups)
    assert min(row["literal_witnesses"] for row in full) == 101
    receipt = {
        "sign_images_replayed": checked,
        "affine_classes_by_size": {
            size: [{"representative": rep, "instances": count}
                   for rep, count in sorted(counter.items())]
            for size, counter in classes.items()
        },
        "relative_scale_checks": len(pairs) * (prime - 1),
        "small_image_pair_results": pairs,
        "minimum_small_pair_size": minimum,
        "universal_pair_floor_certified": min(minimum, 11),
        "tiny_controls": tiny,
        "full_decks": full,
        "eye_corpus_accessed": False,
        "runtime_seconds": round(perf_counter() - start, 6),
    }
    write_receipt("fixed_block_parity.json", receipt)
    print(json.dumps({key: receipt[key] for key in (
        "affine_classes_by_size", "relative_scale_checks", "minimum_small_pair_size",
        "universal_pair_floor_certified", "runtime_seconds",
    )}))


if __name__ == "__main__":
    main()
