"""Full- and two-body exact pooled-multiset controls for the same W146 pair menu."""

import argparse
import time
from collections import Counter

import numpy as np

import audit
import frequency as main


DRAWS = 999
LOCAL_DRAWS = 9999
PROPOSALS = 96_000_000
TIME_LIMIT = 900
BATCH = 4096


def full_rejection(pool, sizes, predecessors, rng):
    n = len(pool)
    edges = np.cumsum([0, *sizes])
    next_join = np.ones(n - 1, dtype=bool)
    next_join[edges[1:-1] - 1] = False
    output = np.empty((DRAWS, n), dtype=np.uint8)
    count = 0
    proposed = 0
    started = time.perf_counter()
    while count < DRAWS and proposed < PROPOSALS and time.perf_counter() - started < TIME_LIMIT:
        batch = min(BATCH, PROPOSALS - proposed)
        words = rng.permuted(np.broadcast_to(pool, (batch, n)), axis=1)
        joins = (words[:, edges[:-1]] != predecessors).all(axis=1)
        inside = ~np.any((words[:, 1:] == words[:, :-1]) & next_join, axis=1)
        accepted = words[joins & inside][:DRAWS - count]
        output[count:count + len(accepted)] = accepted
        count += len(accepted)
        proposed += batch
    output = output[:count]
    return tuple(output[:, a:b] for a, b in zip(edges[:-1], edges[1:])), proposed


def full():
    started = time.perf_counter()
    predecessors, suffixes = main.read_csv()
    independent_starts, physical = audit.physical_suffixes()
    assert predecessors == independent_starts
    assert tuple(tuple(row) for row in suffixes) == physical
    sizes = tuple(map(len, suffixes))
    pool = np.concatenate(suffixes)
    reference, proposed = full_rejection(pool, sizes, predecessors, main.rng_for(110))
    draws = len(reference[0])
    payload = {"seed_stage": 110, "draws": draws, "proposed": proposed,
               "max_draws": DRAWS, "max_proposals": PROPOSALS, "max_elapsed_seconds": TIME_LIMIT}
    if draws == DRAWS:
        counts = main.body_counts(reference)
        stats = main.pair_stats(main.pair_details(counts))
        independent = []
        all_counts = Counter(pool.tolist())
        for packet in zip(*reference, strict=True):
            for row, start in zip(packet, predecessors, strict=True):
                assert audit.allowed(row.tolist(), start)
            histograms = [Counter(row.tolist()) for row in packet]
            assert sum(histograms, Counter()) == all_counts
            pairs = {(a, b): audit.pearson_pair(histograms[a], histograms[b]) for a, b in audit.PAIRS}
            independent.append(audit.group_peaks(pairs))
        error = float(np.max(np.abs(stats - independent)))
        assert error < 1e-10
        observed = main.observed_stats(suffixes)[0][2]
        observed_counts = list(map(Counter, physical))
        observed_pairs = {(a, b): audit.pearson_pair(observed_counts[a], observed_counts[b], exact=True)
                          for a, b in audit.PAIRS}
        assert np.allclose(observed, np.asarray(audit.group_peaks(observed_pairs), dtype=float), atol=1e-10, rtol=0)
        hits = int(main.upper_counts(stats[:, 0], observed[0]))
        assert hits == sum(row[0] >= observed[0] - 1e-10 * max(1, abs(observed[0])) for row in independent)
        medians = np.median(stats, axis=0)
        p = (1 + hits) / (1 + draws)
        payload.update({
            "status": "complete", "stats": observed.tolist(), "medians": medians.tolist(),
            "tail_hits": hits, "p": p, "both_splits_above": bool(np.all(observed[1:] > medians[1:])),
            "differing_from_primary": bool(p <= 0.05 and np.all(observed[1:] > medians[1:])),
            "independent_full_split_max_error": error,
        })
    else:
        payload["status"] = "UNKNOWN"
    payload["runtime_seconds"] = time.perf_counter() - started
    main.write_json(main.RESULTS / "exact_full_pool.json", payload)


def local():
    started = time.perf_counter()
    predecessors, physical = audit.physical_suffixes()
    indices = np.arange(main.K)
    results = []
    for case, (a, b) in enumerate(audit.PAIRS):
        left = np.asarray(physical[a], dtype=np.uint8)
        right = np.asarray(physical[b], dtype=np.uint8)
        starts = predecessors[a], predecessors[b]
        (new_left, new_right), proposed = audit.pair_reallocations(
            left, right, starts, LOCAL_DRAWS, main.rng_for(111, case))
        assert np.all(main.legal(new_left, starts[0]))
        assert np.all(main.legal(new_right, starts[1]))
        left_counts = main.label_counts(new_left)
        right_counts = main.label_counts(new_right)
        constant = np.bincount(np.r_[left, right], minlength=main.K)
        assert np.all(left_counts + right_counts == constant)
        used = indices[constant != 0]
        rows = np.stack((left_counts[:, used], right_counts[:, used]), axis=1)
        observe = np.array([audit.pearson_pair(Counter(left), Counter(right), exact=True)], dtype=float)[0]
        expectation = constant[used] * np.array([[len(left)], [len(right)]]) / (len(left) + len(right))
        independent = ((rows - expectation) ** 2 / expectation).sum(axis=(1, 2))
        default_route = main.pair_columns(left_counts, right_counts).sum(axis=-1)
        error = float(np.max(np.abs(independent - default_route)))
        assert error < 1e-10
        hits = int(main.upper_counts(independent, observe))
        assert hits == main.upper_counts(default_route, observe)
        results.append({
            "pair": "/".join((main.SHORT_NAMES[a], main.SHORT_NAMES[b])), "observed": observe,
            "null_median": float(np.median(independent)), "tail_hits": hits, "p": (1 + hits) / (1 + LOCAL_DRAWS),
            "proposed": proposed, "independent_max_error": error,
        })
    adjusted = main.holm(np.array([row["p"] for row in results]))
    for row, p in zip(results, adjusted.tolist(), strict=True):
        row["holm"] = p
    main.write_json(main.RESULTS / "exact_pair_pools.json", {
        "seed_stage": 111, "draws_per_pair": LOCAL_DRAWS, "pairs": results,
        "differing_from_primary": bool(np.any(adjusted <= 0.05)),
        "runtime_seconds": time.perf_counter() - started,
    })


STEPS = 8192


def neighbor_geometry(sizes, anchors):
    edges = np.cumsum([0, *sizes])
    count = edges[-1]
    left = np.arange(count) - 1
    right = np.arange(count) + 1
    external = np.full(count, -1)
    left[edges[:-1]] = -1
    right[edges[1:] - 1] = -1
    external[edges[:-1]] = anchors
    return left, right, external


def swap_rows(state, a, b, geometry, rows):
    left, right, external = geometry
    first = state[rows, a]
    second = state[rows, b]
    state[rows, a], state[rows, b] = second, first
    legal = np.ones(len(rows), dtype=bool)
    for index, value in ((a, second), (b, first)):
        before = left[index]
        after = right[index]
        legal &= np.where(before < 0, external[index] != value, state[rows, np.maximum(before, 0)] != value)
        legal &= (after < 0) | (state[rows, np.maximum(after, 0)] != value)
    bad = rows[~legal]
    state[bad, a[~legal]], state[bad, b[~legal]] = first[~legal], second[~legal]
    return legal & (first != second)


def swap_steps(initial, geometry, rng):
    n, k = initial.shape
    state = initial.copy()
    rows = np.arange(n)
    changed = np.zeros(n, dtype=int)
    for _ in range(STEPS):
        a, b = rng.integers(k, size=(2, n))
        changed += swap_rows(state, a, b, geometry, rows)
    return state, changed


def prove_small_swap():
    anchors = (0, 2)
    legal = audit.conditional_sets((1, 2, 1), (0, 2, 0), anchors)
    states = sorted(a + b for a, b in legal)
    initial = np.asarray(states, dtype=np.uint8)
    indices = {word: i for i, word in enumerate(states)}
    counts = np.zeros((len(states), len(states)), dtype=int)
    rows = np.arange(len(states))
    geometry = neighbor_geometry((3, 3), anchors)
    for a in range(6):
        for b in range(6):
            output = initial.copy()
            swap_rows(output, np.full(len(states), a), np.full(len(states), b), geometry, rows)
            for i, before in enumerate(states):
                direct = list(before)
                direct[a], direct[b] = direct[b], direct[a]
                if not audit.allowed(direct[:3], anchors[0]) or not audit.allowed(direct[3:], anchors[1]):
                    direct = before
                assert tuple(direct) == tuple(output[i])
                counts[i, indices[tuple(direct)]] += 1
    assert np.array_equal(counts, counts.T)
    assert np.all(counts.sum(axis=1) == 36)
    return len(states), int(counts.sum())


def exchangeable():
    started = time.perf_counter()
    tiny_states, edges_checked = prove_small_swap()
    starts, physical = audit.physical_suffixes()
    sizes = tuple(map(len, physical))
    observed = np.asarray([value for word in physical for value in word], dtype=np.uint8)
    geometry = neighbor_geometry(sizes, starts)
    hub, moves_to_hub = swap_steps(observed[None, :], geometry, main.rng_for(112))
    endpoints, moves = swap_steps(np.broadcast_to(hub, (DRAWS, len(observed))), geometry, main.rng_for(113))
    histogram = Counter(observed.tolist())
    split = np.cumsum(sizes)[:-1]
    packet = tuple(np.split(endpoints, split, axis=1))
    independent = []
    for row in zip(*packet, strict=True):
        assert all(audit.allowed(body.tolist(), start) for body, start in zip(row, starts, strict=True))
        counts = [Counter(body.tolist()) for body in row]
        assert sum(counts, Counter()) == histogram
        pairs = {(a, b): audit.pearson_pair(counts[a], counts[b]) for a, b in audit.PAIRS}
        independent.append(audit.group_peaks(pairs))
    scores = main.pair_stats(main.pair_details(main.body_counts(packet)))
    error = float(np.max(np.abs(scores - independent)))
    assert error < 1e-10
    actual = main.observed_stats(tuple(np.split(observed, split)))[0][2]
    hits = int(main.upper_counts(scores[:, 0], actual[0]))
    medians = np.median(scores, axis=0)
    p = (1 + hits) / (1 + DRAWS)
    main.write_json(main.RESULTS / "exact_exchangeable.json", {
        "states_in_toy": tiny_states, "exact_transitions_checked": edges_checked,
        "stages": (112, 113), "steps": STEPS, "draws": DRAWS,
        "hub_moves": int(moves_to_hub[0]),
        "branches_moves_min_median_max": [int(moves.min()), int(np.median(moves)), int(moves.max())],
        "branches_min_hamming_distance_from_observed": int(np.count_nonzero(endpoints != observed, axis=1).min()),
        "medians": medians.tolist(), "stats": actual.tolist(), "tail_hits": hits, "p": p,
        "both_splits_above": bool(np.all(actual[1:] > medians[1:])),
        "differing_from_primary": bool(p <= 0.05 and np.all(actual[1:] > medians[1:])),
        "independent_full_split_max_error": error, "runtime_seconds": time.perf_counter() - started,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", choices=("full", "local", "exchangeable"))
    args = parser.parse_args()
    {"full": full, "local": local, "exchangeable": exchangeable}[args.run]()
