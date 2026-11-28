"""Count exposure-matched, glyph-name-free returns in the nine Noita bodies."""

from itertools import combinations
import numpy as np

from mk1961_practice import N
from nc1957_model import Components

MAX_GAP = 40
GAPS = (12, 24, 40)
FORMS = ("rate", "exposure_weighted", "N1_residual", "N1_residual_weighted")


def structure(frame, diagnostic=False):
    components = Components()
    shared = [0] * len(frame.lengths)
    windows = [[] for _ in frame.lengths]
    for i, j, depth in frame.forks:
        shared[i] = max(shared[i], depth)
        shared[j] = max(shared[j], depth)
        for t in range(depth):
            components.join((i, t), (j, t))
    if not diagnostic:
        for i, s, j, t, width in frame.windows:
            windows[i].append((s, s + width))
            windows[j].append((t, t + width))
    keep = [np.array([components.root((i, t)) == (i, t) for t in range(n)])
            for i, n in enumerate(frame.lengths)]
    return shared, windows, keep


def mask(frame, diagnostic=False):
    shared, windows, keep = structure(frame, diagnostic)
    indices = []
    for i, size in enumerate(frame.lengths):
        positions = np.arange(size)
        gaps = []
        for d in range(1, MAX_GAP + 1):
            left, right = positions[:-d], positions[d:]
            flags = keep[i][:-d] & keep[i][d:] & (right >= shared[i])
            for start, stop in windows[i]:
                flags &= (left < start) | (right >= stop)
            gaps.append(left[flags])
        indices.append(gaps)
    return indices


def counts(panel, indices):
    rows = []
    for body, gaps in zip(panel, indices, strict=True):
        values = np.asarray(body)
        rows.append([np.count_nonzero(values[left] == values[left + d])
                     for d, left in enumerate(gaps, 1)])
    return np.array(rows)


def exposures(indices):
    return np.array([list(map(len, row)) for row in indices])


def reference(panel, frame, gap):
    """Independent scalar oracle using earlier starts and explicit span membership."""
    dup_to_left = {(j, t) for _, j, size in frame.forks for t in range(size)}
    open_ends = [max(size for i, j, size in frame.forks if b in (i, j))
                 for b in range(len(panel))]
    window_coords = [[] for _ in panel]
    for i, s, j, t, width in frame.windows:
        window_coords[i].append(set(range(s, s + width)))
        window_coords[j].append(set(range(t, t + width)))
    hits = np.zeros((len(panel), gap), dtype=int)
    total = hits.copy()
    for b, body in enumerate(panel):
        for left, right in combinations(range(len(body)), 2):
            if (right - left > gap or right < open_ends[b]
                    or (b, left) in dup_to_left or (b, right) in dup_to_left
                    or any(left in span and right in span for span in window_coords[b])):
                continue
            total[b, right - left - 1] += 1
            hits[b, right - left - 1] += body[left] == body[right]
    return hits, total


def n1_template(counters, exposure):
    # Equal sheet/law weight with each lag's opportunity correction.
    return (np.mean(counters, axis=0) / exposure).mean(axis=0)


def residuals(hits, exposure, gap, form, template):
    # Lag one is counted in the audit but structural under every declared law.
    e = exposure[:, 1:gap]
    rates = hits[:, 1:gap] / e
    if form.startswith("N1_"):
        rates = rates - np.asarray(template)[1:gap]
    if form.endswith("weighted"):
        rates = rates * np.sqrt(e)
    return rates - rates.mean(axis=1, keepdims=True)


def score(residual):
    norms = np.linalg.norm(residual, axis=1, keepdims=True)
    normalized = np.divide(residual, norms, out=np.zeros_like(residual), where=norms != 0)
    cross = normalized @ normalized.T
    return float(cross[np.triu_indices(len(residual), 1)].mean())


def auc(plant, null):
    a, b = np.asarray(plant)[:, None], np.asarray(null)[None, :]
    return float(((a > b) + 0.5 * (a == b)).mean())


def candidates(residual, candidates_only):
    support = (residual > 0).sum(axis=0)
    strength = residual.mean(axis=0)
    rows = [dict(gap=d, support_bodies=int(n), total_bodies=len(residual),
                 positive_body_indices=np.flatnonzero(residual[:, d - 2] > 0).tolist(),
                 mean_residual=float(mean))
            for d, (n, mean) in enumerate(zip(support, strength, strict=True), 2)
            if not candidates_only or n > len(residual) // 2]
    return sorted(rows, key=lambda r: (-r["support_bodies"], -r["mean_residual"], r["gap"]))


def truth_ranking(plaintext, readers, indices, gap, residual):
    """Rank against site differences before looking at any glyphs."""
    pair_mass = np.array([sum((x - y) % N == d for x in readers for y in readers)
                          for d in range(2, gap + 1)])
    eligible_mass = []
    for d in range(2, gap + 1):
        by_body = []
        for body, spans in zip(plaintext, indices, strict=True):
            left = spans[d - 1]
            by_body.append(sum((readers[body[i]] - readers[body[i + d]]) % N == d
                               for i in left) / len(left))
        eligible_mass.append(np.mean(by_body))
    ranking = candidates(residual, False)
    rank_scores = np.array([gap - index for index, _ in enumerate(ranking)])
    order = np.argsort([r["gap"] for r in ranking])
    rank_scores = rank_scores[order]

    def top_quartile_auc(mass):
        # If multiple gaps tie at the boundary, include all of them.
        boundary = np.sort(mass)[-((len(mass) + 3) // 4)]
        winners = np.asarray(mass) >= boundary
        if winners.all():
            return None
        return auc(rank_scores[winners], rank_scores[~winners])

    picks = candidates(residual, True)
    return dict(bank_multiplicity_auc=top_quartile_auc(pair_mass),
                eligible_plaintext_auc=top_quartile_auc(eligible_mass),
                gaps_present_in_bank=np.flatnonzero(pair_mass > 0).size,
                candidate_gaps=[r["gap"] for r in picks],
                candidate_gaps_in_bank=[r["gap"] for r in picks if pair_mass[r["gap"] - 2] > 0])
