"""Rank and filter the Noita opening portfolio, keeping the unchecked tail."""

from collections import Counter, defaultdict
from ctypes import CDLL, POINTER, c_int, c_uint8, c_uint32
from functools import lru_cache
from itertools import combinations
from time import process_time

from os1967_filter import Census, forced_equalities, members, weighted_histogram

CARDS = 83
WIDTH = 16
ALPHABET = 27


class Checker:
    def __init__(self, library):
        self.native = CDLL(str(library)).sm1968_check
        self.native.argtypes = (POINTER(c_uint8), POINTER(c_uint32), *([c_int] * 5))
        self.native.restype = c_int

    def panel(self, glyphs, n=CARDS, width=WIDTH, alphabet=ALPHABET):
        bodies, k = len(glyphs), len(glyphs[0])
        assert 1 <= bodies <= 9 and 1 <= k < n <= CARDS and k <= 24
        assert 0 <= width <= n and all(len(row) == k for row in glyphs)
        assert all(0 <= g < n for row in glyphs for g in row)
        grid = (c_uint8 * (bodies * k))(*(g for row in glyphs for g in row))
        masks = (c_uint32 * bodies)()

        def check(rows):
            masks[:] = rows
            return self.native(grid, masks, bodies, k, n, width, alphabet)

        return check


def ranked(census, limit, tick):
    """Stream the first ranks in the 1967 tie order, caching only small subtrees."""
    k = census.k
    bits = (1 << k) - 1
    small_limit = 24

    def descend(state, score):
        _, t, _, _ = state
        for spaces, cost, children in census.edges(state):
            remainder = score - cost
            if not census.count_at(children, remainder):
                continue
            here = sum(1 << (k * i + t) for i in members(spaces))
            for scores, _ in census.options(children, remainder):
                yield from merge(children, scores, 0, here)

    @lru_cache(maxsize=4096)
    def small(state, score):
        return tuple(descend(state, score))

    def subtree(state, score):
        if census.count_at((state,), score) <= small_limit:
            return small(state, score)
        return descend(state, score)

    def merge(children, scores, i, packed):
        if i == len(children):
            yield packed
        else:
            for value in subtree(children[i], scores[i]):
                yield from merge(children, scores, i + 1, packed | value)

    seen = 0
    if not limit:
        return
    try:
        for score, count in enumerate(census.coefficients(census.roots)):
            if not count:
                continue
            for packed in subtree(census.roots[0], score):
                if not seen % 256:
                    tick()
                yield score, [(packed >> (k * i)) & bits for i in range(census.bodies)]
                seen += 1
                if seen == limit:
                    return
    finally:
        small.cache_clear()


def guesses(counts):
    weights, _ = weighted_histogram(counts)
    total = sum(weights)
    result = {}
    for percent in (50, 90):
        before = size = 0
        result[str(percent)] = None
        if not total:
            continue
        for count, weight in zip(counts, weights, strict=True):
            if (before + weight) * 100 >= total * percent:
                per = 100 * (weight // count)
                result[str(percent)] = size + (total * percent - 100 * before + per - 1) // per
                break
            before += weight
            size += count
    return result


def arm_result(glyphs, costs, limit, check, tick, planted=None):
    started = process_time()
    census = Census(glyphs, costs, tick)
    try:
        counts = census.coefficients(census.roots)
        true_rank = None
        if planted is not None:
            true_rank = census.rank(planted)
            assert true_rank is not None, 'Planted schedule lost by 1967 census'
        tested, failed, reasons = Counter(), Counter(), Counter()
        scan_started = process_time()
        for score, masks in ranked(census, limit, tick):
            tested[score] += 1
            code = check(masks)
            if code:
                reasons[code] += 1
                failed[score] += 1
        scan_cpu = process_time() - scan_started
    finally:
        census.clear()

    test_counts = [tested[i] for i in range(len(counts))]
    rejects = [failed[i] for i in range(len(counts))]
    retained = [a - b for a, b in zip(counts, rejects, strict=True)]
    top_kept = [a - b for a, b in zip(test_counts, rejects, strict=True)]
    old_mass = sum(weighted_histogram(counts)[0])
    test_mass = sum(weighted_histogram(test_counts)[0])
    kept_mass = sum(weighted_histogram(retained)[0])
    top_kept_mass = sum(weighted_histogram(top_kept)[0])
    old_total, n_tested, n_kept = sum(counts), sum(test_counts), sum(top_kept)
    assert n_tested == min(limit, old_total)
    return dict(
        survivors_1967=old_total, survivors_kept=sum(retained), checked=n_tested,
        checked_survived=n_kept, unchecked_retained=old_total - n_tested,
        prior_share_checked=test_mass / old_mass if old_mass else None,
        prior_share_kept=kept_mass / old_mass if old_mass else None,
        prior_share_kept_within_checked=top_kept_mass / test_mass if test_mass else None,
        guesses_1967=guesses(counts), guesses_kept=guesses(retained),
        guesses_checked_kept=guesses(top_kept), planted_rank_1967=true_rank,
        cpu_seconds=round(process_time() - started, 6),
        scan_cpu_seconds=round(scan_cpu, 6),
        first_failure_counts=reasons,
        score_histogram_1967=[[i, n] for i, n in enumerate(counts) if n],
        score_histogram_rejected=[[i, n] for i, n in failed.items()],
    )


def equalities(glyphs, masks, checked):
    inherited = forced_equalities(glyphs, masks)
    if not checked:
        return inherited
    # The last space card is at q in every child anchor. Equal ages force equal readers.
    incoming = defaultdict(list)
    for row, mask in enumerate(masks):
        last = None
        for t, glyph in enumerate(glyphs[row]):
            if last is not None and glyph == glyphs[row][last]:
                incoming[t - last - 1].append((row, t))
            if mask & (1 << t):
                last = t
    added = {(a, b) for group in incoming.values() for a, b in combinations(group, 2)
             if a[0] != b[0]}
    return sorted(set(inherited) | added)
