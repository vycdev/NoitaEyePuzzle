"""Allocate contiguous known starts using only synthetic glyph observations."""
from itertools import combinations, permutations


def opening_lengths(glyphs):
    """Return the shared-prefix length for each unordered pair of bodies."""
    return [
        (i, j, next((t for t, (a, b) in enumerate(zip(glyphs[i], glyphs[j])) if a != b),
                    min(len(glyphs[i]), len(glyphs[j]))))
        for i, j in combinations(range(len(glyphs)), 2)
    ]


def pair_coverage(glyphs, cuts):
    pairs = {
        (line[t - 1], line[t])
        for line, cut in zip(glyphs, cuts, strict=True)
        for t in range(1, cut)
    }
    return len(pairs)


def allocate(glyphs, lengths, standard, radius=12):
    assert tuple(map(len, glyphs)) == tuple(lengths)
    assert all(0 <= cut <= length for cut, length in zip(standard, lengths, strict=True))
    openings = [0] * len(lengths)
    for i, j, shared in opening_lengths(glyphs):
        openings[i] = max(openings[i], shared)
        openings[j] = max(openings[j], shared)
    assert all(cut >= opening for cut, opening in zip(standard, openings, strict=True))
    lows = [max(opening, cut - radius) for opening, cut in zip(openings, standard, strict=True)]
    highs = [min(length, cut + radius) for length, cut in zip(lengths, standard, strict=True)]
    cuts = tuple(standard)
    coverage = pair_coverage(glyphs, cuts)
    initial = coverage
    exchanges = []
    while True:
        best = None
        for donor, recipient in permutations(range(len(cuts)), 2):
            if cuts[donor] <= lows[donor] or cuts[recipient] >= highs[recipient]:
                continue
            proposal = list(cuts)
            proposal[donor] -= 1
            proposal[recipient] += 1
            candidate = (-pair_coverage(glyphs, proposal), tuple(proposal))
            if -candidate[0] > coverage and (best is None or candidate < best):
                best = candidate
        if best is None:
            break
        negative, cuts = best
        coverage = -negative
        exchanges.append(dict(cuts=cuts, coverage=coverage))
    return dict(standard=tuple(standard), cuts=cuts, opening_minimum=tuple(openings),
                standard_pairs=initial, new_pairs=coverage, extra_pairs=coverage - initial,
                relocated=sum(max(new - old, 0) for new, old in zip(cuts, standard, strict=True)),
                exchanges=exchanges)


def export_crib(plaintext, lengths, cuts, alphabet):
    assert tuple(map(len, plaintext)) == tuple(lengths)
    crib = []
    for body, length, cut in zip(plaintext, lengths, cuts, strict=True):
        assert 0 <= cut <= length
        start = body[:cut]
        assert all(type(letter) is int and 0 <= letter < alphabet for letter in start)
        crib.append(start + [None] * (length - cut))
    return crib


def toy():
    """Enumerate all small vectors independently and compare every greedy step."""
    from itertools import product

    glyphs = ((0, 1, 0, 1, 2), (0, 1, 3, 4, 0), (0, 1, 5, 3, 2))
    standard = (4, 3, 3)
    minimum, radius = (2, 2, 2), 2
    vectors = {}
    for vector in product(range(6), repeat=3):
        if (sum(vector) == sum(standard) and all(
                cut >= lo and abs(cut - ref) <= radius
                for cut, lo, ref in zip(vector, minimum, standard, strict=True))):
            transitions = sorted((body[t], body[t + 1])
                                 for body, cut in zip(glyphs, vector, strict=True)
                                 for t in range(cut - 1))
            vectors[vector] = sum(t == 0 or pair != transitions[t - 1]
                                  for t, pair in enumerate(transitions))
    expected = []
    cuts = standard
    while True:
        neighbors = sorted(
            (-score, vector) for vector, score in vectors.items()
            if score > vectors[cuts] and sum(abs(a - b) for a, b in zip(vector, cuts)) == 2
        )
        if not neighbors:
            break
        neg, cuts = neighbors[0]
        expected.append(dict(cuts=cuts, coverage=-neg))
    result = allocate(glyphs, (5, 5, 5), standard, radius)
    assert result["opening_minimum"] == minimum and result["exchanges"] == expected
    assert cuts == (3, 3, 4) and vectors[standard] == 4 and vectors[cuts] == 5
    plaintext = [[0, 1, 1, 0, 0], [0, 1, 2, 2, 0], [0, 1, 3, 1, 2]]
    for vector in vectors:
        expected_crib = [[None if i >= vector[b] else x for i, x in enumerate(line)]
                         for b, line in enumerate(plaintext)]
        assert export_crib(plaintext, (5, 5, 5), vector, 4) == expected_crib
    return dict(feasible_vectors=len(vectors), expected_exchanges=expected, allocation=result,
                checked_exports=len(vectors))
