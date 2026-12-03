"""Slope-independent exclusions from direct walks on registered arrows."""
from collections import Counter
from itertools import combinations

from screen import FAMILIES, P

MAX_DEPTH = 6


def partial_words(maps):
    actions = {}
    labels = set()
    for passage, pairs in maps.items():
        actions[passage] = dict(pairs)
        actions[-passage] = {y: x for x, y in pairs}
        labels.update(x for pair in pairs for x in pair)
    frontier = [((), dict(zip(sorted(labels), sorted(labels))))]
    for _ in range(MAX_DEPTH):
        following = []
        for word, prior in frontier:
            for move, action in actions.items():
                if word and word[-1] == -move:
                    continue
                image = {start: action[end] for start, end in prior.items() if end in action}
                if len(image) >= 2:
                    following.append((word + (move,), image))
        yield from following
        frontier = following


def signature(word, ids):
    return tuple(word.count(i) - word.count(-i) for i in ids)


def orbit_observations(image):
    sources = set(image)
    targets = set(image.values())
    paths, closed, visited = [], [], set()
    for start in sorted(sources - targets):
        path = [start]
        while path[-1] in image:
            path.append(image[path[-1]])
        paths.append(path)
        visited.update(path)
    for start in sorted(sources - visited):
        if start in visited:
            continue
        cycle = [start, image[start]]
        while cycle[-1] != start:
            cycle.append(image[cycle[-1]])
        closed.append(cycle)
        visited.update(cycle)
    assert visited == sources | targets
    return closed, paths


def inventories(family):
    yield {1: P}
    yield {P: 1}
    orders = (2, 41, 82) if family == "AGL" else (41,)
    for d in orders:
        yield {1: 1, d: (P - 1) // d}


def excludes_orbits(closed, paths, family):
    fixed = Counter(len(cycle) - 1 for cycle in closed)
    path_len = max(map(len, paths), default=0)
    for available in inventories(family):
        if any(available.get(length, 0) < count for length, count in fixed.items()):
            continue
        if not path_len or any(length >= path_len and count > fixed[length]
                               for length, count in available.items()):
            return False
    return True


def walk(word, start, physical):
    trail = []
    x = start
    for move in word:
        passage = abs(move)
        for offset, (a, b) in physical[passage]:
            if move < 0:
                a, b = b, a
            if a == x:
                trail.append([passage, offset, a, b])
                x = b
                break
        else:
            raise AssertionError((word, start, trail))
    return x, trail


def word_certificates(physical):
    maps = {i: tuple(arrow for _, arrow in rows) for i, rows in physical.items()}
    ids = tuple(maps)
    words = tuple(partial_words(maps))
    found = {}
    for word, image in words:
        closed, paths = orbit_observations(image)
        for family in FAMILIES:
            if family in found or not excludes_orbits(closed, paths, family):
                continue
            assert excludes_orbits(closed, paths, family)
            walks = {}
            for x, y in image.items():
                end, trail = walk(word, x, physical)
                assert end == y
                walks[x] = trail
            found[family] = {"kind": "incompatible affine cycle inventory", "word": word,
                             "closed_cycles": closed, "open_paths": paths, "walks": walks}
        if len(found) == len(FAMILIES):
            return found, len(words)
    indexed = [(word, image, signature(word, ids)) for word, image in words]
    for (first, f, u), (second, g, v) in combinations(indexed, 2):
        needed = 1 if u == v else 2
        equal, unequal = [], []
        for x in sorted(f.keys() & g.keys()):
            (equal if f[x] == g[x] else unequal).append(x)
        if len(equal) < needed or not unequal:
            continue
        starts = equal[:needed] + unequal[:1]
        walks = {}
        for x in starts:
            end_f, walk_f = walk(first, x, physical)
            end_g, walk_g = walk(second, x, physical)
            assert (end_f, end_g) == (f[x], g[x])
            walks[x] = [walk_f, walk_g]
        proof = {"kind": "same slope with contradictory agreement" if needed == 1
                 else "two agreements with contradictory disagreement",
                 "words": [first, second], "exponents": [u, v], "agree_at": equal[:needed],
                 "disagree_at": unequal[0], "walks": walks}
        for family in FAMILIES:
            found.setdefault(family, proof)
        return found, len(words)
    return found, len(words)
