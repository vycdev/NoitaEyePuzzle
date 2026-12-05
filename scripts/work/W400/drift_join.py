"""Necessary pair projections for the unchanged W400 row-drift model."""

from collections import defaultdict
from itertools import combinations


def chapter_differences(groups):
    """Record differences between letters joined by any of the at most two rows."""
    maps = [dict(row) for row in groups]
    assert len(maps) in (1, 2)
    if len(maps) == 2:
        left, right = maps
        common = set(left) & set(right)
        if common:
            letter = min(common)
            delta = left[letter] - right[letter]
            maps = [left | {symbol: (glyph + delta) % 83 for symbol, glyph in right.items()}]
    return {(a, b): (record[b] - record[a]) % 83 for record in maps for a, b in combinations(sorted(record), 2)}


def projected_links(first, second, common_letters):
    pairs = tuple(combinations(sorted(common_letters), 2))
    # A missing difference is a wildcard because disconnected components may shift independently.
    indexes = defaultdict(int)
    panels = defaultdict(int)
    for i, (window, _, _, differences) in enumerate(second):
        indexes[tuple(differences.get(pair, -1) for pair in pairs)] |= 1 << i
        panels[window.panel] |= 1 << i
    complete = {sig: mask for sig, mask in indexes.items() if -1 not in sig}
    wildcard = tuple((sig, mask) for sig, mask in indexes.items() if -1 in sig)
    cache = {}
    links = []
    for window, _, _, differences in first:
        projection = tuple(differences.get(pair, -1) for pair in pairs)
        if projection not in cache:
            mask = 0
            if -1 not in projection:
                mask = complete.get(projection, 0)
                search = wildcard
            else:
                search = indexes.items()
            for signature, candidates in search:
                if all(a == b or a < 0 or b < 0 for a, b in zip(projection, signature)):
                    mask |= candidates
            cache[projection] = mask
        links.append(cache[projection] & ~panels[window.panel])
    return links


def bit_indices(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def joined(local, compatibility):
    """Join pairwise necessary projections before the exact three-title decision."""
    variants = [tuple((window, groups, slopes, chapter_differences(groups))
                      for window, profiles in options.items() for groups, slopes in profiles) for options in local]
    if not all(variants):
        return set(), set()
    alphabets = [{letter for row in options[0][1] for letter, _ in row} for options in variants]
    a, b, c = variants
    ab = projected_links(a, b, alphabets[0] & alphabets[1])
    ac = projected_links(a, c, alphabets[0] & alphabets[2])
    bc = projected_links(b, c, alphabets[1] & alphabets[2])
    private, common = set(), set()
    for i, (where_a, groups_a, slopes_a, _) in enumerate(a):
        for j in bit_indices(ab[i]):
            where_b, groups_b, slopes_b, _ = b[j]
            for k in bit_indices(ac[i] & bc[j]):
                where_c, groups_c, slopes_c, _ = c[k]
                triple = (where_a, where_b, where_c)
                if triple in common:
                    continue
                shared_slope = slopes_a & slopes_b & slopes_c
                if triple in private and not shared_slope:
                    continue
                if compatibility(groups_a + groups_b + groups_c) != 'compatible':
                    continue
                private.add(triple)
                if shared_slope:
                    common.add(triple)
    return private, common
