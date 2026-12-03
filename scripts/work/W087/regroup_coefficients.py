"""Regroup positions to avoid small parity images with arbitrary card labels."""

from collections import defaultdict
from itertools import permutations
import json
from time import perf_counter

from arbitrary_card_values import control_codebooks, literal_images, orbit_census, pair_census
from block_images import dot, inverted_groups, parity, parity_by_cycles, write_receipt
from fixed_block_parity import affine_class
from range_witnesses import control_vectors, witnesses_from_sumsets


def forbidden_pairs(small_pairs):
    result = defaultdict(set)
    for row in small_pairs:
        a, b = tuple(row["coefficient_class"]), tuple(row["card_class"])
        result[a].add(b)
        result[b].add(a)
    return dict(result)


def completion_tables(forbidden, prime):
    normal_class = {
        (t, x): affine_class((0, 1, t, x), prime)
        for t, x in permutations(range(2, prime), 2)
    }
    rows = []
    for card_class, coeff_classes in sorted(forbidden.items()):
        direct = defaultdict(set)
        for (t, x), orbit in normal_class.items():
            if orbit in coeff_classes:
                direct[t].add(x)
        by_embedding = defaultdict(set)
        for a in coeff_classes:
            for origin, one, third, fourth in permutations(a):
                inv = pow(one - origin, -1, prime)
                t, x = (third - origin) * inv % prime, (fourth - origin) * inv % prime
                by_embedding[t].add(x)
        assert direct == by_embedding
        # The vacant triple rows have an empty completion set in both methods.
        rows.append({
            "card_class": card_class,
            "forbidden_coefficient_classes": sorted(coeff_classes),
            "normalized_triples_tested": prime - 2,
            "maximum_forbidden_fourths": max(map(len, direct.values()), default=0),
            "nonempty_completion_lists": [[t, sorted(xs)] for t, xs in sorted(direct.items())],
        })
    return rows


def fill_deck(n, positions, card_blocks, spare_positions, spare_cards):
    assignment = dict(zip(spare_positions, spare_cards))
    for slots, cards in zip(positions, card_blocks):
        assignment.update(zip(slots, cards))
    assert len(assignment) == n
    return tuple(assignment[i] for i in range(n))


def choose_positions(a, label_blocks, forbidden, prime):
    remaining = list(range(len(a)))
    positions = []
    reject_counts = []
    for labels in label_blocks:
        unusable = forbidden.get(affine_class(labels, prime), ())
        first_three = tuple(remaining[:3])
        rejected = 0
        for fourth in remaining[3:]:
            proposed = first_three + (fourth,)
            if not unusable or affine_class(tuple(a[i] for i in proposed), prime) not in unusable:
                break
            rejected += 1
        else:
            raise ValueError(f"No extending position after {first_three}")
        positions.append(proposed)
        reject_counts.append(rejected)
        for slot in proposed:
            remaining.remove(slot)
    assert len(remaining) == 3
    return positions, remaining, reject_counts


def center_and_integrate(a, prime):
    n = len(a)
    mean = sum(a) * pow(n, -1, prime) % prime
    centered = tuple((value - mean) % prime for value in a)
    weights = [0]
    for value in centered[1:]:
        weights.append((weights[-1] - value) % prime)
    assert tuple((weights[i - 1] - weights[i]) % prime for i in range(n)) == centered
    return centered, weights


def verify_potential(a, weights, deck, prime):
    moved = deck[1:] + deck[:1]
    difference = (dot(weights, moved, prime) - dot(weights, deck, prime)) % prime
    assert difference == dot(a, deck, prime)
    return moved, difference


def consecutive_bad_control(prime, groups):
    original = (0, 1, 2, 100) + tuple(range(3, 82))
    assert len(set(original)) == 83
    a, weights = center_and_integrate(original, prime)
    values = set()
    for block in groups[0]:
        deck = block + tuple(range(4, 83))
        moved, difference = verify_potential(a, weights, deck, prime)
        assert parity_by_cycles(deck) == parity_by_cycles(moved) == 0
        values.add(difference)
    assert len(values) == 5
    return {"centered_coefficient_head": a[:4], "physical_difference_values": sorted(values),
            "cycle": "j -> j+1 mod 83", "witnesses": 12}


def adversarial_case(forbidden, prime):
    # The first and last card quartets have the double-five shape, the middle do not.
    from random import Random

    head, end = (0, 1, 10, 11), (70, 71, 80, 81)
    remaining = sorted(set(range(83)) - set(head) - set(end))
    a = head + tuple(remaining[:72]) + end + tuple(remaining[72:])
    for seed in range(8703, 8831):
        middle = tuple(Random(seed).sample(remaining, len(remaining)))
        if all(affine_class(middle[i:i + 4], prime) not in forbidden for i in range(0, 72, 4)):
            cards = head + middle[:72] + end + middle[72:]
            return cards, a, seed
    raise ValueError("No fixed-size adversarial control found")


def check_deck(cards, raw_a, forbidden, prime, groups, allocate=choose_positions):
    n, num_blocks = 83, 20
    a, weights = center_and_integrate(raw_a, prime)
    assert len(set(a)) == len(set(cards)) == n
    labels = [tuple(cards[4 * j:4 * j + 4]) for j in range(num_blocks)]
    positions, spares, rejected = allocate(a, labels, forbidden, prime)
    simple_sizes = [
        tuple(map(len, literal_images(a[4 * j:4 * j + 4], b, groups, prime)))
        for j, b in enumerate(labels)
    ]
    ranks = {card: rank for rank, card in enumerate(sorted(cards))}
    witnesses_count = 0
    by_sign = []
    for desired in (0, 1):
        choices = []
        signs = tuple((j + desired) % 2 for j in range(num_blocks))
        for slots, b, sign in zip(positions, labels, signs):
            aa = tuple(a[i] for i in slots)
            ev, od = literal_images(aa, b, groups, prime)
            assert min(len(ev), len(od)) >= 6
            choices.append([tuple(b[i] for i in order) for order in groups[sign]])
        tail = tuple(cards[-3:])
        base_deck = fill_deck(n, positions, labels, spares, tail)
        fixed = (parity(tuple(ranks[card] for card in base_deck)) + sum(signs)) % 2
        if fixed != desired:
            tail = (tail[1], tail[0], tail[2])
        tail_score = sum(a[i] * card for i, card in zip(spares, tail)) % prime
        witnesses, prefix_sizes = witnesses_from_sumsets(a, positions, choices, prime)
        assert len(witnesses) == prime
        for target, blocks in witnesses.items():
            deck = fill_deck(n, positions, blocks, spares, tail)
            assert set(deck) == set(cards)
            assert parity_by_cycles(tuple(ranks[card] for card in deck)) == desired
            moved, difference = verify_potential(a, weights, deck, prime)
            assert parity_by_cycles(tuple(ranks[card] for card in moved)) == desired
            assert difference == (target + tail_score) % prime
            witnesses_count += 1
        by_sign.append(prefix_sizes)
    return {
        "sorted_card_codes": sorted(cards),
        "rejected_greedy_candidates": rejected,
        "contiguous_unregrouped_sizes": simple_sizes,
        "selected_positions": positions,
        "prefix_sizes_by_global_sign": by_sign,
        "physical_potential_witnesses": witnesses_count,
    }


def main():
    start = perf_counter()
    prime = 101
    groups = inverted_groups()
    representatives, _, _ = orbit_census(prime)
    pair_run = pair_census(representatives, prime, groups, start)
    small = pair_run["small_image_pairs"]
    forbidden = forbidden_pairs(small)
    tables = completion_tables(forbidden, prime)
    max_blocked = max(row["maximum_forbidden_fourths"] for row in tables)
    original_bad = consecutive_bad_control(prime, groups)
    stress_cards, stress_a, seed = adversarial_case(forbidden, prime)
    stress = check_deck(stress_cards, stress_a, forbidden, prime, groups)
    assert stress["contiguous_unregrouped_sizes"][0] == stress["contiguous_unregrouped_sizes"][-1] == (5, 5)
    assert stress["rejected_greedy_candidates"][0] > 0
    assert stress["rejected_greedy_candidates"][-1] > 0
    full = [
        check_deck(cards, a, forbidden, prime, groups)
        for cards, a in zip(control_codebooks(prime), control_vectors(83, prime))
    ]
    if perf_counter() - start > 120:
        raise TimeoutError("UNKNOWN: arbitrary regrouping budget exceeded")
    receipt = {
        "representative_pairs_replayed": pair_run["representative_pairs"],
        "all_small_pairs": small,
        "forbidden_class_completion_tables": tables,
        "maximum_forbidden_fourths": max_blocked,
        "regrouping_floor_passes": max_blocked <= 3,
        "original_even_failure_as_potential": original_bad,
        "adversary_seed": seed,
        "adversarial_codebook": stress,
        "control_codebooks": full,
        "full_size_physical_potential_witnesses": sum(
            row["physical_potential_witnesses"] for row in [stress, *full]
        ),
        "eye_corpus_accessed": False,
        "runtime_seconds": round(perf_counter() - start, 6),
    }
    write_receipt("regroup_coefficients.json", receipt)
    print(json.dumps({key: receipt[key] for key in (
        "representative_pairs_replayed", "all_small_pairs", "maximum_forbidden_fourths",
        "original_even_failure_as_potential", "full_size_physical_potential_witnesses",
        "runtime_seconds",
    )}))


if __name__ == "__main__":
    main()
