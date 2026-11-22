"""Finite oracles for COPYCYCLES83, with no target input."""

from collections import defaultdict
from itertools import combinations_with_replacement, permutations
from math import factorial
from random import Random

from cc1618_cycles import (
    Branch, Budget, complete, compose, cycle_type, group_charts, inverse,
    inverse_word, oracle_possible, shared_cycles, signature, split_chart,
    verify_result, verify_witness,
)


def walk_type(perm):
    unseen = set(range(len(perm)))
    lengths = []
    while unseen:
        first = unseen.pop()
        node, length = perm[first], 1
        while node != first:
            unseen.remove(node)
            node = perm[node]
            length += 1
        lengths.append(length)
    return tuple(sorted(lengths))


def completion_index(n):
    """Enumerate full permutations first, then index every submap."""
    index = defaultdict(set)
    for perm in permutations(range(n)):
        lengths = walk_type(perm)
        arrows = tuple(enumerate(perm))
        for mask in range(1 << n):
            partial = tuple(arrow for i, arrow in enumerate(arrows) if mask >> i & 1)
            index[partial].add(lengths)
    return index


def compare_join(n, arrows, expected):
    charts = [split_chart(n, pairs) for pairs in arrows]
    result = shared_cycles(charts, Budget(100_000, 1))
    wanted = "FEASIBLE" if expected else "IMPOSSIBLE"
    assert result["status"] == wanted
    if expected:
        counts = sorted({len(lengths) for lengths in expected})
        assert counts == list(range(counts[0], counts[-1] + 1))
        assert tuple(result["count_range"]) == (counts[0], counts[-1])
        for key in ("min_type", "max_type"):
            assert tuple(result[key]) in expected
    assert verify_result(charts, arrows, result, Budget(100_000, 1)) == "VERIFIED"
    return result


def explicit_examples():
    examples = {
        "legal": (6, [((0, 1), (1, 2), (2, 0)), ((0, 1), (1, 2))]),
        "impossible": (6, [((0, 1), (1, 2), (2, 0), (3, 3)),
                           ((0, 1), (1, 2), (2, 3))]),
        "stronger_upper_bound": (8, [((0, 1), (1, 0), (2, 3), (3, 4), (4, 5)),
                                     ((0, 1), (1, 2), (3, 4), (4, 5))]),
    }
    receipts = {}
    for name, (n, arrows) in examples.items():
        indexed = [set(), set()]
        for perm in permutations(range(n)):
            for pairs, types in zip(arrows, indexed):
                if all(perm[src] == dst for src, dst in pairs):
                    types.add(walk_type(perm))
        assert all(indexed)
        expected = set.intersection(*indexed)
        result = compare_join(n, arrows, expected)
        assert bool(expected) == (name != "impossible")
        if name == "stronger_upper_bound":
            assert result["count_range"] == (2, 2)
            assert result["baseline_intersection"] == (2, 4)
        receipts[name] = {"n": n, "arrows": arrows, "full_permutations_tested":
                          factorial(n),
                          "individual_types": [sorted(s) for s in indexed],
                          "shared_types": sorted(expected), "result": result}
    return receipts


def word_checks():
    # Separately evaluate signed words on all assignments in S3 x S3 x S3.
    cases = [((), (1, 2, -2, -1)), ((1, 2, -3), (2, -3, 1)),
             ((1, 2, -3), (3, -2, -1)), ((1, 2, -3), (2, 1, 2, -3, -2))]
    assert all(signature(a) == signature(b) for a, b in cases)
    checks = 0
    for a in permutations(range(3)):
        for b in permutations(range(3)):
            for c in permutations(range(3)):
                rows = {1: a, 2: b, 3: c, -1: inverse(a), -2: inverse(b), -3: inverse(c)}
                for left, right in cases:
                    products = []
                    for word in (left, right):
                        product = tuple(range(3))
                        for letter in word:
                            product = compose(product, rows[letter])
                        products.append(product)
                    assert cycle_type(products[0]) == cycle_type(products[1])
                    assert inverse_word(inverse_word(left)) == left
                    checks += 1
    # Different formal labels are allowed to evaluate to the same letter.
    assert signature((1,)) != signature((2,))
    aliased = {1: (1, 0, 2), 2: (1, 0, 2)}
    assert cycle_type(aliased[1]) == cycle_type(aliased[2])
    # Independent literal-copy contexts: same type and unequal full transport words.
    edges = [((0, 0), (1, 0)), ((2, 0), (3, 0)), ((1, 1), (3, 1))]
    for k in range(3):
        edges.extend([((0, 1 + k), (1, 2 + k)), ((2, 1 + k), (3, 2 + k))])
    branch = Branch([4, 5, 4, 5], edges)
    runs = [
        dict(i=0, s=1, j=1, t=2, n=3, arrows=[(0, 1)]),
        dict(i=0, s=2, j=1, t=3, n=2, arrows=[(1, 2)]),
        dict(i=1, s=4, j=0, t=3, n=1, arrows=[(0, 2)]),
        dict(i=2, s=1, j=3, t=2, n=3, arrows=[(2, 3)]),
    ]
    groups = group_charts(branch, runs)
    assert len(groups) == 1
    group = next(iter(groups.values()))
    assert sorted(len(chart["runs"]) for chart in group) == [1, 3]
    copies = next(chart for chart in group if len(chart["runs"]) == 3)
    assert cycle_type((1, 2, 0, 3)) == (1, 3)
    # The three orientations of the first copy union to the same known 3-cycle.
    assert split_chart(4, copies["arrows"]).fixed_lengths == (3,)
    identity = Branch([2, 2], [((0, k), (1, k)) for k in range(2)])
    rows = group_charts(identity, [dict(i=0, s=1, j=1, t=1, n=1, arrows=[(0, 0)])])
    assert list(rows) == [()]
    return {"signed_evaluation_checks": checks, "overlap_and_reverse_runs": 3,
            "conjugate_group_size_after_deduplication": 2, "identity_groups": 1}


def run_tiny():
    chart_count = type_checks = joins = 0
    rng = Random(16180000)
    for n in range(1, 7):
        index = completion_index(n)
        universe = set.union(*index.values())
        charts = sorted(index)
        chart_count += len(charts)
        for arrows in charts:
            chart = split_chart(n, arrows)
            for lengths in universe:
                expected = lengths in index[arrows]
                found = complete(chart, lengths, Budget(10_000, 1))
                assert (found is not None) == expected
                assert oracle_possible(chart, lengths, Budget(10_000, 1)) == expected
                if found is not None:
                    verify_witness(n, arrows, lengths, found)
                type_checks += 1
        if n <= 4:
            pairs = combinations_with_replacement(charts, 2)
        else:
            pairs = (rng.choices(charts, k=3 if i % 2 else 2) for i in range(512))
        for group in pairs:
            compare_join(n, group, set.intersection(*(index[arrows] for arrows in group)))
            joins += 1
    caught = shared_cycles([split_chart(6, ())], Budget(0, 1))
    assert caught["status"] == "UNKNOWN"
    return {"status": "VERIFIED", "n_range": [1, 6], "partial_charts": chart_count,
            "individual_type_checks": type_checks, "joined_oracle_checks": joins,
            "forced_cap_status": caught["status"], "word_checks": word_checks(),
            "explicit": explicit_examples()}
