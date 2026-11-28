"""Naming-free, fixed scores for the Separator16 practice pilot."""

from math import comb
from statistics import mean


def independent_sets(path_length, readers):
    if not 0 <= readers <= (path_length + 1) // 2:
        return 0
    return comb(path_length - readers + 1, readers)


def advance_collision(cards, readers, gap):
    """Probability for two distinct uniform readers on a separated cyclic bank."""
    gap %= cards
    if gap in (0, 1, cards - 1):
        return 0.0
    left, right = max(0, gap - 3), max(0, cards - gap - 3)
    with_pair = sum(independent_sets(left, k) * independent_sets(right, readers - 2 - k)
                    for k in range(readers - 1))
    banks = cards * comb(cards - readers, readers) // (cards - readers)
    return cards * with_pair / (banks * readers * (readers - 1))


def short_bridges(bodies, layout):
    """Center the lag-2/3 return contrast on the uninspected token."""
    cards = layout["n"]
    weights = {gap: 1 / cards - advance_collision(cards, 27, gap) for gap in (2, 3)}
    scale = sum(map(abs, weights.values()))
    scores = []
    for body in bodies:
        row = [None] * len(body)
        for t in range(5, len(body) - 5):
            total = 0.0
            for gap, weight in weights.items():
                bridge = sum(body[t - j] == body[t - j + gap] for j in range(1, gap))
                left = sum(body[t - j - gap] == body[t - j] for j in range(1, gap))
                right = sum(body[t + j] == body[t + j + gap] for j in range(1, gap))
                total += weight * (bridge - (left + right) / 2) / (gap - 1)
            row[t] = total / scale
        scores.append(row)
    return scores


def prefix_representatives(lengths, opening_pairs):
    """Give each cell the lowest body index in its still-shared opening."""
    reps = [[i] * size for i, size in enumerate(lengths)]
    for i, j, depth in opening_pairs:
        for t in range(depth):
            reps[j][t] = min(reps[j][t], i)
    return reps


def overlap_drop(bodies, layout):
    """Compare same-clock peer equalities immediately before and after each pivot."""
    sizes = list(map(len, bodies))
    forks = {(i, j): depth for i, j, depth in layout["opening_pairs"]}
    reps = prefix_representatives(sizes, layout["opening_pairs"])
    scores = [[None] * size for size in sizes]
    for i, body in enumerate(bodies):
        for t in range(1, sizes[i] - 1):
            peers = [j for j, size in enumerate(sizes)
                     if j != i and t + 1 < size and reps[j][t + 1] == j
                     and forks[min(i, j), max(i, j)] < t - 1]
            if peers:
                scores[i][t] = mean(int(body[t - 1] == bodies[j][t - 1])
                                    - int(body[t + 1] == bodies[j][t + 1]) for j in peers)
    return scores


SCORERS = {"short_bridges": short_bridges, "overlap_drop": overlap_drop}


def eligible_scores(scores, layout):
    reps = prefix_representatives(layout["lengths"], layout["opening_pairs"])
    return [(i, t, score) for i, row in enumerate(scores) for t, score in enumerate(row)
            if score is not None and reps[i][t] == i]


def auc(observations):
    """Exact pair-count AUC, with half credit for ties."""
    positives = sum(label for _, label in observations)
    negatives = len(observations) - positives
    assert positives and negatives
    ordered = sorted(observations)
    lower_negative = twice_wins = 0
    start = 0
    while start < len(ordered):
        end = start + 1
        while end < len(ordered) and ordered[end][0] == ordered[start][0]:
            end += 1
        group_positive = sum(label for _, label in ordered[start:end])
        group_negative = end - start - group_positive
        twice_wins += group_positive * (2 * lower_negative + group_negative)
        lower_negative += group_negative
        start = end
    return twice_wins / (2 * positives * negatives)
