"""Score the few Noita tree assignments with a potentially literal copy."""

from collections import defaultdict
from itertools import combinations
from random import Random

from ts1875_stage0 import check
from ts1875_tree import Scanner, forks, score, tree


def equality(texts, p, q, width, a, b):
    return (p + width <= len(texts[a]) and q + width <= len(texts[b])
            and texts[a][p:p + width] == texts[b][q:q + width])


def window_anchors(texts, pairs, windows):
    """Index by the whole copied string and the exact shared source prefix."""
    depths = {(a, b): depth for a, b, depth in pairs}
    hits = defaultdict(set)
    by_pair = defaultdict(list)
    for window_id, window in enumerate(windows):
        a, p, b, q, width = window
        depth = depths[a, b]
        right = defaultdict(dict)
        for j, text in enumerate(texts):
            if len(text) >= q + width and len(text) > depth:
                key = text[:depth], text[q:q + width]
                right[key].setdefault(text[depth], []).append(j)
        for i, text in enumerate(texts):
            if len(text) < p + width or len(text) <= depth:
                continue
            key = text[:depth], text[p:p + width]
            for diverging, choices in right.get(key, {}).items():
                if diverging != text[depth]:
                    for j in choices:
                        hits[a, b, i, j].add(window_id)
        by_pair[a, b].append(window_id)
    return hits, by_pair


def constraints(texts, windows, ties):
    def copy(p, q, width):
        return lambda a, b: equality(texts, p, q, width, a, b)

    def tied(p):
        return lambda a, b: p < min(len(texts[a]), len(texts[b])) and texts[a][p] == texts[b][p]

    return ([(0, a, b, copy(p, q, width)) for a, p, b, q, width in windows]
            + [(1, a, b, tied(p)) for a, b, p in ties])


def positives(scanner, node, texts, pairs, windows, ties, min_ties):
    hits, by_pair = window_anchors(texts, pairs, windows)
    expected = []
    copy_requirements = constraints(texts, windows, ())
    qualifying_constraints = constraints(texts, windows, ties)
    candidates = set()
    first_copy = {}
    counters = defaultdict(int)
    for (a, b, i, j), ids in hits.items():
        first_copy.setdefault((a, b), []).append((i, j, ids))
    for pair, ids in by_pair.items():
        compatible = [(i, j) for i, j, scored in first_copy.get(pair, ()) if scored.issuperset(ids)]
        expected.append((len(compatible), pair, compatible))
    if expected:
        smallest, (a, b), compatible = min(expected)
        if smallest:
            for i, j in compatible:
                check()
                for indexes in scanner.anchored(node, texts, {a: i, b: j}, copy_requirements, (0, 0)):
                    counters["all_windows"] += 1
                    if counters["all_windows"] % 1024 == 0:
                        check()
    for a, b, i, j in hits:
        check()
        for indexes in scanner.anchored(node, texts, {a: i, b: j}, qualifying_constraints,
                                        (len(windows) - 1, len(ties) - min_ties)):
            assert tuple(indexes) != ()
            candidates.add(indexes)
    return dict(anchors=len(hits), all_windows=counters["all_windows"],
                anchors_for_all_windows=[[list(pair), number] for number, pair, _ in sorted(expected)],
                positive_candidates=sorted(candidates))


def correctness(seed):
    rng = Random(seed)
    example = ["aanbcxyz", "aaxbcxyz", "abbccxyz", "abdezyx", "xbcfqrs", "aacccxyz", "abcdfqrs"]
    pairs = forks([example[i] for i in [0, 1, 2, 3]])
    node = tree(pairs, 4)
    scanner = Scanner(example)
    rows = list(scanner.rows(node))
    assert len(rows) == scanner.count(node) == len({scanner.unrank(node, i) for i in range(len(rows))})
    assert set(rows) == {scanner.unrank(node, i) for i in range(len(rows))}
    for _ in range(20):
        windows = []
        for a, b in combinations(range(4), 2):
            windows.append((a, rng.randrange(3, 6), b, rng.randrange(3, 6), rng.randint(1, 2)))
        ties = [(0, 2, 4), (1, 2, 5), (0, 3, 6)]
        minimum = rng.randrange(len(ties) + 1)
        result = positives(scanner, node, example, pairs, windows, ties, minimum)
        scores = {r: score([example[i] for i in r], windows, ties) for r in rows}
        assert result["positive_candidates"] == sorted(
            r for r, s in scores.items() if s["w"] >= 1 and s["t"] >= minimum)
        assert result["all_windows"] == sum(s["w"] == len(windows) for s in scores.values())
    return dict(cases=20, assignments_per_case=len(rows))
