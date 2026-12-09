"""Exhaustive two-fork action audit in reset glyph naming, sizes two to five."""

import json
from collections import Counter
from itertools import permutations, product
from time import perf_counter

from model import emit_trace, index_steps, utc
from screen import dump


def trace_decks(base, observations):
    deck = list(range(len(base)))
    for glyph in observations:
        prior_site = deck.index(glyph)
        read_site = base.index(prior_site)
        shifted = [None] * len(base)
        for site, old_site in enumerate(base):
            destination = read_site if site == 0 else 0 if site == read_site else site
            shifted[destination] = deck[old_site]
        assert shifted[0] == glyph
        yield read_site, shifted
        deck = shifted


def exhaustive(size):
    alphabet = tuple(range(size))
    counts = Counter()
    example = None
    all_continuations = [tuple(product(alphabet, repeat=width)) for width in range(3)]
    for base in permutations(alphabet):
        for ordered_heads in permutations(alphabet, 2):
            for continuations in all_continuations:
                for tail_a, tail_b in product(continuations, repeat=2):
                    a, b = (ordered_heads[0],) + tail_a, (ordered_heads[1],) + tail_b
                    actual_a = list(trace_decks(base, a))
                    actual_b = list(trace_decks(base, b))
                    assert emit_trace(base, alphabet, [r for r, _ in actual_a]) == list(a)
                    assert emit_trace(base, alphabet, [r for r, _ in actual_b]) == list(b)
                    steps = index_steps(base, alphabet, a, b)
                    map_before = alphabet
                    head_support = None
                    for t, (state, (r, deck_a), (s, deck_b)) in enumerate(zip(steps, actual_a, actual_b)):
                        rr, ss, guard, right_in_left, delta, deck_left = state
                        assert rr == r and ss == s and deck_left == deck_a
                        observed_map = tuple(deck_b[deck_a.index(glyph)] for glyph in alphabet)
                        assert tuple(delta) == observed_map
                        assert (r == s) == (a[t] == right_in_left)
                        assert map_before[right_in_left] == b[t]
                        assert (r == s) == (map_before == observed_map)
                        counts["clock_checks"] += 1
                        counts["zero_reader_clocks"] += r == 0 or s == 0
                        counts["raw_guard_equals_head_clocks"] += t == 0 and guard in ordered_heads
                        support = {guard, a[t], right_in_left}
                        if t == 0:
                            head_support = support
                            counts[f"head_support_{len(support)}"] += 1
                        if t == 1 and r != s and len(support) == 3 and len(head_support) == 3:
                            overlap = len(head_support & support)
                            counts[f"second_fork_full_support_intersection_{overlap}"] += 1
                            if example is None and overlap in (1, 2):
                                example = {"base": base, "left": a, "right": b,
                                           "reader_pairs": list(zip([r for r, _ in actual_a], [s for s, _ in actual_b])),
                                           "head_support": sorted(head_support), "branch_support": sorted(support),
                                           "relative_after_head": map_before, "relative_after_branch": observed_map}
                        map_before = observed_map
                    counts["pair_cases"] += 1
    return {"sites": size, "counts": counts, "intersecting_swap_witness": example}


def main():
    start_utc, start = utc(), perf_counter()
    rows = []
    for size in range(2, 6):
        rows.append(exhaustive(size))
        print(json.dumps(rows[-1]), flush=True)
    dump("tiny.json", {"utc_start": start_utc, "utc_end": utc(), "elapsed_seconds": perf_counter() - start,
                       "rows": rows})


if __name__ == "__main__":
    main()
