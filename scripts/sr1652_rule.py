"""Score legal practice-puzzle suffixes with the frozen five-gram model."""

from hashlib import sha256
from random import Random

import numpy as np

from ps1648_selector import Profile, decide

SHUFFLES = 255
REFERENCE_QUANTILE = 0.95
REFERENCE_LIFT = 1.0
MIN_DEVELOPMENT_GAP = 0.25
FALLBACK = {"insufficient variation", "insufficient matched null evidence"}


def suffix_scores(table, matrix, crib):
    """Score only non-supplied letters, using the prefix as context."""
    ends = [i for i, value in enumerate(crib) if value is None and i >= 4]
    assert ends
    total = np.zeros(len(matrix), dtype=np.float64)
    for end in ends:
        codes = np.zeros(len(matrix), dtype=np.int32)
        for column in range(end - 4, end + 1):
            codes *= 27
            codes += matrix[:, column]
        total += table[codes]
    return total / len(ends)


def candidate_score(table, packet, certificate, opened):
    text = certificate["plaintext"]
    reports = []
    for body in opened:
        crib, line = packet["crib"][body], text[body]
        original = np.array([line], dtype=np.uint8)
        columns = [i for i, value in enumerate(crib) if value is None]
        letters = [line[i] for i in columns]
        # A body gets the same shuffle schedule regardless of role or order.
        seed = int.from_bytes(sha256(bytes(255 if x is None else x for x in crib)).digest()[:8])
        rng = Random(seed)
        shuffled = np.repeat(original, SHUFFLES, axis=0)
        shuffled[:, columns] = [rng.sample(letters, len(letters)) for _ in range(SHUFFLES)]
        score = float(suffix_scores(table, original, crib)[0])
        q95 = float(np.quantile(suffix_scores(table, shuffled, crib), REFERENCE_QUANTILE))
        reports.append(dict(body=body + 1, letters=len(columns), score=score, shuffle_q95=q95,
                            lift=score - q95))
    return dict(score=min(row["score"] for row in reports),
                lift=min(row["lift"] for row in reports), bodies=reports)


def absolute_summary(model, bodies, packet, n, candidate_at, fixed, stock):
    if not n:
        return dict(best_score=None, eligible=None)
    opened = [b for b, line in enumerate(fixed) if None in line]
    table = model[5]
    minima = np.full(n, np.inf)
    for b in opened:
        minima = np.minimum(minima, suffix_scores(table, bodies[b], packet["crib"][b]))
    winner = 0 if n == 1 else stock.winner
    eligible = None
    if winner is not None:
        certificate = candidate_at(winner)
        scores = candidate_score(table, packet, certificate, opened)
        assert scores["score"] == minima[winner]
        eligible = dict(certificate=certificate, **scores)
    return dict(best_score=float(max(minima)), eligible=eligible)


def select(result, references, stock_rule, cutoff):
    if result["status"] != "COMPLETE":
        return None, "pool reached its cap", "unresolved"
    row = result["profiles"]["5"]
    profile = Profile(**row["evidence"], winner=0 if row["best"] is not None else None)
    index, reason = decide(profile, references, stock_rule)
    if index is not None:
        return row["best"], reason, "1648"
    if not profile.candidates:
        return None, "empty pool", "empty"
    if reason not in FALLBACK:
        return None, reason, "1648"
    if profile.candidates > 1:
        # Keep the stock score, tie, upper-tail, and runner-up guards.
        known_nulls = [ref["best"] for ref in references if ref["best"] is not None]
        if (profile.winner is None or profile.lift < stock_rule["min_lift"]
                or profile.lead < stock_rule["min_lead"] or (known_nulls and
                profile.best <= max(known_nulls) + stock_rule["null_margin"])):
            return None, reason, "1648"
    candidate = result["absolute"]["eligible"]
    assert candidate is not None
    if candidate["score"] < cutoff or candidate["lift"] < REFERENCE_LIFT:
        return None, "suffix score below the absolute or matched-shuffle floor", "absolute"
    return candidate["certificate"], "suffix score cleared both floors", "absolute"
