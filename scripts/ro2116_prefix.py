"""Opening-prefix scoring and physical order witnesses for the Noita puzzle."""

from itertools import combinations

from ro2114_geometry import LENGTHS
from ro2115_geometry import MENU, chunks, triangle_id


ALPHABET = 83
OPENING = 52


def prefix_terms(bodies):
    """Return the prefix matches, later matches and later comparisons, by body pair."""
    terms = []
    for i, j in combinations(range(len(bodies)), 2):
        left, right = bodies[i], bodies[j]
        common = min(len(left), len(right))
        depth = next((k for k in range(common) if left[k] != right[k]), common)
        stop = min(OPENING, common)
        later = sum(left[k] == right[k] for k in range(depth + 1, stop))
        terms.append((i, j, depth, later, max(0, stop - depth - 1)))
    return terms


def prefix_score(terms):
    """Compute 83*A exactly, avoiding comparison roundoff."""
    return sum(ALPHABET * (depth - later) + exposure for _, _, depth, later, exposure in terms)


def witness_all_pairs(orders):
    # E1 and W1 share only the first k labels in the left order. Other body
    # pairs use disjoint label sets. The right order has a shorter prefix:
    # E1 or W1 reads some private label within its first k positions.
    witnesses = []
    for left, right in combinations(MENU, 2):
        k = next(depth for depth in range(1, OPENING + 1)
                 if any({triangle_id(t) for t in order[left][:depth]}
                        != {triangle_id(t) for t in order[right][:depth]}
                        for order in orders[:2]))
        rows_left, rows_right = [], []
        for body, (order, size) in enumerate(zip(orders, LENGTHS, strict=True)):
            private = 2 + 2 * body
            row = [(0 if body < 2 and idx < k else private) + idx % 2
                   for idx in range(size)]
            labels = dict(zip(map(triangle_id, order[left]), row, strict=True))
            rows_left.append(row)
            rows_right.append([labels[triangle_id(t)] for t in order[right]])
        left_terms, right_terms = prefix_terms(rows_left), prefix_terms(rows_right)
        assert left_terms[0][2:4] == (k, 0) and right_terms[0][2] < k
        assert all(terms[2:4] == (0, 0) for terms in left_terms[1:] + right_terms[1:])
        a_left, a_right = prefix_score(left_terms), prefix_score(right_terms)
        assert a_left > a_right
        witnesses.append(dict(orders=[left, right], shared_cells=k, A83=[a_left, a_right]))
    return witnesses


def direction_agreements(seating):
    """Count identical within-pair subsequences, irrespective of pair order."""
    counts = dict.fromkeys(MENU, 0)
    total = 0
    for orders in seating:
        canonical = chunks(orders["canonical"])
        truth_rank = {triangle_id(t): k for k, t in enumerate(orders["off_menu"])}
        total += len(canonical)
        for name in MENU:
            rank = {triangle_id(t): k for k, t in enumerate(orders[name])}
            counts[name] += sum(sorted(group, key=lambda t: rank[triangle_id(t)])
                                == sorted(group, key=lambda t: truth_rank[triangle_id(t)])
                                for group in canonical)
    return dict(total=total, same_direction=counts)


def intervals(cells):
    """Represent read indices as half-open intervals."""
    out = []
    for cell in sorted(set(cells)):
        if out and out[-1][1] == cell:
            out[-1][1] += 1
        else:
            out.append([cell, cell + 1])
    return out
