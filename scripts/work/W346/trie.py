"""Literal PLST membership and a suffix-list replay, from Nakashima et al. §3.1."""

from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import product

END = -1


def previous_encoding(word):
    last = {}
    encoded = []
    for i, symbol in enumerate(word):
        if symbol < 0:
            encoded.append(symbol)
        else:
            encoded.append(i - last[symbol] if symbol in last else 0)
            last[symbol] = i
    return tuple(encoded)


def literal_membership(word):
    """Store each trie node and an occurrence, then follow implicit suffix links."""
    terminated = (*word, END)
    endings = [previous_encoding(terminated[start:]) for start in range(len(terminated))]
    children = [{}]
    witnesses = [(0, 0)]
    paths = []
    for start, encoded in enumerate(endings):
        node = 0
        path = [node]
        for depth, token in enumerate(encoded, 1):
            child = children[node].get(token)
            if child is None:
                child = len(children)
                children[node][token] = child
                children.append({})
                witnesses.append((start, depth))
            path.append(child)
            node = child
        paths.append(path)

    type_one = [index == 0 or len(edges) != 1 for index, edges in enumerate(children)]
    primary = set()
    secondary = set()
    for node, (start, depth) in enumerate(witnesses):
        if type_one[node]:
            primary.add(endings[start][:depth])
        elif type_one[paths[start + 1][depth - 1]]:
            secondary.add(endings[start][:depth])
    assert len(secondary) < 2 * len(terminated)
    return primary, secondary


def longest_common_prefix(left, right):
    for i, (a, b) in enumerate(zip(left, right)):
        if a != b:
            return i
    return min(len(left), len(right))


def compressed_membership(word):
    """Recover compact-tree branches from adjacent sorted suffixes, then invert links."""
    distances = [0] * len(word) + [END]
    positions = defaultdict(list)
    for i, symbol in enumerate(word):
        if symbol < 0:
            distances[i] = symbol
        else:
            positions[symbol].append(i)
    for places in positions.values():
        for earlier, later in zip(places, places[1:]):
            distances[later] = later - earlier
    endings = [tuple(0 if gap > offset else gap
                     for offset, gap in enumerate(distances[start:]))
               for start in range(len(distances))]
    sorted_starts = sorted(range(len(endings)), key=endings.__getitem__)
    ordered = [endings[start] for start in sorted_starts]
    branches = {()}
    for left, right in zip(ordered, ordered[1:]):
        branches.add(left[:longest_common_prefix(left, right)])
    type_one = branches | set(endings)

    # Each non-leaf suffix-link target occurs at every suffix beginning with its
    # path label. Each such occurrence with a left cell gives a candidate source.
    type_two = set()
    for target in branches:
        lo = bisect_left(ordered, target)
        hi = bisect_left(ordered, target + (len(distances),))
        length = len(target) + 1
        for start in sorted_starts[lo:hi]:
            if start:
                candidate = endings[start - 1][:length]
                if candidate not in type_one:
                    type_two.add(candidate)
    return type_one, type_two


def finite_membership_checks():
    cases = Counter()
    for name, alphabet in [("parameter_only", (0, 1, 2)), ("mixed", (-2, 0, 1))]:
        for length in range(8):
            for word in product(alphabet, repeat=length):
                result = literal_membership(word)
                assert result == compressed_membership(word), word
                relabelled = tuple(symbol if symbol < 0 else (53 * symbol + 67) % 83
                                   for symbol in word)
                assert result == literal_membership(relabelled), word
                cases[name] += 1
    return dict(cases)
