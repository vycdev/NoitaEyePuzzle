"""Direct permutation replay and counting certificates, independent of closure."""

from itertools import combinations


def inverse(permutation):
    return {value: index for index, value in enumerate(permutation)}


def replay(size, maps, witness):
    charts, pairs = witness["charts"], witness["pairs"]
    assert charts[0] == list(range(size))
    assert all(sorted(chart) == list(range(size)) for chart in charts)
    assert len(pairs) == len(maps)
    inverses = [inverse(chart) for chart in charts]
    checked = 0
    for arrows, (start, end) in zip(maps, pairs):
        for x, y in arrows:
            assert inverses[end][charts[start][x]] == y, (start, end, x, y)
            checked += 1
    return checked


def conflict(left, right):
    """Return a concrete contradiction to a common injective function."""
    for x, y in left:
        for u, v in right:
            if (x == u and y != v) or (x != u and y == v):
                return [[x, y], [u, v]]
    return None


def ordered_pair_certificate(maps):
    witnesses, compatible = [], []
    for a, b in combinations(range(len(maps)), 2):
        obstruction = conflict(maps[a], maps[b])
        if obstruction:
            witnesses.append({"maps": [a, b], "arrows": obstruction})
        else:
            compatible.append([a, b])
    nonidentity = [next(([x, y] for x, y in arrows if x != y), None) for arrows in maps]
    return {"conflicts": witnesses, "compatible": compatible, "nonidentity": nonidentity}
