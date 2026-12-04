"""Ciphertext-only training and held-out agreement for W228."""

from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from math import fsum, log2, sqrt

LABELS = 83
PERIODS = (2, 4, 8)
TOLERANCE = 1e-12


def count_contexts(bodies, period, offset):
    histograms = [{} for _ in range(period)]
    for body in bodies:
        start = 1 if offset == -1 else 0
        stop = len(body) if offset == -1 else len(body) - 1
        for position in range(start, stop):
            glyph = body[position]
            row = histograms[position % period].setdefault(glyph, Counter())
            row[body[position + offset]] += 1
    return histograms


@lru_cache(maxsize=131072)
def js_component(a_count, a_total, b_count, b_total):
    a = a_count / a_total
    b = b_count / b_total
    if a == b:
        return 0.0
    return (a * log2(2 * a / (a + b)) + b * log2(2 * b / (a + b))) / 2


def distances(rows):
    matrix = {glyph: {glyph: 0.0} for glyph in rows}
    totals = {glyph: sum(row.values()) + LABELS for glyph, row in rows.items()}
    for a, b in combinations(sorted(rows), 2):
        a_row, b_row = rows[a], rows[b]
        union = a_row.keys() | b_row.keys()
        distance = fsum(
            js_component(1 + a_row[glyph], totals[a], 1 + b_row[glyph], totals[b])
            for glyph in union
        )
        distance += (LABELS - len(union)) * js_component(1, totals[a], 1, totals[b])
        matrix[a][b] = matrix[b][a] = sqrt(max(0.0, distance))
    return matrix


def smallest_near_extreme(items, values, extreme):
    limit = extreme(values)
    return next(item for item, value in zip(items, values) if abs(value - limit) <= TOLERANCE)


def medoid_roles(matrix):
    glyphs = sorted(matrix)
    if len(glyphs) <= 1:
        return dict.fromkeys(glyphs, 0), glyphs
    pairs = list(combinations(glyphs, 2))
    medoids = smallest_near_extreme(pairs, [matrix[a][b] for a, b in pairs], max)
    seen = set()
    for _ in range(128):
        if medoids in seen:
            break
        seen.add(medoids)
        low, high = medoids
        clusters = ([], [])
        for glyph in glyphs:
            distances_from_glyph = matrix[glyph]
            side = int(distances_from_glyph[high] + TOLERANCE < distances_from_glyph[low])
            clusters[side].append(glyph)
        updated = tuple(sorted(
            smallest_near_extreme(members, [fsum(matrix[a][b] for b in members) for a in members], min)
            if members else old
            for members, old in zip(clusters, medoids)
        ))
        if updated == medoids:
            return {glyph: side for side, members in enumerate(clusters) for glyph in members}, medoids
        medoids = updated
    raise RuntimeError("Medoids cycled or reached the frozen iteration cap")


def fit_period(incoming, outgoing, heldout, anchors, period):
    left_counts = count_contexts(incoming, period, -1)
    right_counts = count_contexts(outgoing, period, 1)
    heldout_glyphs = [set() for _ in range(period)]
    for body in heldout:
        for index, glyph in enumerate(body):
            heldout_glyphs[index % period].add(glyph)
    phases = []
    matches = majority = total = 0
    for phase in range(period):
        left, left_medoids = medoid_roles(distances(left_counts[phase]))
        right, right_medoids = medoid_roles(distances(right_counts[phase]))
        shared = sorted(left.keys() & right.keys())
        align = 2 * sum(left[g] == right[g] for g in shared) < len(shared)
        anchor = anchors[phase]
        orient = 1 ^ left[anchor] if anchor is not None else 0
        left = {glyph: role ^ orient for glyph, role in sorted(left.items())}
        right = {glyph: role ^ orient ^ align for glyph, role in sorted(right.items())}
        eligible = [
            glyph for glyph in shared if glyph in heldout_glyphs[phase]
            and sum(left_counts[phase][glyph].values()) >= 3
            and sum(right_counts[phase][glyph].values()) >= 3
        ]
        matches += sum(left[glyph] == right[glyph] for glyph in eligible)
        left_vowels = sum(left[glyph] for glyph in eligible)
        right_vowels = sum(right[glyph] for glyph in eligible)
        count = len(eligible)
        majority += max(left_vowels, right_vowels, count - left_vowels, count - right_vowels)
        total += count
        phases.append({
            "medoids": [list(left_medoids), list(right_medoids)],
            "incoming": [[g, role] for g, role in left.items()],
            "outgoing": [[g, role] for g, role in right.items()],
            "align": int(align),
            "signed": anchor is not None,
            "eligible": eligible,
        })
    return {
        "score": str(Fraction(matches - majority, total)) if total else None,
        "eligible": total, "agreements": matches, "majority": majority, "phases": phases,
    }


def infer(packet):
    split = packet["split"]
    bodies = packet["bodies"]
    fitted = {}
    for period in PERIODS:
        try:
            fitted[str(period)] = fit_period(
                bodies[:split[0]], bodies[split[0]:split[1]], bodies[split[1]:],
                packet["anchors"][str(period)], period,
            )
        except RuntimeError as err:
            fitted[str(period)] = {"incomplete": str(err)}
    return fitted


def maximum(fitted):
    if any("incomplete" in row for row in fitted.values()):
        return None, []
    scores = {
        int(period): Fraction(fit["score"])
        for period, fit in fitted.items() if fit.get("score") is not None
    }
    if not scores:
        return None, []
    high = max(scores.values())
    return high, sorted(period for period, score in scores.items() if score == high)


def accuracy(packet, source, fit, period, vowels):
    heldout = packet["split"][1]
    truth = [Counter() for _ in range(period)]
    occurrences = [Counter() for _ in range(period)]
    for plain, cipher in zip(source[heldout:], packet["bodies"][heldout:]):
        for index, (letter, glyph) in enumerate(zip(plain, cipher)):
            truth[index % period][glyph] += letter in vowels
            occurrences[index % period][glyph] += 1
    totals = [Fraction(0), Fraction(0)]
    correct = [[Fraction(0), Fraction(0)] for _ in range(2)]
    for phase, row in enumerate(fit["phases"]):
        if row["eligible"] and not row["signed"]:
            return None
        decoded = [dict(row[view]) for view in ("incoming", "outgoing")]
        for glyph in row["eligible"]:
            vowel_share = Fraction(truth[phase][glyph], occurrences[phase][glyph])
            weights = (1 - vowel_share, vowel_share)
            for role, weight in enumerate(weights):
                totals[role] += weight
                for view in range(2):
                    if decoded[view][glyph] == role:
                        correct[view][role] += weight
    if not all(totals):
        return None
    by_view = [sum(hit / denom for hit, denom in zip(row, totals)) / 2 for row in correct]
    return {"by_view": list(map(str, by_view)), "mean": str(sum(by_view) / 2),
            "role_weights": list(map(str, totals)), "correct": [list(map(str, row)) for row in correct]}
