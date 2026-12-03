#!/usr/bin/env python3
"""Verify canonical and noncanonical pairs with the survivor's Hall pressure."""

import random
import time
from collections import Counter

import audit
import screen
from controls import MARKERS, literal_extensions, visible_pattern
from audit_deadlines import greedy_decode, greedy_encode


def has_unique_pairs(codes):
    pairs = list(zip(codes, codes[1:]))
    return len(set(pairs)) == len(pairs)


def fill_tail(codes, length, rng, partner=None, seed_palette=range(screen.D)):
    for _ in range(len(codes), length):
        alphabet = list(seed_palette)
        rng.shuffle(alphabet)
        for seed in alphabet:
            trial = [*codes, seed]
            extensions, _ = literal_extensions(trial, screen.D)
            if len(extensions) != len(set(extensions)) or not has_unique_pairs(trial):
                continue
            if partner is not None and not has_unique_pairs([*partner, seed]):
                continue
            codes.append(seed)
            if partner is not None:
                partner.append(seed)
            break
        else:
            raise AssertionError("all seeds would repeat an extension or a code pair")
    return codes


def fixture(rng, chained):
    opening = [0, 1, 2, *rng.sample(range(3, 13), 10), 13, 14, 15]
    middle = rng.sample(range(16, 26), 10)
    chosen = 45 if chained else 46
    after_current_code = 46 if chained else 2
    first = [
        *opening, 0, after_current_code, *middle, 0, chosen, 26, 47, *range(48, 66)
    ]
    other_first = first.copy()
    other_first[29], other_first[31] = other_first[31], other_first[29]
    fill_tail(first, 70, rng, other_first)
    unary = [29, *range(30, 48), 17]
    seeds = rng.sample(range(16, 28), 12)
    third = fill_tail([*seeds, 0, 28], 18, rng)
    fourth_palette = [seed for seed in range(screen.D) if seed not in (13, 28)]
    fourth = fill_tail([14, 15], 26, rng, seed_palette=fourth_palette)
    return (first, unary, third, fourth), (other_first, unary, third, fourth)


def grade(codes, expected_duplicate):
    literal_next = 0
    for segment_index, segment in enumerate(codes):
        source, next_cases = greedy_decode(segment, screen.D)
        is_bad = greedy_encode(source, screen.D) != segment
        assert is_bad == (expected_duplicate and segment_index == 0)
        assert has_unique_pairs(segment)
        literal_next += next_cases

    visible, chart = visible_pattern(codes, 1)
    # The first-use naming is relabelled back to the supplied synthetic index
    # identities so the two variants use exactly the same visible names.
    symbols = tuple(MARKERS[1] if label in MARKERS else chart[label] for label in visible)
    cells = tuple(enumerate(symbols, 1))
    profile, domains, segments, duplicates, checks, joins = screen.analyze(
        cells, MARKERS, 1, screen.D
    )
    distances = {label: entry.deadline for label, entry in profile.items()}
    curve = {j: sum(deadline <= j for deadline in distances.values())
             for j in sorted(set(distances.values()))}
    assert tuple(j for j, count in curve.items() if screen.D + j == count) == tuple(range(13, 19))
    assert len(domains) == 66
    assert all(label in domain for label, domain in domains.items())
    assert screen.forced_indices(domains)[47] == 47
    assert [len(segment) for segment in segments] == [70, 20, 18, 26]
    replay, same_code = audit.inspect_boundaries(
        segments, screen.forced_indices(domains), screen.D
    )
    assert same_code == checks
    assert [(row["segment"], *row["local_boundaries"]) for row in replay] == duplicates
    assert bool(duplicates) == expected_duplicate
    if expected_duplicate:
        assert (0, 16, 28) in duplicates
    assert literal_next >= 18
    return {
        "domains": domains, "histogram": Counter(symbols),
        "next_index_cases": literal_next, "same_current_code_pairs": checks,
        "forced_parent_joins": len(joins), "duplicates": duplicates,
    }


def main():
    start = time.perf_counter()
    rng = random.Random(20261203464)
    rows = []
    for chained in (False, True):
        for _ in range(16):
            canonical, transposed = fixture(rng, chained)
            positive = grade(canonical, False)
            negative = grade(transposed, True)
            assert positive.pop("domains") == negative.pop("domains")
            assert positive.pop("histogram") == negative.pop("histogram")
            rows.append({"chained": chained, "canonical": positive, "transposed": negative})
    screen.save("matched_controls.json", {
        "pairs": rows, "elapsed_seconds": time.perf_counter() - start,
    })
    print("Matched controls: 32 canonical controls pass, 32 decoder-accepted partners rejected")


if __name__ == "__main__":
    main()
