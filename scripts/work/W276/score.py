"""The frozen label contrast, pooled comparator and supplied-source witnesses."""

from collections import Counter
from fractions import Fraction

from model import HALF, LABELS, PERIOD

from comb import decide
from doubled import fold_contrast, known_source_fold
from withhold_four import GEOMETRY, edge_counts, subset_profiles


def phase_contrast(packet, half=HALF, split=6):
    """Return the exact score and four-bin contrast at each eligible phase."""
    counts = [[Counter() for _ in range(2 * half)] for _ in range(2)]
    sizes = [[0] * (2 * half) for _ in range(2)]
    for body, labels in enumerate(packet):
        group = int(body >= split)
        for position, label in enumerate(labels):
            if label is not None:
                phase = position % (2 * half)
                counts[group][phase][label] += 1
                sizes[group][phase] += 1

    terms = {}
    for phase in range(half):
        opposite = phase + half
        n_a, n_b = [row[phase] for row in sizes]
        m_a, m_b = [row[opposite] for row in sizes]
        if not all((n_a, n_b, m_a, m_b)):
            continue
        first, second = [row[phase] for row in counts]
        other_first, other_second = [row[opposite] for row in counts]
        dot = sum(
            (m_a * first[label] - n_a * other_first[label])
            * (m_b * second[label] - n_b * other_second[label])
            for label in first.keys() | other_first.keys()
        )
        terms[phase] = Fraction(dot, n_a * n_b * m_a * m_b)
    return (sum(terms.values()) / len(terms) if terms else None), terms


def additive_certificate(sources, packet, half=HALF, labels=LABELS):
    by_phase = [Counter() for _ in range(half)]
    locations = [[{} for _ in range(half)] for _ in range(2)]
    for body, (source, cipher) in enumerate(zip(sources, packet)):
        for position, (rank, label) in enumerate(zip(source, cipher)):
            if label is None:
                continue
            phase = position % half
            side = (position // half) % 2
            shift = (label - rank) % labels
            by_phase[phase][shift] += 1
            locations[side][phase].setdefault(shift, (body, position))
    best = [min(counts, key=lambda shift: (-counts[shift], shift)) if counts else 0
            for counts in by_phase]
    errors = sum(sum(counts.values()) - counts[shift] for counts, shift in zip(by_phase, best))
    result = {"best_shifts": best, "minimum_errors": errors}
    if errors:
        for phase in range(half):
            for left, pos_a in locations[0][phase].items():
                for right, pos_b in locations[1][phase].items():
                    if left != right:
                        result["conflict"] = (pos_a, pos_b)
                        return result
        # Non-additive controls may already contradict within a single half.
        for side in locations:
            for shifts in side:
                if len(shifts) >= 2:
                    result["conflict"] = tuple(list(shifts.values())[:2])
                    return result
        raise AssertionError("A positive error minimum needs a conflict")
    assert all(
        label is None or (rank + best[position % half]) % labels == label
        for source, cipher in zip(sources, packet)
        for position, (rank, label) in enumerate(zip(source, cipher))
    )
    return result


def encoded(value):
    return [value.numerator, value.denominator] if value is not None else None


def pair_scores(packet):
    phase, terms = phase_contrast(packet)
    return {
        "phase": encoded(phase),
        "phase_terms": {str(key): encoded(value) for key, value in terms.items()},
        "pooled": encoded(fold_contrast(packet)),
    }


def measure(packet, cutoffs, legacy, sources=None):
    row = pair_scores(packet)
    row["calls_34"] = {
        name: row[name] is not None and Fraction(*row[name]) > threshold
        for name, threshold in cutoffs.items()
    }
    counts = edge_counts(packet)
    score_map = {
        method: list(map(min, zip(*subset_profiles(counts, edges, exposure))))
        for method, edges, exposure in GEOMETRY
    }
    row["legacy"] = decide(score_map, legacy)
    if sources is not None:
        row["additive_fold"] = additive_certificate(sources, packet)
        row["permutation_fold"] = known_source_fold(sources, list(map(tuple, packet)))
    return row
