"""Generate exact all-covered packets using finite occupancy path counts."""

import argparse
import json
import math
import time
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction

import numpy as np

from audit import tiny_joint
from moments import exact, path_count
from screen import (CUTOFFS, DFS, ENDPOINTS, K, LAW_NAMES, RESULTS, SCRATCH,
                    band_decision, panel_ranks_and_coverage, primary_ranks, rng_for,
                    scores, sha256, verify_packet, wilson)
from shorter import sizes

SEEDS = {"primary": 4272026120518, "independent": 4272026120519}
DRAWS = 150000
MODULUS = 1 << 64


@dataclass(frozen=True)
class EventTable:
    threshold: np.ndarray
    certain: np.ndarray
    possible: np.ndarray
    remainders: tuple


def rational_table(numerators, totals):
    thresholds = []
    certain = []
    possible = []
    remainders = []
    for num, total in zip(numerators, totals):
        assert 0 <= num <= total
        is_certain = num == total and total > 0
        threshold, rem = divmod(MODULUS * num, total) if total and not is_certain else (0, 0)
        thresholds.append(threshold)
        certain.append(is_certain)
        possible.append(total > 0)
        remainders.append((rem, total))
    return EventTable(np.array(thresholds, dtype=np.uint64), np.array(certain), np.array(possible),
                      tuple(remainders))


def randbelow(rng, upper):
    bits = (upper - 1).bit_length()
    if not bits:
        return 0
    mask = (1 << bits) - 1
    while True:
        ticket = int.from_bytes(rng.bytes((bits + 7) // 8), "little") & mask
        if ticket < upper:
            return ticket


def exact_events(rng, table, state, raw=None):
    assert np.all(table.possible[state])
    if raw is None:
        raw = rng.bit_generator.random_raw(len(state))
    thresholds = table.threshold[state]
    successes = (raw < thresholds) | table.certain[state]
    for i in np.flatnonzero((raw == thresholds) & ~table.certain[state]):
        remainder, total = table.remainders[state[i]]
        if remainder:
            successes[i] = randbelow(rng, total) < remainder
    return successes


def cell_kinds(law, lengths):
    kinds = []
    for n in lengths:
        if law == "iid":
            kinds.extend(["free"] * n)
        else:
            kinds.append("fixed" if law == "fixed_66" else "free")
            kinds.extend(["different"] * (n - 1))
    return kinds


def old_new(kind, d, k):
    if kind == "fixed":
        return int(d > 0), int(d == 0)
    return (d if kind == "free" else max(0, d - 1)), k - d


def continuation_tables(kinds, k):
    continuation = [None] * (len(kinds) + 1)
    continuation[-1] = [0] * k + [1]
    draw_tables = [None] * len(kinds)
    for i in range(len(kinds) - 1, -1, -1):
        next_counts = continuation[i + 1]
        new_weight = []
        total = []
        for d in range(k + 1):
            old, new = old_new(kinds[i], d, k)
            weight = new * next_counts[d + 1] if new else 0
            new_weight.append(weight)
            total.append(old * next_counts[d] + weight)
        continuation[i] = total
        draw_tables[i] = rational_table(new_weight, total)
    return draw_tables, continuation[0][0]


def prefix_tables(kinds, k):
    partial = [1] + [0] * k
    draw_tables = []
    for kind in kinds:
        added = [0] * (k + 1)
        same = [0] * (k + 1)
        for d, paths in enumerate(partial):
            old, new = old_new(kind, d, k)
            same[d] = paths * old
            if new:
                added[d + 1] = paths * new
        partial = [a + b for a, b in zip(same, added)]
        draw_tables.append(rational_table(added, partial))
    return draw_tables, partial[k], sum(partial)


def coverage_tables(law, lengths, k):
    kinds = cell_kinds(law, lengths)
    first, z = continuation_tables(kinds, k)
    second, check, total = prefix_tables(kinds, k)
    assert z == check and total == path_count(law, k, lengths)
    assert Fraction(z, total) == exact(law, k, lengths)["coverage"]
    return kinds, first, second


def reveal_forward(rng, kinds, tables, draws, k, first):
    order = np.broadcast_to(np.arange(k, dtype=np.uint8), (draws, k)).copy()
    if kinds[0] == "fixed":
        order[:, [0, first]] = order[:, [first, 0]]
    output = np.empty((draws, len(kinds)), dtype=np.uint8)
    d = np.zeros(draws, dtype=np.int64)
    prev = np.zeros(draws, dtype=np.int64)
    rows = np.arange(draws)
    for i, (kind, table) in enumerate(zip(kinds, tables)):
        if kind == "fixed":
            output[:, i] = first
            d[d == 0] = 1
            prev.fill(0)
            continue
        added = exact_events(rng, table, d)
        old = ~added
        slots = np.empty_like(d)
        if np.any(added):
            indexes = rows[added]
            lowest = d[added]
            choice = lowest + rng.integers(k - lowest)
            chosen = order[indexes, choice].copy()
            order[indexes, choice] = order[indexes, lowest]
            order[indexes, lowest] = chosen
            slots[added] = lowest
        if np.any(old):
            deny = kind == "different"
            accepted = rng.integers(d[old] - int(deny))
            if deny:
                accepted += accepted >= prev[old]
            slots[old] = accepted
        output[:, i] = order[rows, slots]
        d += added
        prev = slots
    assert np.all(d == k)
    return output


def reveal_from_end(rng, kinds, tables, draws, k, first):
    d = np.full(draws, k, dtype=np.int64)
    new = np.empty((len(kinds), draws), dtype=bool)
    for i in reversed(range(len(kinds))):
        new[i] = exact_events(rng, tables[i], d)
        d -= new[i]
    assert np.all(d == 0)
    labels = np.arange(k, dtype=np.uint8)
    if kinds[0] == "fixed":
        free = labels[labels != first]
        order = np.column_stack((np.full(draws, first, dtype=np.uint8),
                                 rng.permuted(np.broadcast_to(free, (draws, len(free))), axis=1)))
    else:
        order = rng.permuted(np.broadcast_to(labels, (draws, k)), axis=1)

    output = np.empty((draws, len(kinds)), dtype=np.uint8)
    previous = np.zeros(draws, dtype=np.int64)
    rows = np.arange(draws)
    for i, kind in enumerate(kinds):
        if kind == "fixed":
            output[:, i] = first
            previous.fill(0)
        else:
            known = np.flatnonzero(~new[i])
            slots = d.copy()
            if known.size:
                slots[known] = rng.integers(d[known])
                if kind == "different":
                    clashes = known[slots[known] == previous[known]]
                    while clashes.size:
                        slots[clashes] = rng.integers(d[clashes])
                        clashes = clashes[slots[clashes] == previous[clashes]]
            output[:, i] = order[rows, slots]
            previous = slots
        d += new[i]
    assert np.all(d == k)
    return output


def verify_fallback():
    class Bytes:
        def __init__(self, value):
            self.value = value

        def bytes(self, n):
            return self.value.to_bytes(n, "little")

    table = rational_table((0, 1, 1), (1, 3, 1))
    boundary = table.threshold[1]
    assert not exact_events(Bytes(0), table, np.array([0]), np.array([0], dtype=np.uint64))[0]
    assert exact_events(Bytes(0), table, np.array([2]), np.array([0], dtype=np.uint64))[0]
    assert exact_events(Bytes(0), table, np.array([1]), np.array([boundary]))[0]
    assert not exact_events(Bytes(1), table, np.array([1]), np.array([boundary]))[0]


def draw_packet(seed_rng, law, lengths, draws, method, model, k=K, first=66):
    kinds, front, back = model
    if method == "primary":
        joined = reveal_forward(seed_rng, kinds, front, draws, k, first)
    else:
        joined = reveal_from_end(seed_rng, kinds, back, draws, k, first)
    packet = tuple(np.split(joined, np.cumsum(lengths)[:-1], axis=1))
    verify_packet(packet, law, k, first)
    return packet


def run_tiny(method):
    verify_fallback()
    rows = []
    lengths = (3, 4)
    for stream, law in enumerate(LAW_NAMES[:3], 10):
        distribution, exact_packets = tiny_joint(law)
        normalizer = sum(p for case, p in distribution.items() if case[-2])
        allowed = {case: p / normalizer for case, p in distribution.items() if case[-2]}
        model = coverage_tables(law, lengths, 3)
        rng = rng_for(SEEDS[method], stream)
        draws = 50000
        packet = draw_packet(rng, law, lengths, draws, method, model, 3, 2)
        ranks, complete, trim = primary_ranks(packet, 3)
        assert np.all(complete)
        seen = Counter(map(tuple, np.column_stack((ranks, complete, trim)).tolist()))
        assert set(seen) <= set(allowed)
        discrepancies = []
        small_n = small_p = 0
        for case, p in allowed.items():
            n = seen[case]
            if p < Fraction(5, 1000):
                small_n += n
                small_p += p
                continue
            discrepancies.append((n, p))
        if small_p:
            discrepancies.append((small_n, small_p))
        errors = []
        for n, chance in discrepancies:
            p = float(chance)
            se = math.sqrt(draws * p * (1 - p))
            assert abs(n - p * draws) <= 6 * se + 1
            errors.append(abs(n - p * draws) / se if se else 0)
        rows.append({"law": law, "draws": draws, "exact_base_states": exact_packets,
                     "exact_covered_cells": len(allowed), "max_z": max(errors)})
    out = SCRATCH / f"covered_{method}_tiny.json"
    out.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    print(f"{method} tiny coverage controls passed.", flush=True)


def bank_path(method, law):
    return SCRATCH / f"covered_{method}_{law}.npz"


def simulate(method):
    run_tiny(method)
    lengths = sizes(4)
    for stream, law in enumerate(LAW_NAMES[:3]):
        start = time.perf_counter()
        rng = rng_for(SEEDS[method], stream)
        model = coverage_tables(law, lengths, K)
        batches = []
        for offset in range(0, DRAWS, 2000):
            words = draw_packet(rng, law, lengths, 2000, method, model)
            ranks, complete, _ = primary_ranks(words)
            assert np.all(complete)
            if offset == 0:
                recount = panel_ranks_and_coverage(tuple(word[:64] for word in words))[0]
                np.testing.assert_array_equal(ranks[:64], recount)
            batches.append(ranks)
        ranks = np.concatenate(batches)
        np.savez_compressed(bank_path(method, law), ranks=ranks)
        print(f"{method} {law}: {len(ranks):,} all covered, {time.perf_counter() - start:.3f}s",
              flush=True)


def report():
    prior = json.loads((RESULTS / "shorter_synthetic.json").read_text(encoding="utf-8"))
    quarter = prior["length_sets"]["divisor_4"]["laws"]
    lengths = sizes(4)
    rows = {}
    manifest = {}
    for law in LAW_NAMES[:3]:
        expected = exact(law, K, lengths)
        cond_mean = np.asarray(list(map(float, expected["full_coverage"])))
        unconditional = np.asarray(list(map(float, expected["unconditional"])))
        cutoffs = {
            "nominal": CUTOFFS,
            "unconditional_mean": CUTOFFS * unconditional / DFS,
            "conditional_mean": CUTOFFS * cond_mean / DFS,
        }
        cohorts = {}
        for method in SEEDS:
            path = bank_path(method, law)
            with np.load(path, allow_pickle=False) as rec:
                values = scores(rec["ranks"], lengths)
            n = len(values)
            z_score = (values.mean(axis=0) - cond_mean) * n ** .5 / values.std(axis=0, ddof=1)
            assert np.max(np.abs(z_score)) < 6
            row = {"draws": n, "exact_mean_z": z_score.tolist()}
            fits = {}
            for shortcut, cutoff in cutoffs.items():
                previous = quarter[law]["methods"][method]["full_coverage"]
                differences = {}
                for name, count in zip(ENDPOINTS, (values > cutoff).sum(axis=0)):
                    i = previous["cells"][shortcut][name]["hits"]
                    m = previous["draws"]
                    pooled = (i + count) / (n + m)
                    se = math.sqrt(pooled * (1 - pooled) * (1 / n + 1 / m))
                    delta = (count / n - i / m) / se if se else 0.0
                    assert abs(delta) < 6
                    interval = wilson(int(count), n, 1 - .05 / 27)
                    differences[name] = {
                        "hits": int(count), "rate": float(count / n),
                        "simultaneous_27_wilson": interval, "band": band_decision(interval),
                        "rejection_reference_z": delta,
                    }
                fits[shortcut] = differences
            row["methods"] = fits
            cohorts[method] = row
            manifest[path.name] = {"bytes": path.stat().st_size, "sha256": sha256(path)}
        rows[law] = cohorts
    tiny = {method: json.loads((SCRATCH / f"covered_{method}_tiny.json").read_text(encoding="utf-8"))
            for method in SEEDS}
    path = RESULTS / "coverage_quarter.json"
    path.write_text(json.dumps({"seeds": SEEDS, "lengths": lengths, "laws": rows, "tiny": tiny,
                               "generated_rank_banks": manifest}, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {path}.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=(*SEEDS, "report"))
    args = parser.parse_args()
    if args.stage in SEEDS:
        simulate(args.stage)
    else:
        report()
