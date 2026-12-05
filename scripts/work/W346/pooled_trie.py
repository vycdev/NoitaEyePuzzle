"""Generalized suffix-trie branches that arise by combining different panels."""

from bisect import bisect_left
from collections import defaultdict
from functools import lru_cache
from itertools import product
from random import Random

from plants import pattern
from trie import longest_common_prefix, previous_encoding

MIN_LENGTH = 12
MIN_TIES = 3


@lru_cache(maxsize=1800)
def previous_suffixes(body, terminator):
    raw = (*body, terminator)
    return tuple(previous_encoding(raw[i:]) for i in range(len(raw)))


def suffix_list_branches(bodies, minimum=MIN_LENGTH, ties=MIN_TIES):
    ordered = sorted((suffix, p, start) for p, body in enumerate(bodies)
                     for start, suffix in enumerate(previous_suffixes(body, -p - 1)))
    labels = [row[0] for row in ordered]
    branches = set()
    for left, right in zip(labels, labels[1:]):
        length = longest_common_prefix(left, right)
        if length >= minimum and sum(token > 0 for token in left[:length]) >= ties:
            branches.add(left[:length])
    upper_pad = max(map(len, bodies)) + 1
    result = {}
    for node in branches:
        lo = bisect_left(labels, node)
        hi = bisect_left(labels, node + (upper_pad,))
        extensions = defaultdict(set)
        for label, panel, _ in ordered[lo:hi]:
            extensions[panel].add(label[len(node)])
        if len(extensions) > 1:
            result[node] = (all(len(options) == 1 for options in extensions.values()),
                            tuple(sorted((p, start, label[len(node)]) for label, p, start in ordered[lo:hi])))
    return result


@lru_cache(maxsize=1800)
def first_occurrence_suffixes(body, terminator):
    raw = (*body, terminator)
    result = []
    for start in range(len(raw)):
        seen = {}
        result.append(tuple(symbol if symbol < 0 else seen.setdefault(symbol, i)
                            for i, symbol in enumerate(raw[start:])))
    return tuple(result)


def partition_branches(bodies, minimum=MIN_LENGTH, ties=MIN_TIES):
    entries = [(p, start, suffix) for p, body in enumerate(bodies)
               for start, suffix in enumerate(first_occurrence_suffixes(body, -p - 1))]
    result = {}

    def visit(group, depth, inherited_ties):
        if len(group) < 2 or all(p == group[0][0] for p, _, _ in group):
            return
        children = defaultdict(list)
        for panel, start, suffix in group:
            children[suffix[depth]].append((panel, start, suffix))
        if len(children) > 1 and depth >= minimum and inherited_ties >= ties:
            last_seen = {}
            label = []
            for i, token in enumerate(group[0][2][:depth]):
                label.append(i - last_seen[token] if token in last_seen else 0)
                last_seen[token] = i
            by_panel = defaultdict(set)
            occurrences = []
            for following, entries in children.items():
                distance = following if following < 0 else depth - last_seen.get(following, depth)
                for panel, start, _ in entries:
                    by_panel[panel].add(following)
                    occurrences.append((panel, start, distance))
            result[tuple(label)] = (max(map(len, by_panel.values())) == 1, tuple(sorted(occurrences)))
        for token, members in children.items():
            if token >= 0:
                visit(members, depth + 1, inherited_ties + (token < depth))

    visit(entries, 0, 0)
    return result


def checked_branches(bodies, minimum=MIN_LENGTH, ties=MIN_TIES):
    result = suffix_list_branches(bodies, minimum, ties)
    assert result == partition_branches(bodies, minimum, ties)
    return result


def qualification():
    strings = [tape for length in range(5) for tape in product(range(3), repeat=length)]
    both = 0
    for a, b in product(strings, repeat=2):
        both += bool(checked_branches((a, b), minimum=1, ties=0))
    rng = Random(3462026120800)
    planted_hits = random_hits = 0
    for case in range(200):
        rows = []
        motif = pattern(17, rng)
        for panel in range(2):
            if case % 2 == 0:
                lookup = rng.sample(range(83), 24)
                mapped = tuple(lookup[role] for role in motif)
                filler = lookup[17:]
                rows.append(tuple(filler[:3 + panel]) + mapped + tuple(filler[3 + panel:]))
            else:
                raw = [rng.randrange(12)]
                for _ in range(23):
                    draw = rng.randrange(11)
                    raw.append(draw + (draw >= raw[-1]))
                rows.append(tuple(raw))
        branches = checked_branches(tuple(rows))
        if case % 2 == 0:
            planted_hits += bool(branches)
            # Distinct terminal symbols guarantee eventual branching along the
            # shared path even if some of the flanking equality patterns agree.
            pattern_key = previous_encoding(motif)
            assert any(label[:17] == pattern_key and extra for label, (extra, _) in branches.items())
        else:
            random_hits += bool(branches)
    return {"exhaustive_two_panel_tapes": len(strings) ** 2, "nonempty_finite": both,
            "planted_longer": planted_hits, "random_longer": random_hits}
