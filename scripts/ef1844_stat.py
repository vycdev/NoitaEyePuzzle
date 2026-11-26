"""End-aligned repeat measurements for the nine Noita puzzle messages."""

from collections import Counter
from itertools import combinations, product
from random import Random


PAIRS = tuple(combinations(range(9), 2))
ANCHORS = (0, 1)
SHIFTS = range(2, 31)
DRAW_COUNT = 9_999


def suffix(left, right):
    """Return maximal compatible length, equal-position pairs, and observed arrows."""
    forward, reverse, seen = {}, {}, Counter()
    length = equalities = 0
    for a, b in zip(reversed(left), reversed(right)):
        if forward.get(a, b) != b or reverse.get(b, a) != a:
            break
        forward[a], reverse[b] = b, a
        equalities += seen[a]
        seen[a] += 1
        length += 1
    return length, equalities, sorted(forward.items())


def signature(body, end):
    """First repeated glyph's two backward offsets, encoded as one integer.

    Before this event all glyphs are distinct. Two suffixes can share an
    equality iff their first repeat occurs at the same offset and points at
    the same previously visited position. Further conflicts can only shorten
    the maximal suffix to a point after that shared equality was admitted.
    """
    seen = {}
    for index in range(end - 1, -1, -1):
        value = body[index]
        if value in seen:
            return (end - index) * 128 + seen[value]
        seen[value] = end - index
    return 0


def patterns(body):
    names = {}
    return [names.setdefault(glyph, len(names)) for glyph in body]


def oracles():
    left = [4, 1, 2, 1, 3, 1]
    right = [8, 7, 8, 7, 6, 7]
    broken = [8, 7, 8, 5, 6, 7]
    # The two hand cases break injectivity and then forward consistency.
    assert suffix(left, right) == (5, 3, [(1, 7), (2, 8), (3, 6)])
    assert suffix(left, broken) == (2, 0, [(1, 7), (3, 6)])
    assert suffix(broken, left)[:2] == (2, 0)
    cases = [word for width in range(5) for word in product(range(3), repeat=width)]
    for a, b in product(cases, repeat=2):
        compatible = [(l, sum(a[i] == a[j] for i, j in combinations(range(len(a)-l, len(a)), 2)))
                      for l in range(1, min(len(a), len(b)) + 1)
                      if patterns(a[-l:]) == patterns(b[-l:])]
        expected = max(compatible, default=(0, 0))
        assert suffix(a, b)[:2] == expected
        assert (signature(a, len(a)) == signature(b, len(b)) != 0) == (expected[1] > 0)
    return {"planted_length_and_e": [5, 3], "broken_length_and_e": [2, 0],
            "broken_reverse_checked": True, "exhaustive_pairs": len(cases) ** 2}


def shifts(seed):
    import numpy as np

    rng = Random(seed)
    return np.array([[rng.choice(SHIFTS) for _ in range(9)] for _ in range(DRAW_COUNT)],
                    dtype=np.intp)


def null_scores(packet, offsets):
    import numpy as np

    values = np.zeros((len(ANCHORS), len(offsets)), dtype=np.uint8)
    for a in ANCHORS:
        signatures = np.zeros((9, SHIFTS.stop), dtype=np.int16)
        for i, body in enumerate(packet):
            for d in SHIFTS:
                signatures[i, d] = signature(body, len(body) - a - d)
        sampled = signatures[np.arange(9), offsets]
        for i, j in PAIRS:
            values[a] += (sampled[:, i] != 0) & (sampled[:, i] == sampled[:, j])
    return values


def nominal(packet):
    values = []
    for anchor in ANCHORS:
        ends = [body[:len(body)-anchor] for body in packet]
        pairs = [suffix(ends[i], ends[j]) for i, j in PAIRS]
        for (i, j), (_, e, _) in zip(PAIRS, pairs, strict=True):
            a = signature(ends[i], len(ends[i]))
            b = signature(ends[j], len(ends[j]))
            assert (a == b != 0) == (e > 0)
        values.append(pairs)
    return values


def summarize(packet, offsets, *, pair_details=False, audit=False):
    import numpy as np

    rows = nominal(packet)
    observed = [sum(e > 0 for _, e, _ in pairs) for pairs in rows]
    null = null_scores(packet, offsets)
    if audit:
        for r in (0, 1, 17, DRAW_COUNT - 1):
            for anchor in ANCHORS:
                ends = [body[:len(body) - anchor - int(d)]
                        for body, d in zip(packet, offsets[r], strict=True)]
                assert null[anchor, r] == sum(suffix(ends[i], ends[j])[1] > 0 for i, j in PAIRS)
    scan_null = null.max(axis=0)
    score = max(observed)
    above = int(np.count_nonzero(scan_null >= score))
    result = dict(score=score, exceedances=above, tail=(1 + above) / (1 + DRAW_COUNT),
                  shifted_q90=int(np.partition(scan_null, 8999)[8999]),
                  anchor_scores=observed,
                  anchor_exceedances=[int(np.count_nonzero(sample >= threshold))
                                      for sample, threshold in zip(null, observed, strict=True)],
                  anchor_max_adjusted_exceedances=[int(np.count_nonzero(scan_null >= threshold))
                                                   for threshold in observed])
    if pair_details:
        result["pairs"] = rows
        result["shifted_histograms"] = [np.bincount(v, minlength=37).tolist() for v in (*null, scan_null)]
    return result
