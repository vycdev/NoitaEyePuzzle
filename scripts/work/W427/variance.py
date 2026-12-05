"""Finite Pearson variances and held-out checks of chi-square shortcuts."""

import argparse
import itertools
import json
import math
import time
from fractions import Fraction
from functools import lru_cache

import numpy as np
from scipy.stats import chi2

from audit import rational_scores
from moments import exact, path_count
from screen import (CUTOFFS, DFS, ENDPOINTS, K, LAW_NAMES, LENGTHS, RESULTS, SCRATCH,
                    band_decision, build_packet, primary_ranks, primary_words, rng_for,
                    scores, sha256, verify_packet, wilson)

ORDERS = tuple((a, degree - a) for degree in range(5) for a in range(degree + 1))
INDEX = {key: i for i, key in enumerate(ORDERS)}
LOWER = tuple(tuple(INDEX.get((a - (tag == 0), b - (tag == 1)), -1) for a, b in ORDERS)
              for tag in (0, 1))
TERMS = tuple(tuple((INDEX[(u, v)], INDEX[(a - u, b - v)])
                    for u in range(a + 1) for v in range(b + 1))
              for a, b in ORDERS)
IDENTITY = (1,) + (0,) * (len(ORDERS) - 1)
SEED = 4272026120511
DRAWS = 100000


def increment(values, state):
    if state == 2:
        return values
    return tuple(value + (values[lower] if lower >= 0 else 0)
                 for value, lower in zip(values, LOWER[state]))


@lru_cache(maxsize=None)
def panel_moments(law, k, n, trim, start_class):
    """Integer sums of binomial count moments over emitting paths."""
    sizes = (1, 1, k - 2)
    if law == "fixed_66":
        starts = tuple(int(state == start_class) for state in range(3))
    else:
        starts = sizes
    state_values = [tuple(start * term for term in IDENTITY) for start in starts]
    if not trim:
        state_values = [increment(values, state) for state, values in enumerate(state_values)]
    for _ in range(1, n):
        next_states = []
        for state, size in enumerate(sizes):
            incoming = tuple(
                sum(previous[j] * (size - int(law != "iid" and old == state))
                    for old, previous in enumerate(state_values))
                for j in range(len(ORDERS))
            )
            next_states.append(increment(incoming, state))
        state_values = next_states
    out = tuple(sum(terms) for terms in zip(*state_values))
    assert out[0] == path_count(law, k, (n,))
    return out


def convolve(a, b):
    # Vandermonde's identity for each independently accumulated tag count.
    return tuple(sum(a[i] * b[j] for i, j in terms) for terms in TERMS)


def pooled_moments(law, k, lengths, trim, start_class):
    values = IDENTITY
    for length in lengths:
        values = convolve(values, panel_moments(law, k, length, trim, start_class))
    assert values[0] == path_count(law, k, lengths)
    return {key: Fraction(x, values[0]) for key, x in zip(ORDERS, values)}


def square(m, tag):
    return m[(1, 0)] + 2 * m[(2, 0)] if tag == 0 else m[(0, 1)] + 2 * m[(0, 2)]


def fourth(m, tag):
    return sum(c * m[(power, 0) if tag == 0 else (0, power)]
               for power, c in enumerate((0, 1, 14, 36, 24)) if power)


def cross_square(m):
    return m[(1, 1)] + 2 * m[(1, 2)] + 2 * m[(2, 1)] + 4 * m[(2, 2)]


def rank_moments(law, k, lengths, trim):
    heads = pooled_moments(law, k, lengths, trim, 0)
    if law != "fixed_66":
        q = k * square(heads, 0)
        q2 = k * fourth(heads, 0) + k * (k - 1) * cross_square(heads)
        return q, q2 - q * q
    a = k - 1
    ordinary = pooled_moments(law, k, lengths, trim, 2)
    assert square(ordinary, 0) == square(heads, 1)
    assert fourth(ordinary, 0) == fourth(heads, 1)
    q = square(heads, 0) + a * square(heads, 1)
    q2 = (fourth(heads, 0) + a * fourth(heads, 1) + 2 * a * cross_square(heads)
          + a * (a - 1) * cross_square(ordinary))
    return q, q2 - q * q


def endpoint_moments(law, k, lengths):
    pooled = []
    for trim in (0, 1):
        n = sum(lengths) - trim * len(lengths)
        mean, var = rank_moments(law, k, lengths, trim)
        factor = Fraction(k, n)
        pooled.append((mean * factor - n, var * factor ** 2))
    panel_by_panel = []
    for n in lengths:
        mean, var = rank_moments(law, k, (n,), 0)
        factor = Fraction(k, n)
        panel_by_panel.append((mean * factor - n, var * factor ** 2))
    panelwise = tuple(map(sum, zip(*panel_by_panel)))
    return (*pooled, panelwise)


def brute_moments(law, k, lengths):
    supports = []
    for n in lengths:
        supports.append([
            w for w in itertools.product(range(k), repeat=n)
            if (law == "iid" or all(a != b for a, b in zip(w, w[1:])))
            and (law != "fixed_66" or w[0] == k - 1)
        ])
    n = math.prod(map(len, supports))
    sums = [Fraction()] * 3
    squares = [Fraction()] * 3
    for words in itertools.product(*supports):
        values = rational_scores(words, k)
        sums = [a + value for a, value in zip(sums, values)]
        squares = [a + value * value for a, value in zip(squares, values)]
    return tuple((a / n, b / n - (a / n) ** 2) for a, b in zip(sums, squares)), n


def iid_variances(k, lengths):
    def one(n):
        return Fraction(2 * (k - 1) * (n - 1), n)
    return (one(sum(lengths)), one(sum(lengths) - len(lengths)), sum(map(one, lengths)))


def bank_path(law):
    return SCRATCH / f"shortcut_{law}.npz"


def simulate():
    for stream, law in enumerate(LAW_NAMES[:3]):
        start = time.perf_counter()
        rng = rng_for(SEED, stream)
        ranks = []
        filters = []
        for _ in range(0, DRAWS, 2000):
            packet = build_packet(rng, law, LENGTHS, 2000, primary_words)
            verify_packet(packet, law)
            r, complete, _ = primary_ranks(packet)
            ranks.append(r)
            filters.append(complete)
        np.savez_compressed(bank_path(law), ranks=np.concatenate(ranks), complete=np.concatenate(filters))
        print(f"{law}: {DRAWS:,} packets, {sum(x.sum() for x in filters):,} complete, "
              f"{time.perf_counter() - start:.3f}s", flush=True)


def validate_law(law, means, variances, ranks, complete):
    means = np.asarray(list(map(float, means)))
    variances = np.asarray(list(map(float, variances)))
    two_moment_df = 2 * means ** 2 / variances
    targets = {
        "original": CUTOFFS,
        "mean_scaled": chi2.ppf(.95, DFS) * means / DFS,
        "two_moment": chi2.ppf(.95, two_moment_df) * variances / (2 * means),
    }
    out = {
        "df_after_two_moment_match": two_moment_df.tolist(),
        "cutoffs": {method: values.tolist() for method, values in targets.items()},
    }

    values = scores(ranks)
    squared = (values - means) ** 2
    z = ((squared.mean(axis=0) - variances) * len(values) ** .5
         / squared.std(axis=0, ddof=1))
    assert np.max(np.abs(z)) < 6
    out["exact_variance_z"] = z.tolist()

    for label, selection in (("unconditional", values), ("full_coverage", values[complete])):
        n = len(selection)
        fits = {}
        for method, cutoffs in targets.items():
            percentages = {}
            for name, count in zip(ENDPOINTS, (selection > cutoffs).sum(axis=0)):
                interval = wilson(int(count), n, 1 - .05 / 36)
                percentages[name] = {
                    "hits": int(count),
                    "rate": float(count / n),
                    "wilson_95": wilson(int(count), n),
                    "simultaneous_wilson_36": interval,
                    "band": band_decision(interval),
                }
            fits[method] = percentages
        out[label] = {"draws": n, "methods": fits}
    print(f"{law} validation complete.", flush=True)
    return out


def report():
    tiny = []
    calculated = {}
    manifest = {}
    for law in LAW_NAMES[:3]:
        for lengths in ((3, 4), (1, 3)):
            observed, states = brute_moments(law, 3, lengths)
            assert endpoint_moments(law, 3, lengths) == observed
            tiny.append({"law": law, "lengths": lengths, "states": states})

        results = endpoint_moments(law, K, LENGTHS)
        means, variances = zip(*results)
        assert tuple(means) == exact(law, K, LENGTHS)["unconditional"]
        if law == "iid":
            assert tuple(variances) == iid_variances(K, LENGTHS)

        path = bank_path(law)
        with np.load(path, allow_pickle=False) as receipt:
            ranks, complete = receipt["ranks"], receipt["complete"]
        out = validate_law(law, means, variances, ranks, complete)
        out["exact_means"] = [str(x) for x in means]
        out["exact_population_variances"] = [str(x) for x in variances]
        out["population_variances"] = list(map(float, variances))
        calculated[law] = out
        manifest[path.name] = {"bytes": path.stat().st_size, "sha256": sha256(path)}
    path = RESULTS / "variance_shortcuts.json"
    path.write_text(json.dumps({"seed": SEED, "tiny_checks": tiny, "laws": calculated,
                               "generated_rank_banks": manifest}, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {path}.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("simulate", "report"))
    args = parser.parse_args()
    if args.stage == "simulate":
        simulate()
    else:
        report()
