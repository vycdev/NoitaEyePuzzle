"""Profile randomization with shared names within the two published triples."""

import argparse
import itertools
import json
import math
import time
from fractions import Fraction

import numpy as np

from opening import PREFIX
from profiles import Profile, control_packet, expected_rank, fisher_yates
from screen import DOSES, K, NAMES, RESULTS, SCRATCH, holm, read_eye, rng_for, sha256, wilson

TRIPLES = ((0, 1, 2), (3,), (4,), (5,), (6, 7, 8))
SINGLES = tuple((i,) for i in range(len(NAMES)))
GROUPINGS = {"independent_panels": SINGLES, "triple_held": TRIPLES}
SOURCES = {"primary": 4272026120509, "independent": 4272026120510}
DRAWS = 100000


def group_data(packet, grouping, k=K, prefix=PREFIX, protected=None):
    counts = np.stack([np.bincount(w, minlength=k) for w in packet])
    groups = []
    for group in grouping:
        masks = [slice(0, prefix) if protected is None else protected[i] for i in group]
        anchors = np.unique(np.concatenate([packet[i][mask] for i, mask in zip(group, masks)]))
        free = np.setdiff1d(np.arange(k), anchors)
        groups.append((group, free))
    return counts, groups


def simulate_ranks(rng, packet, counts, groups, draws, method, deletion=False, check=0, protected=None):
    renamed = np.broadcast_to(counts, (draws, *counts.shape)).copy()
    k = counts.shape[1]
    for group, labels in groups:
        size = len(labels)
        if method == "primary":
            index = np.broadcast_to(np.arange(size), (draws, size))
            order = rng.permuted(index, axis=1)
        else:
            order = fisher_yates(rng, size, draws)
        for i in group:
            renamed[:, i, labels] = counts[i, labels][order]
        for j in range(check):
            relabel = np.arange(k)
            relabel[labels[order[j]]] = labels
            assert np.array_equal(np.sort(relabel), np.arange(k))
            for i in group:
                word = packet[i]
                replay = relabel[word]
                mask = slice(0, PREFIX) if protected is None else protected[i]
                assert np.array_equal(word[mask], replay[mask])
                assert np.all(replay[:-1] != replay[1:])
                np.testing.assert_array_equal(np.bincount(replay, minlength=k), renamed[j, i])
    pooled = renamed.sum(axis=1)
    complete = np.all(pooled > 0, axis=1)
    full_rank = (pooled ** 2).sum(axis=1)
    if not deletion:
        return full_rank[:, None], complete
    deleted = pooled[:, None, :] - renamed
    return np.column_stack((full_rank, (deleted ** 2).sum(axis=2))), complete


def bank_path(method, label):
    return SCRATCH / f"triples_{method}_{label}.npz"


def simulate(method):
    packet = read_eye()
    for stream, (label, grouping) in enumerate(GROUPINGS.items()):
        start = time.perf_counter()
        rng = rng_for(SOURCES[method], stream)
        counts, groups = group_data(packet, grouping)
        batches = []
        for offset in range(0, DRAWS, 2000):
            batches.append(simulate_ranks(rng, packet, counts, groups, 2000, method,
                                           label == "independent_panels", 64 if offset == 0 else 0))
        ranks, complete = map(np.concatenate, zip(*batches))
        np.savez_compressed(bank_path(method, label), ranks=ranks, complete=complete)
        print(f"{method} {label}: {DRAWS:,} packets, {complete.sum():,} complete, "
              f"{time.perf_counter() - start:.3f}s", flush=True)


def control_ref(rng, packet):
    counts, groups = group_data(packet, TRIPLES)
    draws = 499
    cap = 4 * draws
    total_proposed = 0
    completed = 0
    scores = []
    while completed < draws and total_proposed < cap:
        n = min(cap - total_proposed, max(32, 2 * (draws - completed)))
        ranks, complete = simulate_ranks(rng, packet, counts, groups, n, "primary")
        selected = ranks[complete, 0][:draws - completed]
        scores.extend(selected)
        completed += len(selected)
        total_proposed += n
    return (np.asarray(scores) if completed == draws else None), total_proposed


def control(packet):
    results = {}
    for stream, label, delta in ((1000, "uniform", None), (2000, "shift_15", DOSES["shift_15"])):
        cases = []
        for i in range(256):
            rng = rng_for(SOURCES["primary"], stream + i)
            plant, observed = control_packet(rng, packet, delta)
            ranks, proposed = control_ref(rng, plant)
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


def profile_means(counts, groups):
    means = []
    for members, free in groups:
        c = counts[list(members)].sum(axis=0)
        aggregate = [Fraction(int(x)) for x in c]
        fill = sum(aggregate[j] for j in free) / len(free) if len(free) else Fraction()
        for j in free:
            aggregate[j] = fill
        means.append(aggregate)
    return means


def pair_pieces(packet):
    counts, groups = group_data(packet, SINGLES)
    means = profile_means(counts, groups)
    denom = sum(map(len, packet))
    rows = []
    within = Fraction()
    across = Fraction()
    for i, j in itertools.combinations(range(len(packet)), 2):
        baseline = sum(x * y for x, y in zip(means[i], means[j]))
        actual = int(counts[i] @ counts[j])
        residual = Fraction(2 * K, denom) * (actual - baseline)
        same_triple = any(i in group and j in group for group in TRIPLES)
        if same_triple:
            within += residual
        else:
            across += residual
        rows.append({"pair": [NAMES[i], NAMES[j]], "within_triple": same_triple, "actual_dot": actual,
                     "exact_expected_dot": str(baseline), "pearson_contribution": float(residual)})
    return {"within": float(within), "between_groups": float(across),
            "total": float(within + across), "pairs": rows}


def compare(ranks, n, observed):
    hits = int((ranks >= observed).sum())
    return {
        "draws": len(ranks),
        "eye_hits": hits,
        "eye_inclusive_p": (1 + hits) / (1 + len(ranks)),
        "eye_hit_wilson_95": wilson(hits, len(ranks)),
        "eye_score": int(observed) * K / n - n,
        "null_mean_score": float(ranks.mean()) * K / n - n,
    }


def report():
    packet = read_eye()
    counts, _ = group_data(packet, SINGLES)
    pooled = counts.sum(axis=0)
    deleted = pooled[None, :] - counts
    observed = np.r_[pooled @ pooled, (deleted ** 2).sum(axis=1)]
    n = [len(w) for w in packet]
    lengths = [sum(n)] + [sum(n) - x for x in n]
    methods = {}
    manifest = {}
    for method in SOURCES:
        results = {}
        for label, grouping in GROUPINGS.items():
            count_rows, groups = group_data(packet, grouping)
            # Group square sums are invariant under joint renaming.
            info = [Profile(np.empty(0), free, count_rows[list(members)].sum(axis=0))
                    for members, free in groups]
            exact_rank = expected_rank(info, K)
            path = bank_path(method, label)
            with np.load(path, allow_pickle=False) as receipt:
                ranks, complete = receipt["ranks"], receipt["complete"]
            z = (ranks[:, 0].mean() - float(exact_rank)) * len(ranks) ** .5 / ranks[:, 0].std(ddof=1)
            assert abs(z) < 6
            result = {
                "unconditional_draws": len(ranks),
                "exact_grouped_mean_rank": str(exact_rank),
                "exact_mean_z": z,
                "anchored_labels_per_group": [K - len(free) for _, free in groups],
                "full": compare(ranks[complete, 0], lengths[0], observed[0]),
            }
            if label == "independent_panels":
                result["leave_one_out"] = {
                    name: compare(ranks[complete, i], lengths[i], observed[i])
                    for i, name in enumerate(NAMES, 1)
                }
                result["largest_deletion_p"] = max(x["eye_inclusive_p"] for x in result["leave_one_out"].values())
            results[label] = result
            manifest[path.name] = {"bytes": path.stat().st_size, "sha256": sha256(path)}
        adjusted = holm(np.array([row["full"]["eye_inclusive_p"] for row in results.values()]))
        for row, p in zip(results.values(), adjusted):
            row["full"]["holm_p"] = float(p)
        methods[method] = results
    aligned = pair_pieces(packet)
    exact_total = Fraction(methods["primary"]["independent_panels"]["exact_grouped_mean_rank"])
    assert math.isclose(aligned["total"], (observed[0] - exact_total) * K / sum(n), abs_tol=1e-10)
    controls = control(packet)
    out = {
        "seeds": SOURCES,
        "groups": [[NAMES[i] for i in group] for group in TRIPLES],
        "methods": methods,
        "pair_pieces": aligned,
        "deletion_robust": all(x["independent_panels"]["largest_deletion_p"] <= .05 for x in methods.values()),
        "grouped_departure": all(x["triple_held"]["full"]["holm_p"] <= .05 for x in methods.values()),
        "controls": controls,
        "generated_rank_banks": manifest,
    }
    path = RESULTS / "triples.json"
    path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {path}. Grouped departure: {out['grouped_departure']}; "
          f"deletion robust: {out['deletion_robust']}.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=(*SOURCES, "report"))
    args = parser.parse_args()
    if args.stage in SOURCES:
        simulate(args.stage)
    else:
        report()
