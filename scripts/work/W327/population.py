"""Exact-model expected pair timing, with a second absorbing-state derivation."""

from itertools import accumulate, combinations, product
from math import comb, fsum, prod
from time import process_time

import numpy as np

from bench import ALPHABET, LENGTHS, PAIR_ID, PAIRS, RESULTS, load, probabilities, save, utc


def binomial_wait(k, p, n):
    return np.array([0.0 if g < k else comb(g - 1, k - 1) * p**k * (1.0 - p)**(g - k)
                     for g in range(1, n)])


def pair_closed_same(m, p, d, n):
    return (p / m) * (binomial_wait(d, p, n) + binomial_wait(m - d, p, n))


def pair_closed_different(m, p, width, q, n):
    other = 1 - p - q
    values = []
    for g in range(1, n):
        middle = g - 1
        values.append(fsum(comb(middle, a) * comb(middle - a, b) * p**a * q**b * other**(middle-a-b)
                           for a in range(min(m, g)) for b in range(min(width, g - a))))
    return np.asarray(values) * (2 * p * q / (m * width))


def process_same(k, p, n):
    active = np.zeros(k)
    active[-1] = 1
    out = []
    for _ in range(1, n):
        out.append(p * active[0])
        step = active * (1.0 - p)
        step[:-1] += active[1:] * p
        active = step
    return np.array(out)


def pair_dp_same(m, p, d, n):
    return (p / m) * (process_same(d, p, n) + process_same(m - d, p, n))


def process_different(m, p, w, q, n):
    active = np.zeros((m, w))
    active[-1, :] = 1.0 / w
    out = []
    for _ in range(1, n):
        out.append(q * float(active[:, 0].sum()))
        step = active * (1.0 - p - q)
        step[:-1, :] += active[1:, :] * p
        step[:, :-1] += active[:, 1:] * q
        active = step
    return np.array(out)


def pair_dp_different(m, p, width, q, n):
    return (p / m) * process_different(m, p, width, q, n) + (q / width) * process_different(width, q, m, p, n)


def rates(widths, freqs, n, route):
    block_starts = list(accumulate((0, *widths)))
    pools = [tuple(range(a, b)) for a, b in zip(block_starts, block_starts[1:])]
    owner = {g: (i, j) for i, block in enumerate(pools) for j, g in enumerate(block)}
    inventory = sum(widths)
    profiles = []
    truths = []
    cache = {}
    fn_same, fn_diff = ((pair_closed_same, pair_closed_different) if route == "closed"
                        else (pair_dp_same, pair_dp_different))
    for a, b in combinations(range(inventory), 2):
        i, x = owner[a]
        j, y = owner[b]
        is_same = i == j
        key = (i, y - x, True) if is_same else (i, j, False)
        if key not in cache:
            cache[key] = (fn_same(widths[i], freqs[i], y - x, n) if is_same else
                          fn_diff(widths[i], freqs[i], widths[j], freqs[j], n))
        profiles.append(cache[key])
        truths.append(is_same)
    return np.array(profiles), np.array(truths, dtype=bool), pools


def expected(bank, lengths):
    grid = np.arange(1, bank.shape[1] + 1)
    opportunities = sum(np.maximum(length - grid, 0) for length in lengths)
    raw = bank * opportunities
    if len(grid) < 32:
        return raw
    return np.column_stack((raw[:, :31], raw[:, 31:].sum(axis=1)))


def tiny_exact(widths, integer_frequencies, length):
    """Integer numerator over every literal source path and uniform phase vector."""
    n = sum(widths)
    lookup = {pair: j for j, pair in enumerate(combinations(range(n), 2))}
    tally = np.zeros((len(lookup), length - 1), dtype=np.int64)
    offsets = list(accumulate((0, *widths)))
    starts = list(product(*(range(w) for w in widths)))
    for source in product(range(len(widths)), repeat=length):
        mass = prod(integer_frequencies[s] for s in source)
        for initial in starts:
            phase = list(initial)
            body = []
            for s in source:
                body.append(offsets[s] + phase[s])
                phase[s] = (phase[s] + 1) % widths[s]
            for a, x in enumerate(body):
                between = set()
                for b in range(a + 1, length):
                    y = body[b]
                    if x != y and x not in between and y not in between:
                        edge = (min(x, y), max(x, y))
                        tally[lookup[edge], b - a - 1] += mass
                    between.add(y)
    denominator = sum(integer_frequencies)**length * len(starts)
    return tally / denominator, len(starts) * len(widths)**length


def qualify():
    families = [((3, 3), (2, 5)), ((4, 3), (7, 2)), ((3, 3, 4), (1, 2, 4)), ((3, 4, 4), (3, 2, 4))]
    worst = exact_rows = values = 0
    for widths, freq in families:
        p = [x / sum(freq) for x in freq]
        for length in (4, 5, 6):
            observed, cases = tiny_exact(widths, freq, length)
            exact_rows += cases
            for method in ("closed", "state"):
                events, _, _ = rates(widths, p, length, method)
                estimated = expected(events, (length,))
                worst = max(worst, float(np.max(np.abs(estimated - observed))))
                values += observed.size
    assert worst < 1e-10
    return {"tiny_exact_cases": 12, "literal_source_phase_rows": exact_rows,
            "count_cells_compared": values, "worst_absolute_discrepancy": worst}


def group_score(groups, weights):
    return fsum(float(weights[PAIR_ID[a, b]]) for pool in groups for a, b in combinations(pool, 2))


def best_exchange(pools, weights, verify=False):
    best = None
    gain = -np.inf
    tested = 0
    for i, j in combinations(range(len(pools)), 2):
        left, right = pools[i], pools[j]
        labels = sorted((*left, *right))
        original = group_score((left, right), weights)
        width = len(left)
        if verify:
            cases = [tuple(labels[x] for x in range(len(labels)) if mask & (1 << x))
                     for mask in range(1, 1 << len(labels)) if mask.bit_count() == width]
        else:
            cases = combinations(labels, width)
        for proposed in cases:
            if len(left) == len(right) and labels[0] not in proposed:
                continue
            other = tuple(x for x in labels if x not in proposed)
            difference = group_score((proposed, other), weights) - original
            tested += 1
            if difference > gain:
                gain = difference
                best = (i, j, proposed, other)
    return gain, best, tested


def independence_witness(pools, witness, weights, alternate):
    i, j, proposed, other = witness
    substitute = list(pools)
    substitute[i] = proposed
    substitute[j] = other
    assert sorted(x for pool in substitute for x in pool) == list(range(83))
    old = {tuple(sorted(pair)) for group in pools for pair in combinations(group, 2)}
    new = {tuple(sorted(pair)) for group in substitute for pair in combinations(group, 2)}
    removed = sorted(old - new)
    added = sorted(new - old)
    assert len(added) == len(removed)
    alt_gain = fsum(float(alternate[PAIR_ID[a, b]]) for a, b in added)
    alt_gain -= fsum(float(alternate[PAIR_ID[a, b]]) for a, b in removed)
    base_gain = group_score(substitute, weights) - group_score(pools, weights)
    assert abs(base_gain - alt_gain) < 1e-10
    return {"changed_pools": [i, j], "original_pools": [pools[i], pools[j]],
            "after": [proposed, other], "added_false_edges": added, "removed_true_edges": removed,
            "independent_gain": alt_gain}


def source_arm(name, widths, proportions, empirical):
    bank, truth, pools = rates(widths, proportions, max(LENGTHS), "closed")
    state, verified, secondary_pools = rates(widths, proportions, max(LENGTHS), "state")
    assert np.array_equal(truth, verified) and pools == secondary_pools
    tallies = expected(bank, LENGTHS)
    state_tallies = expected(state, LENGTHS)
    cases = {"limit": tallies, "first_five": expected(bank, LENGTHS[:5])}
    independent = {"limit": state_tallies, "first_five": expected(state, LENGTHS[:5])}
    discrepancy = {key: float(np.max(np.abs(value - independent[key]))) for key, value in cases.items()}
    assert max(discrepancy.values()) < 1e-10
    expected_rates = {}
    for raw, out, p in ((cases["limit"], expected_rates, "closed"),
                        (independent["limit"], expected_rates, "state")):
        hist = np.array([raw[truth == a].sum(axis=0) for a in (False, True)])
        out[p] = hist / hist.sum(axis=1, keepdims=True)
    records = {}
    for fit, a, b in (("theoretical", expected_rates["closed"], expected_rates["state"]),
                      ("frozen_empirical", empirical, empirical)):
        score = cases["first_five"] @ np.log(a[1] / a[0])
        replay = independent["first_five"] @ np.log(b[1] / b[0])
        assert float(np.max(np.abs(score - replay))) < 1e-10
        true_min = float(score[truth].min())
        false_max = float(score[~truth].max())
        largest_gain, roster, tested = best_exchange(pools, score)
        replayed_gain, _, replayed_tested = best_exchange(pools, replay, verify=True)
        assert replayed_tested == tested and abs(largest_gain - replayed_gain) < 1e-10
        status = "separates" if true_min > false_max else ("wrong_maximum" if largest_gain > 1e-9 else "unknown")
        witness = independence_witness(pools, roster, score, replay) if status == "wrong_maximum" else None
        records[fit] = {
            "status": status, "min_true_pair": true_min, "max_false_pair": false_max,
            "min_true_pair_id": PAIRS[int(np.flatnonzero(truth)[np.argmin(score[truth])])],
            "max_false_pair_id": PAIRS[int(np.flatnonzero(~truth)[np.argmax(score[~truth])])],
            "best_exchange_gain": largest_gain, "two_pool_exchanges": tested,
            "planted_objective": group_score(pools, score), "witness": witness,
        }
    return {"label": name, "probabilities": proportions, "expected_counts_agreement": discrepancy,
            "expected_gap_samples": [float(x) for x in cases["limit"].sum(axis=0)],
            "theoretical_gap_bank": expected_rates["closed"].tolist(), "results": records}


def main():
    start = utc()
    cpu = process_time()
    tiny = qualify()
    english = load(RESULTS / "calibration.json")
    flat = load(RESULTS / "flat_calibration.json")
    widths = english["widths"]
    assert widths == flat["widths"]
    wfreq = [x / 83 for x in widths]
    raw = [english["frequencies"].get(c, 0) + 1 for c in ALPHABET]
    efreq = [x / sum(raw) for x in raw]
    report = [
        source_arm("flat_iid", widths, wfreq, probabilities(flat["counts"]["gap"])),
        source_arm("english_iid", widths, efreq, np.array(english["probabilities_other_then_same"]["gap"])),
    ]
    save(RESULTS / "population.json", {"utc_started": start, "utc_finished": utc(), "tiny": tiny,
                                      "cpu_seconds": process_time() - cpu, "source_laws": report})
    print("tiny checks", tiny)
    for result in report:
        print(result["label"], result["results"])


if __name__ == "__main__":
    main()
