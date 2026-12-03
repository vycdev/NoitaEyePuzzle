"""Extend the private omission proof and count synthetic motif opportunities."""

import json
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import product
from math import prod
from time import perf_counter, process_time

from hold_model import (
    GAPS, TARGET, canonical, hidden_class, pairwise_after_omission, pairwise_match,
    partitions, physical_outputs, traced_outputs,
)
from omission import Capped, assign_readers, reduce_relations, return_relations, target_menu
from opportunity import as_numbers
from screen import RESULTS, record

CPU_LIMIT = 240
LARGE_RINGS = (83, 101, 1009)


@lru_cache(maxsize=None)
def source_words(width):
    return tuple(sorted(partitions(width), key=lambda word: (max(word), word)))


@lru_cache(maxsize=None)
def diagrams(target, shared):
    candidates = []
    for source in source_words(len(target)):
        conditions = return_relations(source, target, shared=shared)
        if conditions is not None:
            reduced = reduce_relations(max(source) + 1, *conditions)
            candidates.append((source, reduced))
    return candidates


def arbitrary_modulus(finite, deadline):
    bound_rows = []
    for item in finite["menu"]:
        target = tuple(item["target"])
        maximum = 0
        eventual = None
        for source, reduced in diagrams(target, False):
            _, _, roots, residuals, forbidden, external = reduced
            degree = [0] * roots
            for left, right, _ in external:
                degree[left] += 1
                degree[right] += 1
            maximum = max(maximum, *degree, *residuals, *forbidden)
            if eventual is None and not residuals and 0 not in forbidden:
                eventual = (source, reduced)

        stable_alphabet = max(eventual[0]) + 1 if eventual else None
        checked = 0
        for ring, row in item["rings"].items():
            if int(ring) > maximum:
                witness = row["witness"]
                alphabet = witness["alphabet"] if witness is not None else None
                assert alphabet == stable_alphabet and row["unknown_minimum"] is None
                checked += 1

        large_ring_replays = []
        if eventual is not None:
            source, reduced = eventual
            for ring in LARGE_RINGS:
                readers, _ = assign_readers(ring, reduced, deadline)
                holders = tuple(range(ring, ring + stable_alphabet))
                traced = physical_outputs(ring, readers, holders, source)
                assert traced == traced_outputs(ring, readers, holders, source)
                assert canonical(traced) == canonical(target)
                large_ring_replays.append(dict(ring=ring, readers=readers, source=source, output=traced))
        bound_rows.append(dict(
            gap=item["gap"], hidden=item["hidden"], stable_above=maximum,
            eventual_minimum_alphabet=stable_alphabet, finite_overlap_checked=checked,
            larger_ring_replays=large_ring_replays,
        ))
    return bound_rows


def count_reader_maps(size, reduced, deadline):
    """Count all absolute reader maps satisfying the modular diagram."""
    _, _, roots, residuals, forbidden, external = reduced
    if any(value % size for value in residuals) or any(value % size == 0 for value in forbidden):
        return 0
    if not external:
        return size ** roots

    depends = [set() for _ in range(roots)]
    for left, right, step in external:
        depends[right].add((left, step % size))
        depends[left].add((right, -step % size))
    order = sorted(range(roots), key=lambda node: (-len(depends[node]), node))
    assigned = {order[0]: 0}

    def count(depth):
        if process_time() >= deadline:
            raise Capped
        node = order[depth]
        excluded = {(assigned[other] + step) % size for other, step in depends[node]
                    if other in assigned}
        if depth == len(order) - 1:
            return size - len(excluded)
        subtotal = 0
        for site in range(size):
            if site not in excluded:
                assigned[node] = site
                subtotal += count(depth + 1)
        assigned.pop(node, None)
        return subtotal

    return size * count(1)


def partitions_of_outputs():
    unique = {}
    for gap, hidden, target in target_menu():
        pattern = canonical(target)
        unique.setdefault(pattern, []).append((gap, hidden))
    return unique


def matching_named_cases(size, alphabet, target, shared, deadline):
    total = 0
    for word, reduced in diagrams(target, shared):
        if process_time() >= deadline:
            raise Capped
        active = max(word) + 1
        if active > alphabet:
            break
        matching_maps = count_reader_maps(size, reduced, deadline)
        possible_names = prod(range(alphabet - active + 1, alphabet + 1))
        total += possible_names * matching_maps * size ** (alphabet - active)
    return total


def shared_rotating(size, readers, source):
    ring = list(range(size))
    hold = size
    trace = []
    for clock, letter in enumerate(source):
        site = (readers[letter] - clock) % size
        trace.append(ring[site])
        ring[site], hold = hold, ring[site]
    return tuple(trace)


def check_counts(fixtures, deadline):
    compared_private = compared_shared = shared_traces = 0
    for row in fixtures["tiny_grid"]:
        size = row["ring_size"]
        alphabet = row["alphabet_size"]
        for gap, hidden, target in target_menu():
            if gap is None:
                # The W092 grid includes both width-seven starts per trace.
                assert row["exact_hits"] == 0
                expected = 0
            else:
                expected = row["gap_hits"][gap - 1][hidden]
            assert matching_named_cases(size, alphabet, target, False, deadline) == expected
            compared_private += 1

    for size, alphabet in product(range(2, 4), range(1, 4)):
        counts = Counter()
        widths = (7, 8)
        reader_maps = tuple(product(range(size), repeat=alphabet))
        for width in widths:
            for source, readers in product(product(range(alphabet), repeat=width), reader_maps):
                trace = shared_rotating(size, readers, source)
                shared_traces += 1
                if width == 7:
                    counts[None, None] += pairwise_match(trace)
                    continue
                for gap in GAPS:
                    if pairwise_after_omission(trace, gap):
                        counts[gap, hidden_class(trace, gap)] += 1
        for gap, hidden, target in target_menu():
            assert matching_named_cases(size, alphabet, target, True, deadline) == counts[gap, hidden]
            compared_shared += 1
    return dict(private_comparisons=compared_private,
                shared_comparisons=compared_shared, shared_traces=shared_traces)


def rates(deadline):
    targets = partitions_of_outputs()
    rows = []
    for shared, alphabet in product((False, True), (27, 30)):
        size = 82 if shared else 83 - alphabet
        exact = matching_named_cases(size, alphabet, TARGET, shared, deadline)
        exact_sample_space = size**alphabet * alphabet**7
        relaxed_sample_space = size**alphabet * alphabet**8
        relaxed_targets = []
        relaxed = 0
        gap_counts = Counter()
        for target, placements in targets.items():
            if len(target) == 7:
                continue
            count = matching_named_cases(size, alphabet, target, shared, deadline)
            relaxed_targets.append(dict(target=target, placements=placements, count=count))
            relaxed += count
            for gap, _ in placements:
                gap_counts[gap] += count
        rows.append(dict(
            arm="shared" if shared else "private", alphabet=alphabet, ring=size,
            exact=as_numbers(Fraction(exact, exact_sample_space)),
            relaxed_any=as_numbers(Fraction(relaxed, relaxed_sample_space)),
            relaxed_by_gap={gap: as_numbers(Fraction(gap_counts[gap], relaxed_sample_space)) for gap in GAPS},
            relaxed_targets=relaxed_targets,
        ))
    return rows


def main():
    begin = perf_counter()
    deadline = process_time() + CPU_LIMIT
    finite = json.loads((RESULTS / "omission.json").read_text(encoding="utf-8"))
    preflight = json.loads((RESULTS / "preflight.json").read_text(encoding="utf-8"))
    try:
        modulus = arbitrary_modulus(finite, deadline)
        calibration = check_counts(preflight, deadline)
        opportunity = rates(deadline)
    except Capped:
        record("modulus_and_rates.json", dict(status="UNKNOWN", cpu_limit=CPU_LIMIT))
        print("Model count reached its cap.")
        return
    receipt = dict(
        status="COMPLETE", cpu_limit=CPU_LIMIT, seconds=perf_counter() - begin,
        arbitrary_modulus=modulus, calibration=calibration, opportunity=opportunity,
    )
    record("modulus_and_rates.json", receipt)
    print(json.dumps(dict(
        seconds=receipt["seconds"], checked=calibration,
        maximum_stability_bound=max(row["stable_above"] for row in modulus),
        eventual=[(row["gap"], row["hidden"], row["eventual_minimum_alphabet"])
                  for row in modulus if row["eventual_minimum_alphabet"] is not None],
        opportunity=[(row["arm"], row["alphabet"], row["exact"]["approximate"],
                      row["relaxed_any"]["approximate"]) for row in opportunity],
    )))


if __name__ == "__main__":
    main()
