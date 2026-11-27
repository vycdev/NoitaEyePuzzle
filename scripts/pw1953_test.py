"""Frozen deck-level subsampling, predictive intervals, and power gate."""
from collections import Counter, defaultdict
from fractions import Fraction
from math import comb
from random import Random

import numpy as np

from pw1953_practice import LAWS

COUNTS = range(3, 13)
CAP = 4096
MIN_ACCEPTED = 2000
TARGET = 7
PRIMARY = 20
NARROW = {"L1249", "W4"}
WIDE = {"W8", "W16", "Free"}


def band(shared):
    return PRIMARY if shared == 30 else shared // 10 * 10


def ranges(n):
    return range(0, (83 * n) // 10 * 10 + 1, 10)


def candidates(pool, subset_seed):
    """Each row gives uniform nested subsets without replacement up to n=12."""
    rng = np.random.Generator(np.random.PCG64(subset_seed))
    size = len(pool)
    indices = np.empty((CAP, min(size, max(COUNTS))), dtype=np.int64)
    for i in range(indices.shape[1]):
        choices = rng.integers(size, size=CAP)
        collisions = np.any(choices[:, None] == indices[:, :i], axis=1)
        while collisions.any():
            bad = np.flatnonzero(collisions)
            choices[bad] = rng.integers(size, size=len(bad))
            collisions[bad] = np.any(choices[bad, None] == indices[bad, :i], axis=1)
        indices[:, i] = choices
    if size:
        sums = np.asarray(pool, dtype=np.int64)[indices, 1:].cumsum(axis=1)
    else:
        sums = np.empty((CAP, 0, 2), dtype=np.int64)
    return indices, sums


def intervals(distribution):
    cumulative = Fraction(0)
    low = None
    for value, weight in sorted(distribution.items()):
        cumulative += weight
        if low is None and cumulative >= Fraction(1, 40):
            low = value
        if cumulative >= Fraction(39, 40):
            return low, value
    raise AssertionError("Distribution has insufficient mass")


def tables(rows, plans, tick):
    """Give each calibration deck with a populated cell equal conditional weight."""
    raw = defaultdict(list)
    attempts = Counter()
    for row, plan in zip(rows, plans, strict=True):
        tick()
        if len(row["links"]) < min(COUNTS):
            continue
        _, sums = candidates(row["links"], plan)
        for n in COUNTS:
            if n > sums.shape[1]:
                break
            attempts[n] += CAP
            hits = defaultdict(Counter)
            for survivors, shared in sums[:, n - 1]:
                hits[band(int(shared))][int(survivors), int(shared)] += 1
            for lower, hist in hits.items():
                raw[n, lower].append(hist)

    result = {}
    for n in COUNTS:
        result[str(n)] = {}
        for lower in ranges(n):
            hists = raw[n, lower]
            accepted = sum(hist.total() for hist in hists)
            cell = dict(accepted=accepted, attempted=attempts[n],
                        contributing_decks=len(hists), interval=None)
            result[str(n)][str(lower)] = cell
            if accepted < MIN_ACCEPTED or lower == 0 and not any(
                    shared for hist in hists for _, shared in hist):
                continue
            mass = Counter()
            for hist in hists:
                informative = sum(count for (_, shared), count in hist.items() if shared)
                for (s, shared), count in hist.items():
                    if shared:
                        mass[Fraction(s, shared)] += Fraction(count, informative)
            if lower == 0:
                # A zero denominator cannot produce a usable accepted draw.
                accepted = sum(count for hist in hists for (_, m), count in hist.items() if m)
                cell["zero_denominator_draws"] = cell["accepted"] - accepted
                cell["accepted"] = accepted
                cell["contributing_decks"] = sum(any(m for _, m in hist) for hist in hists)
                if accepted < MIN_ACCEPTED:
                    continue
            mass = {x: w / cell["contributing_decks"] for x, w in mass.items()}
            assert sum(mass.values()) == 1
            cell["interval"] = [str(value) for value in intervals(mass)]
            cell["mass"] = {str(x): round(float(p), 12) for x, p in sorted(mass.items())}
    return result


def eligible_suffixes(pool, n, upper):
    """Count subsets by size and summed denominator for each pool suffix."""
    base = [[0] * (upper + 1) for _ in range(n + 1)]
    base[0][0] = 1
    suffixes = [base]
    for _, _, shared in reversed(pool):
        prev = suffixes[-1]
        counts = [row.copy() for row in prev]
        for k in range(1, n + 1):
            for total in range(shared, upper + 1):
                counts[k][total] += prev[k - 1][total - shared]
        suffixes.append(counts)
    return list(reversed(suffixes))


def deck_value(pool, seed):
    if len(pool) < TARGET:
        return dict(value=None, reason="fewer than seven detected short-gap links",
                    eligible_subsets=0)
    suffix = eligible_suffixes(pool, TARGET, 30)
    total = sum(suffix[0][TARGET][20:31])
    if not total:
        return dict(value=None, reason="no seven-link subset in the denominator band",
                    eligible_subsets=0)
    rank = Random(seed).randrange(total)
    chosen, s, m = [], 0, 0
    for i, (_, survivors, shared) in enumerate(pool):
        size_left = TARGET - len(chosen) - 1
        remainder = m + shared
        with_link = (sum(suffix[i + 1][size_left][max(0, 20 - remainder):31 - remainder])
                     if remainder <= 30 else 0)
        if rank >= with_link:
            rank -= with_link
            continue
        chosen.append(i)
        s += survivors
        m += shared
        if len(chosen) == TARGET:
            break
    assert len(chosen) == TARGET and 20 <= m <= 30 and rank == 0
    sample = [pool[i] for i in chosen]
    return dict(value=str(Fraction(s, m)), survivors=s, shared=m, eligible_subsets=total,
                selected_links=sample, selected_indices=chosen,
                contributing_panels=len({r[0] for r in sample}))


def test(value, cell):
    interval = cell["interval"]
    if value is None or interval is None:
        return None
    lower, upper = map(Fraction, interval)
    return value < lower or value > upper


def gate(rows, calibration, null_links, null_panels):
    matrix = {}
    for a in LAWS:
        matrix[a] = {}
        for b in LAWS:
            cell = calibration[b][str(TARGET)][str(PRIMARY)]
            flags = [test(Fraction(row["value"]) if row["value"] is not None else None, cell)
                     for row in rows[a]]
            excluded, scored = flags.count(True), len(flags) - flags.count(None)
            matrix[a][b] = dict(excluded=excluded, scored=scored, planned=len(flags),
                                share=excluded/scored if scored else None)
    pairs = []
    qualifying = []
    for a in LAWS:
        for b in LAWS:
            result = matrix[a][b]
            if a != b and result["scored"] == 20 and result["excluded"] >= 10:
                pairs.append([a, b])
                if ({a, b} & NARROW) and ({a, b} & (WIDE | {"Separator16"})):
                    qualifying.append([a, b])
    self_pass = all(matrix[a][a]["scored"] == 20 and matrix[a][a]["excluded"] <= 2
                    for a in LAWS)
    panel_pass = null_links * 100 <= null_panels
    return dict(matrix=matrix, powered_pairs=pairs, qualifying_pairs=qualifying,
                self_pass=self_pass, control_pass=panel_pass,
                status="PASS" if self_pass and panel_pass and qualifying else "FAIL")


def auc(a, b):
    """Directional AUC for the descriptive full-deck diagnostic."""
    return sum((x > y) + (x == y) / 2 for x in a for y in b) / (len(a) * len(b))


def population_diagnostics(rows):
    values = {law: {"detected": [], "planted_shared": [], "planted_full": []} for law in LAWS}
    receipt = {}
    for law in LAWS:
        decks = []
        exact_audits = detected_links = 0
        for row in rows[law]:
            links, exact = row["links"], row["exact"]
            survivors = sum(s for _, s, _ in links)
            shared = sum(m for _, _, m in links)
            detected_links += len(links)
            exact_audits += row["detected_agreement"]
            n_full = sum(r[5] for r in exact)
            n_shared = sum(r[6] for r in exact)
            n_overlap = sum(r[7] for r in exact)
            decks.append(dict(links=len(links), detected=[survivors, shared],
                              planted_shared=[n_overlap, n_shared],
                              planted_full=[n_full, 83 * len(exact)], gaps=exact))
            for field in values[law]:
                numerator, denominator = decks[-1][field]
                if denominator:
                    values[law][field].append(Fraction(numerator, denominator))
        receipt[law] = dict(decks=decks, detected_links=detected_links,
                            exact_detected_survivor_sets=exact_audits,
                            ratios={f: [sum(r[f][0] for r in decks), sum(r[f][1] for r in decks)]
                                    for f in values[law]})
    aucs = {}
    for left in sorted(NARROW):
        for right in ("Separator16", *sorted(WIDE)):
            aucs[f"{left}>{right}"] = {
                field: auc(values[left][field], values[right][field])
                if values[left][field] and values[right][field] else None
                for field in values[left]}
    return dict(laws=receipt, directional_auc=aucs, diagnostic_only=True)


def sanity():
    assert band(19) == 10 and band(20) == band(30) == 20 and band(31) == 30
    assert band(39) == 30 and band(40) == 40
    assert comb(83, 2) == 3403
    pool = [[0, 2, 3] for _ in range(12)]
    indices, sums = candidates(pool, 1)
    assert np.all(sums[:, 6] == [14, 21])
    assert all(len(set(row)) == 12 for row in indices)
    assert deck_value(pool, 1)["value"] == "2/3"
    assert deck_value(pool, 1)["eligible_subsets"] == comb(12, 7)
    assert intervals({Fraction(0): Fraction(1, 40), Fraction(1): Fraction(39, 40)}) == (0, 1)
    assert test(Fraction(2, 3), {"interval": ["1/2", "2/3"]}) is False
    return True
