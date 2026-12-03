#!/usr/bin/env python3
"""Use literal seed strings and exhaustive small charts to test the screen."""

import random
import time
from collections import defaultdict
from itertools import product

import audit
import screen
from audit_deadlines import greedy_decode, greedy_encode


MARKERS = (1000, 1001)


def available_streams(seed_size, maximum_length, prefix=()):
    yield prefix
    if len(prefix) < maximum_length:
        for code in range(seed_size + len(prefix)):
            yield from available_streams(seed_size, maximum_length, (*prefix, code))


def literal_extensions(codes, seed_size):
    phrases = [(seed,) for seed in range(seed_size)]
    previous = ()
    extensions = []
    next_cases = 0
    for code in codes:
        if code == len(phrases):
            assert previous
            phrase = (*previous, previous[0])
            next_cases += 1
        else:
            assert 0 <= code < len(phrases)
            phrase = phrases[code]
        if previous:
            extension = (*previous, phrase[0])
            extensions.append(extension)
            phrases.append(extension)
        previous = phrase
    return extensions, next_cases


def visible_pattern(segments, omitted):
    labels = {}
    visible = []
    for j, codes in enumerate(segments):
        if j:
            visible.append(MARKERS[(j - 1) % 2])
        for code in codes[omitted if j == 0 else 0:]:
            visible.append(labels.setdefault(code, len(labels)))
    return tuple(visible), {label: code for code, label in labels.items()}


def collect(groups, segments, omitted, seed_size):
    visible, chart = visible_pattern(segments, omitted)
    extensions = tuple(tuple(literal_extensions(codes, seed_size)[0]) for codes in segments)
    groups[omitted, visible].append((chart, extensions))


def audit_groups(groups, seed_size):
    checks = rejections = witnesses = slots = 0
    for (omitted, visible), possibilities in groups.items():
        cells = tuple(enumerate(visible, 1))
        profile, domains, segments, duplicates, pairs, _ = screen.analyze(
            cells, MARKERS, omitted, seed_size
        )
        observed = {label: set() for label in domains}
        for chart, extensions in possibilities:
            for label, code in chart.items():
                observed[label].add(code)
            for segment, left, right in duplicates:
                assert extensions[segment][left] == extensions[segment][right]
        assert observed == {label: set(domain) for label, domain in domains.items()}
        deadlines = {label: entry.deadline for label, entry in profile.items()}
        curve = {j: sum(deadline <= j for deadline in deadlines.values())
                 for j in sorted(set(deadlines.values()))}
        alternative, _ = audit.prefix_domains(curve, deadlines, seed_size)
        assert alternative == domains
        independent, same_code = audit.inspect_boundaries(
            segments, screen.forced_indices(domains), seed_size
        )
        assert same_code == pairs
        assert [(row["segment"], *row["local_boundaries"]) for row in independent] == duplicates
        checks += len(possibilities)
        slots += sum(map(len, domains.values()))
        witnesses += len(duplicates)
        rejections += bool(duplicates)
    return {
        "patterns": len(groups), "chart_and_hidden_cases": checks,
        "supported_label_slots": slots, "rejected_patterns": rejections,
        "forced_duplicates": witnesses,
    }


def tiny_controls():
    rows = []
    for seed_size, maximum_length in ((1, 5), (2, 6), (3, 4)):
        groups = defaultdict(list)
        canonical = next_cases = streams = aliases = 0
        for codes in available_streams(seed_size, maximum_length):
            source, expected_next = greedy_decode(codes, seed_size)
            extensions, observed_next = literal_extensions(codes, seed_size)
            is_canonical = greedy_encode(source, seed_size) == list(codes)
            assert is_canonical == (len(set(extensions)) == len(extensions))
            assert expected_next == observed_next
            canonical += is_canonical
            next_cases += observed_next
            streams += 1
            collect(groups, (codes,), 0, seed_size)
            if codes:
                collect(groups, (codes,), 1, seed_size)
                aliases += codes[0] in codes[1:]
        rows.append({
            "seed_size": seed_size, "max_length": maximum_length, "streams": streams,
            "canonical": canonical, "next_index_events": next_cases, "hidden_alias_cases": aliases,
            **audit_groups(groups, seed_size),
        })

    segments = tuple(codes for codes in available_streams(2, 3) if codes)
    pairs = defaultdict(list)
    for first, second in product(segments, repeat=2):
        collect(pairs, (first, second), 1, 2)
    return rows, audit_groups(pairs, 2)


def fixed_code_check(segments, seed_size):
    visible, chart = visible_pattern(segments, 0)
    cells = screen.split_cells(enumerate(visible, 1), MARKERS, 0)
    duplicates, _, _ = screen.forced_extensions(cells, chart, seed_size)
    replay, _ = audit.inspect_boundaries(cells, chart, seed_size)
    assert duplicates == [(row["segment"], *row["local_boundaries"]) for row in replay]
    return duplicates


def hand_controls():
    next_codes = (0, 2, 3)
    source, next_cases = greedy_decode(next_codes, 2)
    assert next_cases == 2 and greedy_encode(source, 2) == list(next_codes)
    assert not fixed_code_check((next_codes,), 2)

    non_greedy = (0, 1, 0, 3)
    assert len(set(zip(non_greedy, non_greedy[1:]))) == 3
    source, _ = greedy_decode(non_greedy, 2)
    assert source == (0, 1, 0, 1, 0)
    assert greedy_encode(source, 2) == [0, 1, 2, 0]
    assert fixed_code_check((non_greedy,), 2) == [(0, 0, 2)]
    assert not fixed_code_check(((0, 1), (0, 1)), 2)

    # Two resets force slot 3 without identifying either of the two seed indices.
    visible, _ = visible_pattern(((0, 1, 3), non_greedy, (1, 2)), 1)
    _, domains, _, duplicates, _, _ = screen.analyze(
        tuple(enumerate(visible, 1)), MARKERS, 1, 2
    )
    assert duplicates == [(1, 0, 2)]
    assert domains[visible[1]] == (3,)
    return {"next_codes": next_codes, "next_cases": next_cases,
            "decoder_accepted_non_greedy": non_greedy, "reset_blocks_comparison": True,
            "forced_duplicate_unknown_chart": duplicates}


def full_size_controls():
    seeds = random.Random(20261203064)
    next_total = alias_total = assigned_slots = candidate_slots = 0
    forced_joins = matching_comparisons = 0
    for _ in range(32):
        rng = random.Random(seeds.getrandbits(64))
        seed_size = screen.D
        segments = []
        for length in (30, 45, 54):
            alphabet = list(range(seed_size))
            rng.shuffle(alphabet)
            motif = [rng.choice(alphabet[:8]) for _ in range(rng.randrange(3, 10))]
            source = [alphabet[0]] * rng.randrange(7, 25) + alphabet
            for _ in range(length):
                source.extend(motif if rng.randrange(3) == 0 else (rng.choice(alphabet),))
            codes = greedy_encode(source, seed_size)
            replayed, next_cases = greedy_decode(codes, seed_size)
            assert replayed == tuple(source)
            next_total += next_cases
            segments.append(codes)
        hidden = segments[0][0]
        alias_total += any(hidden in segment for segment in segments[1:])
        visible, chart = visible_pattern(segments, 1)
        cells = tuple(enumerate(visible, 1))
        profile, domains, separated, duplicates, checks, joins = screen.analyze(
            cells, MARKERS, 1, seed_size
        )
        assert all(chart[label] in domain for label, domain in domains.items())
        assert not duplicates
        alternative, equivalent_checks = audit.inspect_boundaries(
            separated, screen.forced_indices(domains), seed_size
        )
        assert not alternative and checks == equivalent_checks
        curve = {}
        deadlines = {label: entry.deadline for label, entry in profile.items()}
        for deadline in sorted(set(deadlines.values())):
            curve[deadline] = sum(value <= deadline for value in deadlines.values())
        replay, _ = audit.prefix_domains(curve, deadlines, seed_size)
        assert replay == domains
        assigned_slots += len(chart)
        candidate_slots += sum(seed_size + j for j in deadlines.values())
        forced_joins += len(joins)
        matching_comparisons += checks
    return {
        "plants": 32, "segments": 96, "next_index_cases": next_total,
        "hidden_alias_plants": alias_total, "true_slots_retained": assigned_slots,
        "candidate_slots_replayed": candidate_slots, "forced_parent_joins": forced_joins,
        "same_code_boundary_pairs": matching_comparisons,
    }


def main():
    start = time.perf_counter()
    tiny, reset = tiny_controls()
    receipt = {"tiny": tiny, "tiny_with_reset": reset, "hand": hand_controls(),
               "two_clear_D30": full_size_controls(), "elapsed_seconds": time.perf_counter() - start}
    screen.save("controls.json", receipt)
    print(f"Controls: {sum(row['streams'] for row in tiny)} fixed streams, "
          f"{reset['chart_and_hidden_cases']} two-segment cases, 32 D=30 plants")


if __name__ == "__main__":
    main()
