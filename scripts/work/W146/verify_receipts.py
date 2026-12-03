"""Recount decisions from W146's compact records and sealed synthetic aggregates."""

import hashlib
import itertools
import json
from fractions import Fraction
from pathlib import Path

import numpy as np

import frequency as main
import power_grid as grid


RESULTS = Path("results/work/W146")
GENERATED = Path("generated/work_W146")


def read(name):
    return json.loads((RESULTS / name).read_text())


def file_matches(path, record):
    data = path.read_bytes()
    assert len(data) == record["bytes"]
    assert hashlib.sha256(data).hexdigest() == record["sha256"]
    return len(data)


def adjusted_exact(tails):
    adjusted = [Fraction(0)] * len(tails)
    running = Fraction(0)
    for position, i in enumerate(sorted(range(len(tails)), key=tails.__getitem__)):
        running = min(Fraction(1), max(running, (len(tails) - position) * tails[i]))
        adjusted[i] = running
    return adjusted


def pass_row(tails, corrected, replicated, saved):
    independently_adjusted = adjusted_exact([Fraction(round(1000 * p), 1000) for p in tails])
    assert np.allclose(list(map(float, independently_adjusted)), corrected, rtol=0, atol=1e-14)
    flags = [float(p) <= .05 and bool(r) for p, r in zip(independently_adjusted, replicated, strict=True)]
    assert np.array_equal(flags, saved)
    return flags


def check_primary():
    shapes = {}
    primary = read("primary.json")
    total_bytes = file_matches(GENERATED / "primary_nulls.npz", primary["null_cache"])
    rates = {}
    for arm in ("sparse", "between", "within"):
        attempts = read(f"power_{arm}.json")["cases"]
        outcomes = []
        for record in attempts:
            full = tuple((1 + h) / 1000 for h in record["tail_hits"])
            assert full == tuple(record["p"])
            replication = [all(a > b for a, b in zip(row[1:], medians[1:], strict=True))
                           for row, medians in zip(record["stats"], record["null_medians"], strict=True)]
            assert replication == record["both_splits_above"]
            outcomes.append(pass_row(full, record["holm"], replication, record["survives"]))
        shapes[arm] = len(attempts)
        rates[arm] = np.asarray(outcomes).sum(axis=0).tolist()
    exact_local = read("exact_pair_pools.json")["pairs"]
    local = adjusted_exact([Fraction(1 + r["tail_hits"], 10000) for r in exact_local])
    assert np.allclose(list(map(float, local)), [r["holm"] for r in exact_local], atol=1e-14, rtol=0)
    return shapes, rates, total_bytes


def check_grid():
    total_bytes = 0
    checks = 0
    finished = []
    incomplete = []
    for shard in (0, 1):
        for row in read(f"power_grid_{shard}.json")["cells"]:
            cell = row["cell"]
            cache = GENERATED / f"power_grid_{cell}.npz"
            total_bytes += file_matches(cache, row["cache"])
            (finished if row["status"] == "complete" else incomplete).append(cell)
            with np.load(cache) as data:
                for family in data.files:
                    matrix = data[family]
                    assert row[family]["completed"] == len(matrix)
                    if len(matrix) == 0:
                        continue
                    recomputed = [pass_row(*record) for record in matrix]
                    checks += int(np.asarray(recomputed).size)
                    metrics = row[family]["methods"]
                    assert sum(any(result) for result in recomputed) == row[family]["any_pass"]
                    assert [int(t) for t in np.sum(recomputed, axis=0)] == [value["power"] for value in metrics.values()]
    return finished, incomplete, checks, total_bytes


def check_dependence():
    stages = []
    checks = 0
    total_bytes = 0
    for shard in (0, 1):
        for row in read(f"dependence_{shard}.json")["cells"]:
            stage = row["stage"]
            stages.append(stage)
            path = GENERATED / f"dependence_{stage}.npz"
            total_bytes += file_matches(path, row["cache"])
            with np.load(path) as arrays:
                expected = (arrays["holm"] <= .05) & arrays["split_above"]
                assert np.array_equal(expected, arrays["passes"])
                assert expected.sum(axis=0).tolist() == row["passes"]
                assert abs(float(arrays["exposure"].mean()) - row["mean_exposure"]) < 1e-15
                checks += int(expected.size)
    return stages, checks, total_bytes



def float_pearson(first, second):
    combined = first + second
    size_a = first.sum(axis=-1, keepdims=True)
    total = combined.sum(axis=-1, keepdims=True)
    ratio = size_a / total
    expectation_a = combined * ratio
    expectation_b = combined * (1 - ratio)
    return (((first - expectation_a) ** 2 / np.where(expectation_a > 0, expectation_a, 1))
            + ((second - expectation_b) ** 2 / np.where(expectation_b > 0, expectation_b, 1))).sum(axis=-1)


def independent_tables(packet, midpoint):
    a_tables = []
    b_tables = []
    for words in packet:
        n, size = words.shape
        a = np.zeros((n, main.K), dtype=np.int64)
        left = words[:, :size // 2] if midpoint else words
        np.add.at(a, (np.arange(n)[:, None], left), 1)
        a_tables.append(a)
        if midpoint:
            b = np.zeros_like(a)
            np.add.at(b, (np.arange(n)[:, None], words[:, size // 2:]), 1)
            b_tables.append(b)
    return np.stack(a_tables, axis=1), np.stack(b_tables, axis=1) if midpoint else None


def independent_contrasts(packet, midpoint):
    lhs, rhs = independent_tables(packet, midpoint)
    result = []
    even = list(itertools.combinations((1, 3, 5, 7), 2))
    odd = list(itertools.combinations((0, 2, 4, 6, 8), 2))
    choices = ([a + b for a, b in itertools.product(odd, even)], odd, even)
    if midpoint:
        midpoint_pairs = float_pearson(lhs, rhs)
        sums = []
    for group, menu in zip(main.GROUPS, choices, strict=True):
        membership = np.asarray([[i in selection for i in group] for selection in menu], dtype=float)
        if midpoint:
            left, right = lhs[:, group], rhs[:, group]
            target = ((left + right).sum(axis=1))[:, None, :]
            first = (membership @ (left - right)) + right.sum(axis=1)[:, None, :]
            sums.append(midpoint_pairs[:, group].sum(axis=1))
        else:
            body_counts = lhs[:, group]
            target = body_counts.sum(axis=1)[:, None, :]
            first = membership @ body_counts
        result.append(float_pearson(first, target - first).max(axis=1))
    output = np.stack(result, axis=1)
    if midpoint:
        return np.stack([np.stack(sums, axis=1), output], axis=1)
    return output[:, None, :]


def replay_target_cells():
    predecessors, suffixes = main.read_csv()
    sizes = tuple(map(len, suffixes))
    checks = 0
    scopes = []
    for cell, arm in ((1, "between"), (7, "within"), (13, "independent")):
        path = GENERATED / f"power_grid_{cell}.npz"
        if not path.exists():
            continue
        midpoint = arm != "between"
        with np.load(path) as arrays:
            stored = arrays["within" if midpoint else "between"]
            for case, actual_receipt in enumerate(stored[:8]):
                rng = main.rng_for(200 + cell, case)
                sample = (grid.independent_banks(sizes, predecessors, .30, rng) if arm == "independent"
                          else main.plant_packet(arm, sizes, predecessors, rng, .30))
                observed = tuple(w[None, :] for w in sample)
                if midpoint:
                    control, _ = main.permutation_packet(
                        sample, predecessors, 999, main.rng_for(400 + cell, case))
                else:
                    counts = independent_tables(observed, False)[0]
                    pooled = counts[0].sum(axis=0)
                    probabilities = (pooled + 0.5) / (pooled.sum() + main.K / 2)
                    control = main.emission_packet(
                        (probabilities,) * 9, sizes, predecessors, 999, main.rng_for(300 + cell, case))
                obs = independent_contrasts(observed, midpoint)[0]
                simulated = independent_contrasts(control, midpoint)
                for i, row in enumerate(obs):
                    tie = 1e-10 * max(1, abs(row[0]))
                    tail = (1 + sum(float(s) >= row[0] - tie for s in simulated[:, i, 0])) / 1000
                    median_above = all(row[side] > np.median(simulated[:, i, side]) for side in (1, 2))
                    assert tail == actual_receipt[0, i + 1]
                    assert median_above == actual_receipt[2, i + 1]
                checks += simulated.size
            scopes.append([cell, min(8, len(stored))])
    return {"target_cases": scopes, "reference_score_entries_replayed": checks}


def closeout():
    shapes, rates, primary_bytes = check_primary()
    finished, incomplete, grid_checks, grid_bytes = check_grid()
    stages, dependence_checks, dependence_bytes = check_dependence()
    report = {
        "primary_plant_counts": shapes,
        "primary_passing_counts": rates,
        "grid_finished": sorted(finished),
        "grid_incomplete": sorted(incomplete),
        "grid_endpoint_decisions_checked": grid_checks,
        "dependence_stages_checked": sorted(stages),
        "dependence_endpoint_decisions_checked": dependence_checks,
        "independent_target_replay": replay_target_cells(),
        "verified_cache_bytes": primary_bytes + grid_bytes + dependence_bytes,
    }
    destination = RESULTS / "verification.json"
    destination.write_text(json.dumps(report, indent=2) + "\n")
    files = [p for p in RESULTS.iterdir() if p.is_file()]
    assert all(p.stat().st_size < 1024 ** 2 for p in files)
    assert sum(p.stat().st_size for p in files) < 5 * 1024 ** 2
    print(json.dumps({**report, "results_files": len(files), "result_bytes": sum(p.stat().st_size for p in files)}))


if __name__ == "__main__":
    closeout()
