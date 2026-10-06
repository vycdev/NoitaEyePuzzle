#!/usr/bin/env python3
"""Exact small-alphabet controls for the recency-cardinality bound.

Synthetic only. This script never reads Eye data or workspace files.
"""
from fractions import Fraction
from itertools import combinations, product
import json
from pathlib import Path


def powerset_nonempty(items):
    for size in range(1, len(items) + 1):
        yield from combinations(items, size)


def partitions(items):
    """Yield each set partition exactly once, recursively."""
    items = tuple(items)
    if not items:
        yield ()
        return
    first, rest = items[0], items[1:]
    for tail in partitions(rest):
        yield ((first,),) + tail
        for i in range(len(tail)):
            yield tail[:i] + ((first,) + tail[i],) + tail[i + 1:]


def legal(pool, bodies):
    pool = set(pool)
    for body in bodies:
        projection = [x for x in body if x in pool]
        if any(a == b for a, b in zip(projection, projection[1:])):
            return False
    return True


def legal_by_gap_condition(pool, bodies):
    """Independent statement: each consecutive x...x has another pool label."""
    pool = set(pool)
    for body in bodies:
        positions = {x: [] for x in pool}
        for i, x in enumerate(body):
            if x in pool:
                positions[x].append(i)
        for x, hits in positions.items():
            for left, right in zip(hits, hits[1:]):
                if not any(y in pool for y in body[left + 1:right]):
                    return False
    return True


def l_values(alphabet, bodies):
    result = {}
    for a in alphabet:
        best = 4
        for size in (1, 2, 3):
            if any(a in pool and legal(pool, bodies)
                   for pool in combinations(alphabet, size)):
                best = size
                break
        result[a] = best
    return result


def main():
    cases = 0
    partitions_checked = 0
    legal_partitions_checked = 0
    gap_equivalence_checks = 0
    for n in range(1, 6):
        alphabet = tuple(range(n))
        # Every body has length 0, 1, or 2; enumerate one- and two-body records.
        seqs = [seq for length in range(3)
                for seq in product(alphabet, repeat=length)]
        body_records = [(body,) for body in seqs]
        body_records.extend((left, right) for left in seqs for right in seqs)
        all_partitions = tuple(partitions(alphabet))
        for bodies in body_records:
            cases += 1
            for pool in powerset_nonempty(alphabet):
                assert legal(pool, bodies) == legal_by_gap_condition(pool, bodies)
                gap_equivalence_checks += 1
            lengths = l_values(alphabet, bodies)
            bound = sum((Fraction(1, lengths[a]) for a in alphabet), Fraction())
            for part in all_partitions:
                partitions_checked += 1
                if all(legal(pool, bodies) for pool in part):
                    legal_partitions_checked += 1
                    k = len(part)
                    assert Fraction(k) <= bound, (n, bodies, part, lengths, bound)

    # Unseen labels do not affect projection; their removal preserves legality
    # of the observed intersection. The wholly unseen class contributes no
    # observed plaintext class and is outside the claimed bound.
    bodies = ((0, 1, 1),)
    assert legal((0,), bodies)
    assert not legal((0, 1), bodies)  # arbitrary superset need not be legal
    assert legal((0, 2), bodies) == legal((0,), bodies)  # 2 never occurs

    # Union of disjoint legal pools remains legal: a repeated x adjacent in the
    # union projection would also be adjacent in x's original pool projection.
    union_cases = 0
    alphabet = tuple(range(4))
    seqs = [seq for length in range(5)
            for seq in product(alphabet, repeat=length)]
    for body in seqs:
        for left in powerset_nonempty(alphabet):
            remain = tuple(x for x in alphabet if x not in left)
            for right in powerset_nonempty(remain):
                if legal(left, (body,)) and legal(right, (body,)):
                    assert legal(tuple(left) + tuple(right), (body,))
                    union_cases += 1

    result = {
        "status": "PASS_SYNTHETIC_EXACT_RATIONAL_CONTROLS",
        "actual_eye_data_read": False,
        "alphabets": "sizes 1..5",
        "body_menu": "one or two bodies; every body sequence length 0..2, every label assignment",
        "cases": cases,
        "gap_condition_equivalence_checks": gap_equivalence_checks,
        "partitions_checked": partitions_checked,
        "legal_partitions_checked": legal_partitions_checked,
        "bound_comparisons": "exact Fraction arithmetic; every legal partition K <= floor(sum_a 1/L(a))",
        "unseen_label_control": "unseen labels preserve legality under observed-intersection projection; wholly unseen classes excluded",
        "superset_control": "legal singleton {0} in [0,1,1], but superset {0,1} is illegal",
        "union_legal_pool_pairs_checked": union_cases,
        "note": "Synthetic controls validate the finite argument only; they do not compute L(a) or a bound for Eye labels."
    }
    out = Path(__file__).with_name("result.json")
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
