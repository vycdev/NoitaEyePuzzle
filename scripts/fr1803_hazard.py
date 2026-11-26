"""First-return risk, events and a frozen composite likelihood for practice decks."""

from itertools import accumulate
from math import fsum, log, log1p

from gl1799_profile import common_prefix

MAX_GAP = 60


def counts(ciphertext):
    """Count one at-risk trial per start and endpoint history, including forks."""
    risk_diff = [0] * (MAX_GAP + 2)
    events = [0] * (MAX_GAP + 1)
    for index, row in enumerate(ciphertext):
        cut = max((common_prefix(row, old) for old in ciphertext[:index]), default=0)
        next_index = {}
        for start in range(len(row) - 1, -1, -1):
            glyph = row[start]
            end = next_index.get(glyph, len(row))
            next_index[glyph] = start
            first = max(1, cut - start)
            last = min(MAX_GAP, len(row) - 1 - start, end - start)
            if first <= last:
                risk_diff[first] += 1
                risk_diff[last + 1] -= 1
                if end < len(row) and last == end - start:
                    events[last] += 1
    risk = list(accumulate(risk_diff))[1:-1]
    assert all(0 <= d <= r for d, r in zip(events[1:], risk, strict=True))
    return {"events": events[1:], "risk": risk}


def oracle(ciphertext):
    """Direct walk to the first equal glyph, deduplicated by full endpoint history."""
    trials = set()
    events, risk = [0] * MAX_GAP, [0] * MAX_GAP
    for row in ciphertext:
        for start, glyph in enumerate(row):
            for end in range(start + 1, min(start + MAX_GAP + 1, len(row))):
                gap_index = end - start - 1
                hit = row[end] == glyph
                token = (start, tuple(row[:end + 1]))
                if token not in trials:
                    trials.add(token)
                    risk[gap_index] += 1
                    events[gap_index] += hit
                if hit:
                    break
    return {"events": events, "risk": risk}


def pooled(profiles):
    return {field: [sum(bin_values) for bin_values in zip(
        *(profile[field] for profile in profiles), strict=True
    )] for field in ("events", "risk")}


def rates(profile):
    return [(events + .5) / (risk + 1)
            for events, risk in zip(profile["events"], profile["risk"], strict=True)]


def mix(rows):
    return [fsum(bins) / len(bins) for bins in zip(*rows, strict=True)]


def coefficients(member, baseline):
    return {"event": [log(a) - log(b) for a, b in zip(member, baseline, strict=True)],
            "survive": [log1p(-a) - log1p(-b) for a, b in zip(member, baseline, strict=True)]}


def contribution(profile, weights):
    return [d * ev + (r - d) * surv for d, r, ev, surv in zip(
        profile["events"], profile["risk"], weights["event"], weights["survive"], strict=True)]


def score(profile, weights):
    return fsum(contribution(profile, weights))
