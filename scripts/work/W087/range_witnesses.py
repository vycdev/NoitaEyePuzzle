"""Build and independently replay concrete parity-coset block witnesses."""

from itertools import permutations, product
import json
from time import perf_counter

from block_images import (
    dot, inverted_groups, parity, parity_by_cycles, write_receipt,
)


def position_layout(n, num_blocks, interleaved):
    columns = range(num_blocks)
    if interleaved:
        return [tuple(j + num_blocks * k for k in range(4)) for j in columns]
    return [tuple(range(4 * j, 4 * j + 4)) for j in columns]


def assign_deck(n, positions, blocks, repair):
    deck = list(range(n))
    for slots, cards in zip(positions, blocks):
        for slot, card in zip(slots, cards):
            deck[slot] = card
    deck[4 * len(positions):] = repair
    return tuple(deck)


def label_blocks(num_blocks, permutations4):
    return [[tuple(base + card for card in order) for order in permutations4]
            for base in range(0, 4 * num_blocks, 4)]


def repair_order(n, reference_sign, desired_sign, num_blocks):
    repair = list(range(4 * num_blocks, n))
    if reference_sign != desired_sign:
        repair[0], repair[1] = repair[1], repair[0]
    return tuple(repair)


def witnesses_from_sumsets(coefficients, positions, blocks, prime):
    current = {0: ()}
    sizes = [1]
    for slots, options in zip(positions, blocks):
        local = {}
        block_coefficients = tuple(coefficients[i] for i in slots)
        for option in options:
            local.setdefault(dot(block_coefficients, option, prime), option)
        following = {}
        for previous, history in current.items():
            for value, cards in local.items():
                following.setdefault((previous + value) % prime, history + (cards,))
        current = following
        sizes.append(len(current))
        assert sizes[-1] >= min(prime, sizes[-2] + len(local) - 1)
    return current, sizes


def check_small(n, prime, group, odd, start):
    block_count = n // 4
    all_decks = list(permutations(range(n))) if n == 7 else None
    reference_blocks = label_blocks(block_count, [(0, 1, 2, 3)])
    blocks = label_blocks(block_count, group)
    repair_slots = range(4 * block_count, n)
    repair_labels = tuple(repair_slots)
    # Three repair labels have six permutations, two have two permutations.
    structured_count = len(group) ** block_count
    layouts = []
    for interleaved in (False, True):
        positions = position_layout(n, block_count, interleaved)
        starting_deck = assign_deck(n, positions, (b[0] for b in reference_blocks), repair_labels)
        reference = parity_by_cycles(starting_deck)
        literal_groups = [set(), set()]
        if all_decks is not None:
            candidates = (
                q for q in all_decks
                if all(
                    tuple(q[slot] - 4 * j for slot in slots) in group
                    for j, slots in enumerate(positions)
                )
            )
        else:
            candidates = (
                assign_deck(n, positions, choices, tail)
                for choices in product(*blocks)
                for tail in permutations(repair_labels)
            )
        for deck in candidates:
            actual = parity(deck)
            assert actual == parity_by_cycles(deck)
            literal_groups[actual].add(deck)

        assert len(literal_groups[0]) == len(literal_groups[1]) == (
            structured_count * (3 if len(repair_labels) == 3 else 1)
        )
        cases = []
        all_vectors = (
            tuple(range(n)),
            tuple((4 * i + 2) % prime for i in reversed(range(n))),
            tuple(i % 3 for i in range(n)),
        )
        for coefficients in all_vectors:
            if perf_counter() - start > 120:
                raise TimeoutError("UNKNOWN: witness budget exceeded")
            predicted, sizes = witnesses_from_sumsets(coefficients, positions, blocks, prime)
            image_sizes = []
            for sign, literal_decks in enumerate(literal_groups):
                tail = repair_order(n, reference, sign, block_count)
                tail_value = dot(coefficients[4 * block_count:], tail, prime)
                translated = {(x + tail_value) % prime for x in predicted}
                assert translated == {dot(coefficients, q, prime) for q in literal_decks
                                      if tuple(q[i] for i in repair_slots) == tail}
                assert translated <= {dot(coefficients, q, prime) for q in literal_decks}
                for value, choices in predicted.items():
                    deck = assign_deck(n, positions, choices, tail)
                    assert deck in literal_decks
                    assert dot(coefficients, deck, prime) == (value + tail_value) % prime
                image_sizes.append(len(translated))
            cases.append({"coefficients": coefficients, "sizes": sizes,
                          "image_sizes_by_parity_with_fixed_tail": image_sizes})

        reference_cards = tuple(block[0] for block in reference_blocks)
        without_repair = assign_deck(n, positions, reference_cards, repair_labels)
        assert without_repair in literal_groups[reference]
        assert without_repair not in literal_groups[1 - reference]
        injected_odd = assign_deck(n, positions, (odd[0], *reference_cards[1:]), repair_labels)
        assert parity_by_cycles(injected_odd) == 1 - reference
        assert injected_odd not in literal_groups[1 - reference]
        layouts.append({"interleaved": interleaved, "reference_parity": reference,
                        "structured_decks_by_parity": [len(group) for group in literal_groups],
                        "no_repair_mutant_detected": True, "odd_block_mutant_detected": True,
                        "cases": cases})
    return {"size": n, "field": prime, "complete_decks_scanned_per_layout":
            len(all_decks) if all_decks is not None else None, "layouts": layouts}


def control_vectors(n, prime):
    return [
        tuple(range(n)),
        tuple((43 * i + 13) % prime for i in range(n)),
        tuple((19 * i**3 + 71) % prime for i in reversed(range(n))),
        tuple(pow(i + 8, prime - 2, prime) for i in range(n)),
    ]


def check_full(even, start):
    n, prime, num_blocks = 83, 101, 20
    vectors = control_vectors(n, prime)
    blocks = label_blocks(num_blocks, even)
    coverage = []
    for coefficients in vectors:
        assert len(set(coefficients)) == n
        for interleaved in (False, True):
            if perf_counter() - start > 120:
                raise TimeoutError("UNKNOWN: witness budget exceeded")
            positions = position_layout(n, num_blocks, interleaved)
            ref_deck = assign_deck(n, positions, (b[0] for b in blocks), range(80, 83))
            reference = parity_by_cycles(ref_deck)
            predicted, sizes = witnesses_from_sumsets(coefficients, positions, blocks, prime)
            for sign in (0, 1):
                tail = repair_order(n, reference, sign, num_blocks)
                shift = dot(coefficients[80:], tail, prime)
                for value, choices in predicted.items():
                    deck = assign_deck(n, positions, choices, tail)
                    assert sorted(deck) == list(range(n))
                    assert parity_by_cycles(deck) == sign
                    # Re-evaluate the linear combination by card rather than by slot.
                    slot_of = {card: slot for slot, card in enumerate(deck)}
                    actual = sum(card * coefficients[slot_of[card]] for card in range(n)) % prime
                    assert (value + shift) % prime == actual
            coverage.append({"coefficients_head": coefficients[:4], "interleaved": interleaved,
                             "reference_parity": reference, "prefix_image_sizes": sizes,
                             "witnesses_by_parity": [len(predicted)] * 2})
    return coverage


def main():
    start = perf_counter()
    even, odd = inverted_groups()
    small = [check_small(n, p, even, odd, start) for n, p in ((7, 11), (10, 13))]
    full = check_full(even, start)
    receipt = {"small_controls": small, "full_size_controls": full,
               "full_size_literal_witnesses": sum(sum(row["witnesses_by_parity"]) for row in full),
               "eye_corpus_accessed": False, "runtime_seconds": round(perf_counter() - start, 6)}
    write_receipt("range_witnesses.json", receipt)
    print(json.dumps({k: receipt[k] for k in ("full_size_literal_witnesses", "runtime_seconds")}))


if __name__ == "__main__":
    main()
