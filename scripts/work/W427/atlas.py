"""Protect all published later isomorph endpoints in the flatness reference."""

import argparse
import itertools
import json
import math
import re
import time
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import numpy as np

from audit import audit_words
from opening import PREFIX
from profiles import Profile, expected_rank
from screen import (DOSES, K, NAMES, RESULTS, SCRATCH, holm, panel_ranks_and_coverage,
                    primary_ranks, primary_words, read_eye, rng_for, sha256, ticket_weights,
                    verify_packet, wilson)
from triples import TRIPLES, compare, group_data, simulate_ranks

SOURCE = Path("notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md")
SHORT_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
SOURCES = {"primary": 4272026120512, "independent": 4272026120513}
DRAWS = 100000


@dataclass(frozen=True)
class Gap:
    start: int
    end: int
    left: int
    right: int | None


def first_occurrences(word):
    first = {}
    return [first.setdefault(int(label), i) for i, label in enumerate(word)]


def read_masks(packet):
    pattern = re.compile(r"^\| (P\d{2}) \| (\w+) \[(\d+),(\d+)\) / (\w+) \[(\d+),(\d+)\) \|", re.M)
    rows = pattern.findall(SOURCE.read_text(encoding="utf-8"))
    assert [row[0] for row in rows] == [f"P{i:02}" for i in range(1, 19)]
    masks = tuple(np.zeros(len(word), dtype=bool) for word in packet)
    by_name = dict(zip(SHORT_NAMES, range(len(packet))))
    for _, first, start, end, second, start2, end2 in rows:
        a, b = by_name[first], by_name[second]
        s, e, t, u = map(int, (start, end, start2, end2))
        assert PREFIX <= s < e <= len(packet[a]) and PREFIX <= t < u <= len(packet[b])
        assert e - s == u - t
        left, right = packet[a][s:e], packet[b][t:u]
        assert first_occurrences(left) == first_occurrences(right)
        np.testing.assert_array_equal(left[:, None] == left[None, :], right[:, None] == right[None, :])
        masks[a][s:e] = True
        masks[b][t:u] = True
    assert sum(mask.sum() for mask in masks) == 363
    later = [int(mask.sum()) for mask in masks]
    for mask in masks:
        mask[:PREFIX] = True
    assert sum(mask.sum() for mask in masks) == 579
    return masks, later


def gap_plan(word, mask):
    fixed = np.flatnonzero(mask)
    assert fixed[0] == 0
    gaps = []
    for a, b in zip(fixed, fixed[1:]):
        if b == a + 1:
            assert word[a] != word[b]
        else:
            gaps.append(Gap(int(a + 1), int(b), int(word[a]), int(word[b])))
    if fixed[-1] < len(word) - 1:
        gaps.append(Gap(int(fixed[-1] + 1), len(word), int(word[fixed[-1]]), None))
    assert sum(g.end - g.start for g in gaps) == len(word) - mask.sum()
    return tuple(gaps)


def explicit_reject_right(rng, candidates, k, weights):
    cumulative = weights.cumsum()
    previous = candidates[:, -1]
    pending = np.arange(len(candidates))
    successor = np.empty(len(pending), dtype=np.uint8)
    while pending.size:
        proposal = np.searchsorted(cumulative, rng.integers(cumulative[-1], size=pending.size), side="right")
        legal = proposal != previous[pending]
        successor[pending[legal]] = proposal[legal]
        pending = pending[~legal]
    assert np.all(successor != previous) and np.all(successor < k)
    return successor


def bridge_words(rng, n, draws, k, left, right, method, weights=None):
    if right is None:
        sampler = primary_words if method == "primary" else audit_words
        return sampler(rng, n + 1, draws, k, left, True, weights)[:, 1:]
    output = np.empty((draws, n), dtype=np.uint8)
    accepted = 0
    proposed = 0
    cap = 256 * draws
    while accepted < draws and proposed < cap:
        batch = min(cap - proposed, max(32, 2 * (draws - accepted)), 8192)
        proposed += batch
        if method == "primary":
            candidate = primary_words(rng, n + 1, batch, k, left, True, weights)[:, 1:]
            terminal = candidate[:, -1]
            legal = terminal != right
            if weights is not None:
                maximum_permitted = np.delete(weights, right).max()
                ticket = rng.integers(weights.sum() - weights[terminal], size=batch)
                legal &= ticket < weights.sum() - maximum_permitted
        elif weights is None:
            candidate = rng.integers(k, size=(batch, n), dtype=np.uint8)
            legal = ((candidate[:, 0] != left) & (candidate[:, -1] != right)
                     & np.all(candidate[:, 1:] != candidate[:, :-1], axis=1))
        else:
            candidate = audit_words(rng, n + 1, batch, k, left, True, weights)[:, 1:]
            legal = explicit_reject_right(rng, candidate, k, weights) == right
        keep = candidate[legal][:draws - accepted]
        output[accepted:accepted + len(keep)] = keep
        accepted += len(keep)
    if accepted != draws:
        raise TimeoutError(f"atlas gap cap: accepted {accepted}/{draws} in {proposed}")
    return output


def bridged_packet(rng, packet, plans, masks, draws, method, weights=None):
    words = []
    for template, gaps, fixed in zip(packet, plans, masks):
        panels = np.broadcast_to(template, (draws, len(template))).copy()
        for gap in gaps:
            n = gap.end - gap.start
            panels[:, gap.start:gap.end] = bridge_words(rng, n, draws, K, gap.left, gap.right,
                                                        method, weights)
        assert np.all(panels[:, fixed] == template[fixed])
        words.append(panels)
    verify_packet(words, "fixed_66")
    return tuple(words)


def exact_bridge(n, k, left, right, weights):
    def probability(word):
        return math.prod(Fraction(int(weights[b]), int(sum(weights) - weights[a]))
                         for a, b in zip(word, word[1:]))

    expected = {}
    optimized = {}
    for word in itertools.product(range(k), repeat=n):
        forced = (left, *word) if right is None else (left, *word, right)
        if any(a == b for a, b in zip(forced, forced[1:])):
            continue
        expected[word] = probability(forced)
        optimized[word] = probability((left, *word))
        if right is not None:
            maximum = max(w for j, w in enumerate(weights) if j != right)
            optimized[word] *= Fraction(int(sum(weights) - maximum), int(sum(weights) - weights[word[-1]]))
    assert expected
    expected_sum = sum(expected.values())
    optimized_sum = sum(optimized.values())
    reference = {key: p / expected_sum for key, p in expected.items()}
    assert reference == {key: p / optimized_sum for key, p in optimized.items()}
    return reference


def tiny_checks():
    draws = 30000
    rows = []
    designs = [(n, right) for n in (1, 2, 4) for right in (0, 1)] + [(4, None)]
    for case, (n, right) in enumerate(designs):
        for weighted in (False, True):
            weights = ticket_weights(3, 1, DOSES["shift_15"]) if weighted else None
            expected = exact_bridge(n, 3, 0, right, np.ones(3, dtype=int) if weights is None else weights)
            for method in SOURCES:
                rng = rng_for(SOURCES[method], 500 + 2 * case + weighted)
                paths = bridge_words(rng, n, draws, 3, 0, right, method, weights)
                counts = Counter(map(tuple, paths.tolist()))
                assert set(counts) <= set(expected)
                cells = [(counts[word], p) for word, p in expected.items() if p >= Fraction(5, 1000)]
                small = [word for word, p in expected.items() if p < Fraction(5, 1000)]
                if small:
                    cells += [(sum(counts[w] for w in small), sum(expected[w] for w in small))]
                deviations = []
                for count, chance in cells:
                    p = float(chance)
                    dev = abs(count - draws * p)
                    se = math.sqrt(draws * p * (1 - p))
                    assert dev <= 6 * se + 1
                    deviations.append(dev / se if se else 0)
                rows.append({"gap": n, "right": right, "weighted": weighted, "sampler": method,
                             "paths": len(expected), "draws": draws, "max_z": max(deviations)})
    return rows


def bank_path(method, label):
    return SCRATCH / f"atlas_{method}_{label}.npz"


def simulate(method):
    if method == "primary":
        rows = tiny_checks()
        path = RESULTS / "atlas_tiny.json"
        path.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {path}. {len(rows)} exact and sampled checks.", flush=True)
    packet = read_eye()
    masks, _ = read_masks(packet)
    plans = tuple(gap_plan(word, mask) for word, mask in zip(packet, masks))
    counts, groups = group_data(packet, TRIPLES, protected=masks)
    cohorts = ((0, "grouped", DRAWS, None), (1, "bridge", DRAWS, None))
    if method == "primary":
        cohorts += ((2, "control", 2000, None), (3, "shift_05", 2000, DOSES["shift_05"]),
                    (4, "shift_15", 2000, DOSES["shift_15"]))
    for stream, label, total, dose in cohorts:
        start = time.perf_counter()
        rng = rng_for(SOURCES[method], stream)
        weights = None if dose is None else ticket_weights(K, 10, dose)
        batches = []
        for offset in range(0, total, 2000):
            if label == "grouped":
                ranks, complete = simulate_ranks(rng, packet, counts, groups, 2000, method,
                                                 protected=masks, check=64 if offset == 0 else 0)
                rank = ranks[:, 0]
            else:
                paths = bridged_packet(rng, packet, plans, masks, 2000, method, weights)
                ranker = primary_ranks if method == "primary" else panel_ranks_and_coverage
                replay = panel_ranks_and_coverage if method == "primary" else primary_ranks
                ranks, complete, trim = ranker(paths)
                if offset == 0:
                    for entire, check in zip((ranks, complete, trim), replay(tuple(w[:64] for w in paths))):
                        np.testing.assert_array_equal(entire[:64], check)
                rank = ranks[:, 0]
            batches.append((rank, complete))
        ranks, complete = map(np.concatenate, zip(*batches))
        np.savez_compressed(bank_path(method, label), ranks=ranks, complete=complete)
        print(f"{method} {label}: {total:,} packets, {complete.sum():,} complete, "
              f"{time.perf_counter() - start:.3f}s", flush=True)


def get_ref(method, label):
    with np.load(bank_path(method, label), allow_pickle=False) as receipt:
        return receipt["ranks"], receipt["complete"]


def profile_plants(packet, plans, masks):
    results = {}
    for stream, label, delta in ((1000, "uniform", None), (2000, "shift_15", DOSES["shift_15"])):
        weights = None if delta is None else ticket_weights(K, 10, delta)
        cards = []
        for i in range(256):
            rng = rng_for(SOURCES["primary"], stream + i)
            while True:
                plant = tuple(w[0] for w in bridged_packet(rng, packet, plans, masks, 1, "primary", weights))
                pooled = np.bincount(np.concatenate(plant), minlength=K)
                if np.all(pooled > 0):
                    break
            observed = int(pooled @ pooled)
            counts, groups = group_data(plant, TRIPLES, protected=masks)
            accepted = []
            n = 0
            proposals = 0
            while n < 499 and proposals < 4 * 499:
                batch = min(4 * 499 - proposals, max(32, 2 * (499 - n)))
                ranks, complete = simulate_ranks(rng, plant, counts, groups, batch, "primary")
                keep = ranks[complete, 0][:499 - n]
                accepted.extend(keep)
                n += len(keep)
                proposals += batch
            hits = int((np.asarray(accepted) >= observed).sum()) if n == 499 else None
            cards.append({"hits": hits, "proposed": proposals})
        known = [row for row in cards if row["hits"] is not None]
        hits = sum(row["hits"] + 1 <= .05 * 500 for row in known)
        results[label] = {"completed": len(known), "unknown": len(cards) - len(known),
                          "rejects": hits, "wilson_95": wilson(hits, len(known)), "cases": cards}
        print(f"atlas grouped {label}: {hits}/{len(known)} reject, {len(cards) - len(known)} caps.",
              flush=True)
    uniform, dose = results["uniform"], results["shift_15"]
    results["passes_control_size_and_power"] = (
        uniform["wilson_95"] is not None and uniform["wilson_95"][0] <= .05
        and dose["completed"] > 0 and dose["rejects"] / dose["completed"] >= .80
    )
    return results


def report():
    packet = read_eye()
    masks, later = read_masks(packet)
    plans = tuple(gap_plan(word, mask) for word, mask in zip(packet, masks))
    counts, groups = group_data(packet, TRIPLES, protected=masks)
    pooled = counts.sum(axis=0)
    observed = int(pooled @ pooled)
    exact = expected_rank([
        Profile(np.empty(0), free, counts[list(members)].sum(axis=0)) for members, free in groups
    ], K)
    n = sum(map(len, packet))
    methods = {}
    manifest = {}
    for method in SOURCES:
        results = {}
        for label in ("grouped", "bridge"):
            ranks, complete = get_ref(method, label)
            results[label] = {"unconditional": compare(ranks, n, observed),
                              "full_coverage": compare(ranks[complete], n, observed),
                              "rank_sd": float(ranks.std(ddof=1)),
                              "score_sd": float(ranks.std(ddof=1) * K / n)}
            if label == "grouped":
                z = (ranks.mean() - float(exact)) * len(ranks) ** .5 / ranks.std(ddof=1)
                assert abs(z) < 6
                results[label]["exact_mean_z"] = z
            path = bank_path(method, label)
            manifest[path.name] = {"bytes": path.stat().st_size, "sha256": sha256(path)}
        adjusted = holm(np.array([row["full_coverage"]["eye_inclusive_p"] for row in results.values()]))
        for row, p in zip(results.values(), adjusted):
            row["full_coverage"]["holm_p"] = float(p)
        methods[method] = results
    conservative = {
        label: all(method[label]["full_coverage"]["holm_p"] <= .05 for method in methods.values())
        for label in ("grouped", "bridge")
    }
    bridge_ref, covered = get_ref("primary", "bridge")
    ref = np.sort(bridge_ref[covered])
    bridge_controls = {}
    for label in ("control", "shift_05", "shift_15"):
        ranks, complete = get_ref("primary", label)
        n_plant = int(complete.sum())
        p = (1 + len(ref) - np.searchsorted(ref, ranks[complete], side="left")) / (1 + len(ref))
        hits = int((p <= .05).sum())
        bridge_controls[label] = {"complete": n_plant, "hits": hits, "wilson_95": wilson(hits, n_plant)}
        path = bank_path("primary", label)
        manifest[path.name] = {"bytes": path.stat().st_size, "sha256": sha256(path)}
    profile_controls = profile_plants(packet, plans, masks)
    out = {
        "seeds": SOURCES,
        "message_order": NAMES,
        "later_anchors_by_panel": later,
        "free_cells_by_panel": [int((~mask).sum()) for mask in masks],
        "free_labels_by_group": [len(labels) for _, labels in groups],
        "gaps_per_panel": list(map(len, plans)),
        "atlas_sha256": sha256(SOURCE),
        "exact_grouped_mean_rank": str(exact),
        "methods": methods,
        "robust_departures": conservative,
        "bridge_controls": bridge_controls,
        "grouped_controls": profile_controls,
        "generated_rank_banks": manifest,
    }
    path = RESULTS / "atlas.json"
    path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {path}. Atlas departures: {conservative}.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=(*SOURCES, "report"))
    args = parser.parse_args()
    if args.stage in SOURCES:
        simulate(args.stage)
    else:
        report()
