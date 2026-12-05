"""Shuffle unanchored label names while keeping the observed panel profiles."""

import argparse
import itertools
import json
import math
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction

import numpy as np

from opening import PREFIX, opening_packet
from screen import (DOSES, K, RESULTS, SCRATCH, primary_words, read_eye, rng_for,
                    sha256, wilson)

DRAWS = 100000
SOURCES = {"primary": 4272026120507, "independent": 4272026120508}


@dataclass(frozen=True)
class Profile:
    words: np.ndarray
    labels: np.ndarray
    counts: np.ndarray


def prepare(packet, k=K, prefix=PREFIX):
    fixed = np.zeros(k, dtype=np.int64)
    profiles = []
    for words in packet:
        counts = np.bincount(words, minlength=k)
        labels = np.setdiff1d(np.arange(k), words[:prefix])
        anchors = np.setdiff1d(np.arange(k), labels)
        fixed[anchors] += counts[anchors]
        profiles.append(Profile(words, labels, counts))
    return fixed, profiles


def fisher_yates(rng, size, draws):
    order = np.broadcast_to(np.arange(size), (draws, size)).copy()
    rows = np.arange(draws)
    for position in range(size - 1, 0, -1):
        swap = rng.integers(position + 1, size=draws)
        selected = order[rows, swap].copy()
        order[rows, swap] = order[:, position]
        order[:, position] = selected
    return order


def profile_sample(rng, fixed, profiles, draws, method, prefix=PREFIX, check=0):
    pooled = np.broadcast_to(fixed, (draws, len(fixed))).copy()
    replay_counts = np.zeros((check, len(fixed)), dtype=np.int64)
    for profile in profiles:
        labels = profile.labels
        counts = profile.counts[labels]
        if method == "primary":
            shuffled = rng.permuted(np.broadcast_to(counts, (draws, len(labels))), axis=1)
        else:
            order = fisher_yates(rng, len(labels), draws)
            shuffled = counts[order]
        pooled[:, labels] += shuffled

        for i in range(check):
            relabel = np.arange(len(fixed))
            if method == "primary":
                # Build a concrete permutation witness for the permuted count vector.
                available = defaultdict(list)
                for label in labels:
                    available[profile.counts[label]].append(label)
                for destination, count in zip(labels, shuffled[i]):
                    relabel[available[count].pop()] = destination
            else:
                relabel[labels[order[i]]] = labels
            assert np.array_equal(np.sort(relabel), np.arange(len(fixed)))
            reconstructed = relabel[profile.words]
            assert np.array_equal(reconstructed[:prefix], profile.words[:prefix])
            assert np.all(reconstructed[:-1] != reconstructed[1:])
            replay_counts[i] += np.bincount(reconstructed, minlength=len(fixed))
    scores = (pooled ** 2).sum(axis=1)
    complete = np.all(pooled > 0, axis=1)
    if check:
        np.testing.assert_array_equal(replay_counts, pooled[:check])
        np.testing.assert_array_equal((replay_counts ** 2).sum(axis=1), scores[:check])
        np.testing.assert_array_equal(np.all(replay_counts > 0, axis=1), complete[:check])
    return scores, complete


def tiny_profile():
    k = 4
    prefix = 2
    word_a = np.array([0, 1, 2, 0, 2, 1], dtype=np.uint8)
    word_b = np.array([0, 2, 1, 2, 1, 0], dtype=np.uint8)
    fixed, profiles = prepare((word_a, word_b), k, prefix)
    permutations = [list(itertools.permutations(p.labels)) for p in profiles]
    from_counts = Counter()
    from_words = Counter()
    for orders in itertools.product(*permutations):
        pooled = fixed.copy()
        for profile, order in zip(profiles, orders):
            pooled[profile.labels] += profile.counts[list(order)]
        from_counts[(int(pooled @ pooled), bool(np.min(pooled) > 0))] += 1
        decoded = []
        for profile, order in zip(profiles, orders):
            rename = dict(zip(order, profile.labels))
            decoded.extend(int(rename.get(label, label)) for label in profile.words)
        recounted = Counter(decoded)
        from_words[(sum(count ** 2 for count in recounted.values()), len(recounted) == k)] += 1
    assert from_counts == from_words
    total = sum(from_counts.values())
    nominal = expected_rank(profiles, k)
    assert Fraction(sum(rank * count for (rank, _), count in from_words.items()), total) == nominal
    return {
        "states": total,
        "mean_rank": str(nominal),
        "distribution": [{"rank": rank, "complete": complete, "multiplicity": count}
                         for (rank, complete), count in sorted(from_words.items())],
    }


def expected_rank(profiles, k):
    means = [Fraction()] * k
    variance = Fraction()
    for p in profiles:
        values = [Fraction(int(count)) for count in p.counts]
        a = sum(values[i] for i in p.labels) / len(p.labels) if len(p.labels) else None
        mass = values.copy()
        for i in p.labels:
            mass[i] = a
        variance += sum(a * a - b * b for a, b in zip(values, mass))
        means = [x + y for x, y in zip(means, mass)]
    return sum(mean ** 2 for mean in means) + variance


def bank_path(method):
    return SCRATCH / f"profile_{method}.npz"


def simulate(method):
    start = time.perf_counter()
    template = read_eye()
    fixed, profiles = prepare(template)
    seed = SOURCES[method]
    rng = rng_for(seed, 0)
    ranks = []
    coverage = []
    for begin in range(0, DRAWS, 2000):
        scores, complete = profile_sample(rng, fixed, profiles, 2000, method,
                                           check=64 if begin == 0 else 0)
        ranks.append(scores)
        coverage.append(complete)
    np.savez_compressed(bank_path(method), rank=np.concatenate(ranks), complete=np.concatenate(coverage))
    print(f"{method}: {DRAWS:,} name shuffles, {sum(x.sum() for x in coverage):,} complete, "
          f"{time.perf_counter() - start:.3f}s", flush=True)


def control_packet(rng, template, dose):
    while True:
        packet = tuple(w[0] for w in opening_packet(rng, template, 1, primary_words, dose))
        raw_count = np.bincount(np.concatenate(packet), minlength=K)
        if np.all(raw_count):
            return packet, int(raw_count @ raw_count)


def control_reference(rng, packet):
    fixed, profiles = prepare(packet)
    n = 499
    cap = 4 * n
    proposals = 0
    accepted = []
    count = 0
    while count < n and proposals < cap:
        batch = min(cap - proposals, max(32, 2 * (n - count)))
        ranks, complete = profile_sample(rng, fixed, profiles, batch, "primary")
        selected = ranks[complete][:n - count]
        accepted.append(selected)
        count += len(selected)
        proposals += batch
    if count < n:
        return None, proposals
    return np.concatenate(accepted), proposals


def control():
    template = read_eye()
    results = {}
    for stream, label, delta in ((1000, "uniform", None), (2000, "shift_15", DOSES["shift_15"])):
        cases = []
        for i in range(256):
            rng = rng_for(SOURCES["primary"], stream + i)
            packet, observed = control_packet(rng, template, delta)
            ranks, proposed = control_reference(rng, packet)
            hits = int((ranks >= observed).sum()) if ranks is not None else None
            cases.append({"inclusive_hits": hits, "proposed": proposed})
        completed = [row for row in cases if row["inclusive_hits"] is not None]
        rejects = sum(1 + row["inclusive_hits"] <= .05 * 500 for row in completed)
        results[label] = {
            "completed": len(completed),
            "unknown": len(cases) - len(completed),
            "rejects": rejects,
            "wilson_95": wilson(rejects, len(completed)),
            "cases": cases,
        }
        print(f"{label}: {rejects}/{len(completed)} reject; {len(cases) - len(completed)} caps.", flush=True)
    uniform, dose = results["uniform"], results["shift_15"]
    results["passes_control_size_and_power"] = (
        uniform["wilson_95"] is not None and uniform["wilson_95"][0] <= .05
        and dose["completed"] > 0 and dose["rejects"] / dose["completed"] >= .80
    )
    return results


def report():
    template = read_eye()
    fixed, profiles = prepare(template)
    n = sum(map(len, template))
    exact_mean_rank = expected_rank(profiles, K)
    counts = np.bincount(np.concatenate(template), minlength=K)
    assert np.all(counts > 0)
    observed = int(counts @ counts)
    methods = {}
    manifest = {}
    for method in SOURCES:
        path = bank_path(method)
        with np.load(path, allow_pickle=False) as receipt:
            rank, complete = receipt["rank"], receipt["complete"]
        z = (rank.mean() - float(exact_mean_rank)) * math.sqrt(len(rank)) / rank.std(ddof=1)
        assert abs(z) < 6
        data = {"exact_mean_z": z}
        for subset, selection in (("unconditional", rank), ("full_coverage", rank[complete])):
            hits = int((selection >= observed).sum())
            data[subset] = {
                "draws": len(selection),
                "eye_at_least": hits,
                "eye_ties": int((selection == observed).sum()),
                "eye_inclusive_p": (1 + hits) / (1 + len(selection)),
                "eye_hit_wilson_95": wilson(hits, len(selection)),
                "mean_score": float(selection.mean() * K / n - n),
                "score_q95": float(np.quantile(selection, 0.95, method="inverted_cdf") * K / n - n),
            }
        methods[method] = data
        manifest[path.name] = {"bytes": path.stat().st_size, "sha256": sha256(path)}
    controls = control()
    out = {
        "seeds": SOURCES,
        "prefix_length": PREFIX,
        "anchored_labels_per_panel": [K - len(p.labels) for p in profiles],
        "observed_rank": observed,
        "exact_unconditional_mean_rank": str(exact_mean_rank),
        "methods": methods,
        "replicated_alignment_departure": all(x["full_coverage"]["eye_inclusive_p"] <= .05
                                              for x in methods.values()),
        "controls": controls,
        "tiny": tiny_profile(),
        "generated_rank_banks": manifest,
    }
    path = RESULTS / "profiles.json"
    path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {path}. Replicated alignment departure: {out['replicated_alignment_departure']}.",
          flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=(*SOURCES, "report"))
    args = parser.parse_args()
    if args.stage in SOURCES:
        simulate(args.stage)
    else:
        report()
