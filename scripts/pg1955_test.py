"""Frozen predictive tables and per-law exclusion for the Noita shift score."""

from collections import Counter, defaultdict
from fractions import Fraction

import numpy as np

from pg1955_links import G
from pg1955_practice import LAWS
from pg1955_runtime import tick
from pw1953_test import band, intervals, test

COUNTS = tuple(range(1, 13))
RESAMPLES = 4096
MIN_ACCEPTED = 2000
NARROW = {"L1249", "W4", "Separator16"}
WIDE = {"W8", "W16", "Free"}


def score_links(rows):
    return sum(len(survivors) for _, _, survivors in rows), sum(len(shared) for _, shared, _ in rows)


def conditional_cell(hists):
    accepted = sum(hist.total() for hist in hists)
    cell = dict(accepted=accepted, decks=len(hists), interval=None)
    if accepted < MIN_ACCEPTED:
        return cell
    combined = Counter()
    for hist in hists:
        size = hist.total()
        for (s, m), count in hist.items():
            combined[Fraction(s, m)] += Fraction(count, size)
    mass = {x: weight / len(hists) for x, weight in sorted(combined.items())}
    assert sum(mass.values()) == 1
    cell["interval"] = [str(q) for q in intervals(mass)]
    cell["mass"] = {str(x): round(float(p), 12) for x, p in mass.items()}
    return cell


def subset_matrix(rng, size):
    count = min(max(COUNTS), size)
    values = np.empty((RESAMPLES, count), dtype=np.int64)
    for column in range(count):
        options = rng.integers(size, size=RESAMPLES)
        while True:
            collision = np.flatnonzero(np.any(values[:, :column] == options[:, None], axis=1))
            if not len(collision):
                break
            options[collision] = rng.integers(size, size=len(collision))
        values[:, column] = options
    return values


def regular_hist(rows, rng):
    if not rows:
        return {}
    sample = np.asarray(rows)[subset_matrix(rng, len(rows))]
    sums = sample[:, :, :2].cumsum(axis=1)
    biggest = np.maximum.accumulate(sample[:, :, 2], axis=1)
    hists = defaultdict(Counter)
    for col in range(sample.shape[1]):
        packed = np.column_stack((biggest[:, col], sums[:, col]))
        values, weights = np.unique(packed, axis=0, return_counts=True)
        for (gap, s, m), count in zip(values.tolist(), weights.tolist(), strict=True):
            if m:
                hists[col + 1, gap, band(m)][s, m] += count
    return hists


def primary_hist(rows, rng):
    if not rows:
        return {}
    hists = defaultdict(Counter)
    weights = rng.multinomial(RESAMPLES, [1 / len(rows)] * len(rows))
    for (s, m), count in zip(rows, weights.tolist(), strict=True):
        if m and count:
            hists[band(m)][s, m] += count
    return hists


def build_table(keys, seeds):
    regular, primary = defaultdict(list), defaultdict(list)
    for row, subset_seeds in zip(keys, seeds, strict=True):
        tick()
        a, b = (np.random.Generator(np.random.PCG64(seed)) for seed in subset_seeds)
        for dest, source in ((regular, regular_hist(row["regular"], a)),
                             (primary, primary_hist(row["primary"], b))):
            for cell, distribution in source.items():
                dest[cell].append(distribution)
    return dict(counts=COUNTS, gaps=tuple(range(G + 1)),
                regular={f"{n}/{g}/{d}": conditional_cell(hists)
                         for (n, g, d), hists in sorted(regular.items())},
                primary={str(d): conditional_cell(hists) for d, hists in sorted(primary.items())},
                default=dict(accepted=0, decks=0, interval=None))


def verdict(table, measurement):
    if measurement is None or measurement[1] == 0:
        return None
    s, m = measurement
    cell = table["primary"].get(str(band(m)), table["default"])
    return test(Fraction(s, m), cell)


def gate(tables, pilot):
    matrix = {}
    for true_law, rows in pilot.items():
        matrix[true_law] = {}
        for test_law, table in tables.items():
            values = [verdict(table, row["counts"]) for row in rows]
            matrix[true_law][test_law] = dict(excluded=values.count(True),
                                             scored=20 - values.count(None))
    powered = [[a, b] for a in LAWS for b in LAWS if a != b
               and matrix[a][b]["scored"] == 20 and matrix[a][b]["excluded"] >= 10]
    qualifying = [[a, b] for a, b in powered if (
        (a in NARROW and b in WIDE) or (b in NARROW and a in WIDE)
        or {a, b} in ({"Separator16", "L1249"}, {"Separator16", "W4"}))]
    self_pass = all(matrix[a][a]["scored"] == 20 and matrix[a][a]["excluded"] <= 2 for a in LAWS)
    return dict(status="PASS" if self_pass and qualifying else "FAIL",
                self_pass=self_pass, matrix=matrix, powered_pairs=powered,
                qualifying_pairs=qualifying)


def summaries(table):
    populated, undersampled, missing = 0, 0, 0
    for cell in table["regular"].values():
        populated += cell["interval"] is not None
        undersampled += cell["interval"] is None
    for n in COUNTS:
        missing += (G + 1) * (83 * n // 10 + 1)
    return dict(regular_populated=populated, regular_undersampled=undersampled,
                regular_unobserved=missing - undersampled - populated,
                primary={b: {k: v for k, v in c.items() if k != "mass"}
                         for b, c in table["primary"].items()})


def sanity():
    weights = [Counter({(0, 3): 100, (1, 3): 1900}), Counter({(1, 4): 2000})]
    cell = conditional_cell(weights)
    assert cell == dict(accepted=4000, decks=2, interval=["0", "1/3"],
                        mass={"0": 0.025, "1/4": 0.5, "1/3": 0.475})
    assert not test(Fraction(1, 3), cell)
    assert test(Fraction(1, 2), cell)
    assert conditional_cell([Counter({(0, 3): 1999})])["interval"] is None
    draws = subset_matrix(np.random.default_rng(1955), 14)
    assert draws.shape == (RESAMPLES, 12)
    assert all(len(set(row)) == 12 for row in draws.tolist())
