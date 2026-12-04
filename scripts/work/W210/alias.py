"""Supplied-action lower bounds and cross-count equivalence certificates."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb
import time

from model import (
    RESULTS, SLOTS, SWAP_COUNTS, Base, copy_donor, draw_base, draw_sources, draw_swaps,
    encode, inverse, pull_tables, put, read_runes, utc,
)
from observe import observe, physical_check, replay_observations, validate_key

N_DRAWS = 256


def swap_tables(swap_lists):
    rows = []
    for swaps in swap_lists:
        row = list(SLOTS)
        for left, right in swaps:
            row[left], row[right] = row[right], row[left]
        rows.append(row)
    return rows


def cycles(permutation):
    seen = set()
    parts = []
    for first in SLOTS:
        if first in seen:
            continue
        orbit = []
        p = first
        while p not in seen:
            orbit.append(p)
            seen.add(p)
            p = permutation[p]
        assert p == first
        parts.append(orbit)
    return parts


def elimination(permutation):
    """Sort a one-line permutation by transposing each incorrect entry into place."""
    values = list(permutation)
    positions = [0] * len(values)
    for i, card in enumerate(values):
        positions[card] = i
    swaps = []
    for slot in SLOTS:
        if values[slot] == slot:
            continue
        other = positions[slot]
        displaced = values[slot]
        values[slot], values[other] = slot, displaced
        positions[slot], positions[displaced] = slot, other
        swaps.append((slot, other))
    assert tuple(values) == SLOTS
    return swaps


def certify_minimum(base, augmentations, planted_k):
    actions = pull_tables(base, augmentations)
    inverse_actions = [inverse(action) for action in actions]
    transpositions = swap_tables(augmentations)
    largest_distance = -1
    best = None
    tests = 0
    for a, b in combinations(range(len(actions)), 2):
        relative = tuple(inverse_actions[a][p] for p in actions[b])
        from_swaps = tuple(transpositions[a][p] for p in transpositions[b])
        assert from_swaps == relative
        orbits = cycles(relative)
        sorting = elimination(from_swaps)
        distance = len(SLOTS) - len(orbits)
        assert distance == len(sorting) and distance % 2 == 0
        assert distance <= 2 * planted_k
        tests += 1
        if distance > largest_distance:
            largest_distance = distance
            best = {"letter_pair": [a, b], "cycles": orbits, "swap_to_identity": sorting}
    assert best is not None
    return (largest_distance + 1) // 2, best, tests


def free_slots(base, perturbations):
    unavailable = set(base.readers)
    unavailable.update(site for letter in perturbations for pair in letter for site in pair)
    return [slot for slot in SLOTS if slot not in unavailable]


def make_equivalent(base, perturbations, added):
    free = free_slots(base, perturbations)
    if len(free) < 2 * added:
        return None
    common = tuple(zip(free[:2 * added:2], free[1:2 * added:2]))
    new_shuffle = list(base.shuffle)
    for left, right in common:
        new_shuffle[left], new_shuffle[right] = new_shuffle[right], new_shuffle[left]
    new_base = Base(base.deck, base.readers, tuple(new_shuffle))
    new_swaps = tuple(swaps + common for swaps in perturbations)
    return new_base, new_swaps, common


def replay_alias(base, swaps, planted_k, plain_arms, added_counts, counter):
    actions = pull_tables(base, swaps)
    ciphertexts = []
    for plain in plain_arms:
        ciphertext = tuple(encode(base, actions, text) for text in plain)
        for text, cipher in zip(plain, ciphertext):
            physical_check(base, swaps, text, cipher)
        ciphertexts.append(ciphertext)
        counter["original_messages"] += len(plain)
        counter["original_characters"] += sum(map(len, plain))
    checked = {}
    for added in added_counts:
        candidate = make_equivalent(base, swaps, added)
        if candidate is None:
            continue
        other_base, other_swaps, common = candidate
        other_actions = pull_tables(other_base, other_swaps)
        counter["alias_no_double_checks"] += validate_key(other_base, other_swaps, planted_k + added)
        assert other_actions == actions
        counter["equal_action_entries"] += len(actions) * len(SLOTS)
        for plain, ciphertext in zip(plain_arms, ciphertexts):
            other = tuple(encode(other_base, other_actions, text) for text in plain)
            assert other == ciphertext
            for text, cipher in zip(plain, other):
                physical_check(other_base, other_swaps, text, cipher)
            assert observe(plain, ciphertext) == replay_observations(plain, other)
            counter["equivalent_messages"] += len(plain)
            counter["equivalent_characters"] += sum(map(len, plain))
        checked[planted_k + added] = common
    return checked


def bound_failure(base):
    readers = set(base.readers)
    common_counts = [1540, 1485, 351]
    for reader in base.readers:
        site = base.shuffle.index(reader)
        legal_counts = [0, 0, 0]
        for j, k in combinations(SLOTS, 2):
            preimage = {j: k, k: j}.get(site, site)
            if preimage not in readers:
                legal_counts[(j in readers) + (k in readers)] += 1
        assert legal_counts == common_counts

    degree_cap = 3
    poly = [1, 0, 0, 0]
    for _ in base.readers:
        poly = [
            sum(poly[d - term] * value for term, value in enumerate(common_counts) if term <= d)
            for d in range(degree_cap + 1)
        ]
    n = len(base.readers)
    lower_cost_sum = 0
    for two_reader in range(2):
        for one_reader in range(4 - 2 * two_reader):
            zero_reader = n - two_reader - one_reader
            ways = comb(n, two_reader) * comb(n - two_reader, one_reader)
            lower_cost_sum += ways * (1540 ** zero_reader) * (1485 ** one_reader) * (351 ** two_reader)
    assert sum(poly) == lower_cost_sum
    bound = Fraction(lower_cost_sum, 3376 ** n)
    return {
        "legal_swaps_by_reader_endpoint_count": common_counts,
        "failure_bound_numerator": bound.numerator,
        "failure_bound_denominator": bound.denominator,
        "failure_bound": float(bound),
    }


def main():
    start = time.perf_counter()
    runes = read_runes()
    certified = {k: Counter() for k in SWAP_COUNTS}
    counter = Counter()
    representative = {}
    alias_succeed = Counter()
    zero_succeed = Counter()
    available_slots = Counter()
    for draw in range(N_DRAWS):
        base = draw_base("alias", draw)
        plain, donor, _ = draw_sources(runes, "alias", draw)
        arms = (plain, copy_donor(plain, donor))
        if draw == 0:
            failure = bound_failure(base)
            spare = [p for p in SLOTS if p not in base.readers]
            blocker = tuple(((a, b),) for a, b in zip(spare[:54:2], spare[1:54:2]))
            validate_key(base, blocker, 1)
            assert len(free_slots(base, blocker)) == 2
            assert make_equivalent(base, blocker, 3) is None
            assert make_equivalent(base, blocker, 1) is not None
        for k in SWAP_COUNTS:
            swaps, _ = draw_swaps(base, "alias", draw, k)
            counter["lower_bound_legal_checks"] += validate_key(base, swaps, k)
            lower, witness, tests = certify_minimum(base, swaps, k)
            counter["relative_permutation_checks"] += tests
            certified[k][lower] += 1
            if (k not in representative) and lower == k:
                representative[k] = {"draw": draw, "deck": base.deck, "reads": base.readers,
                                     "base": base.shuffle, "swaps": swaps, "witness": witness}
            if k == 1:
                available_slots[len(free_slots(base, swaps))] += 1
                checked = replay_alias(base, swaps, k, arms, (1, 2, 3), counter)
                alias_succeed.update(checked.keys())
                counter["all_1_2_3_4"] += len(checked) == 3
                if checked and "alias_example" not in representative:
                    representative["alias_example"] = {
                        "draw": draw, "shared_swap_pairs_by_k": checked,
                        "deck": base.deck, "reads": base.readers, "base": base.shuffle, "swaps": swaps,
                    }
            if k == 0 and draw < 8:
                checked = replay_alias(base, swaps, k, arms, (1, 2, 3, 4), counter)
                assert len(checked) == 4
                zero_succeed.update(checked.keys())
    put(RESULTS / "alias_certificates.json", {str(key): value for key, value in representative.items()})
    put(RESULTS / "alias_results.json", {
        "utc": utc(),
        "seconds": time.perf_counter() - start,
        "n_draws_per_k": N_DRAWS,
        "lower_bound_distribution": {k: dict(distribution) for k, distribution in certified.items()},
        "k1_to_padded_counts": dict(alias_succeed),
        "k0_to_padded_counts": dict(zero_succeed),
        "k1_free_slots_histogram": dict(available_slots),
        "failure_bound": failure,
        "counters": dict(counter),
    })
    print("Exact minimum totals:", {k: frequency[k] for k, frequency in certified.items()})
    print("k=1 alias totals:", dict(alias_succeed))


if __name__ == "__main__":
    main()
