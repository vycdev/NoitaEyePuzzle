"""Synthetic short-panel stress test of occupancy conditioning and cutoff scaling."""

import argparse
import json
import math
import time

import numpy as np

from audit import audit_words
from moments import exact
from screen import (CUTOFFS, DFS, ENDPOINTS, K, LAW_NAMES, LENGTHS, RESULTS, SCRATCH,
                    band_decision, build_packet, panel_ranks_and_coverage, primary_ranks,
                    primary_words, rng_for, scores, sha256, verify_packet, wilson)

SOURCES = {
    "primary": (4272026120516, primary_words, primary_ranks),
    "independent": (4272026120517, audit_words, panel_ranks_and_coverage),
}
PLANS = {2: 150000, 4: 400000}


def sizes(divisor):
    return tuple((n + divisor - 1) // divisor for n in LENGTHS)


def bank_path(method, divisor, law):
    return SCRATCH / f"shorter_{method}_{divisor}_{law}.npz"


def simulate(method):
    seed, sampler, ranker = SOURCES[method]
    for step, (divisor, total) in enumerate(PLANS.items()):
        lengths = sizes(divisor)
        for stream, law in enumerate(LAW_NAMES[:3], 3 * step):
            start = time.perf_counter()
            rng = rng_for(seed, stream)
            banks = []
            for offset in range(0, total, 2000):
                packet = build_packet(rng, law, lengths, 2000, sampler)
                verify_packet(packet, law)
                output = ranker(packet)
                if offset == 0:
                    recount = panel_ranks_and_coverage if ranker is primary_ranks else primary_ranks
                    for a, b in zip(output, recount(tuple(word[:64] for word in packet))):
                        np.testing.assert_array_equal(a[:64], b)
                banks.append(output[:2])
            ranks, complete = map(np.concatenate, zip(*banks))
            np.savez_compressed(bank_path(method, divisor, law), ranks=ranks, complete=complete)
            print(f"{method} 1/{divisor} {law}: {total:,} packets, {complete.sum():,} complete, "
                  f"{time.perf_counter() - start:.3f}s", flush=True)


def validate(method, divisor, law, exact_values):
    path = bank_path(method, divisor, law)
    with np.load(path, allow_pickle=False) as receipt:
        ranks, complete = receipt["ranks"], receipt["complete"]
    scores_seen = scores(ranks, sizes(divisor))
    p = float(exact_values["coverage"])
    samples = len(scores_seen)
    z = (complete.mean() - p) / math.sqrt(p * (1 - p) / samples)
    assert abs(z) < 6
    instruction = {"nominal": CUTOFFS,
                   "unconditional_mean": CUTOFFS * np.array(list(map(float, exact_values["unconditional"]))) / DFS}
    tables = {"complete_draws": int(complete.sum()), "total_draws": samples, "exact_coverage_z": z}
    for subset, selection in (("unconditional", scores_seen), ("full_coverage", scores_seen[complete])):
        n = len(selection)
        expected = np.asarray(list(map(float, exact_values[subset])))
        errors = (selection.mean(axis=0) - expected) * n ** .5 / selection.std(axis=0, ddof=1)
        assert np.max(np.abs(errors)) < 6
        cutoffs = dict(instruction)
        if subset == "full_coverage":
            cutoffs["conditional_mean"] = CUTOFFS * expected / DFS
        cells = {}
        for label, cutoff in cutoffs.items():
            decisions = {}
            for name, count, threshold in zip(ENDPOINTS, (selection > cutoff).sum(axis=0), cutoff):
                interval = wilson(int(count), n, 1 - .05 / 90)
                decisions[name] = {"hits": int(count), "rate": float(count / n),
                                   "cutoff": float(threshold), "simultaneous_wilson_90": interval,
                                   "band": band_decision(interval)}
            cells[label] = decisions
        tables[subset] = {"draws": n, "exact_mean_z": errors.tolist(), "cells": cells}
    return tables, {"bytes": path.stat().st_size, "sha256": sha256(path)}


def report():
    by_size = {}
    manifest = {}
    for divisor in PLANS:
        lengths = sizes(divisor)
        by_law = {}
        for law in LAW_NAMES[:3]:
            exact_values = exact(law, K, lengths)
            methods = {}
            for method in SOURCES:
                methods[method], manifest[bank_path(method, divisor, law).name] = validate(
                    method, divisor, law, exact_values)
            changes = {}
            for endpoint in ENDPOINTS:
                unconditional, complete, scaled = (
                    [method[subset]["cells"][cutoff][endpoint]["band"] for method in methods.values()]
                    for subset, cutoff in (("unconditional", "unconditional_mean"),
                                           ("full_coverage", "unconditional_mean"),
                                           ("full_coverage", "conditional_mean"))
                )
                moved = unconditional == ["inside"] * 2 and complete == ["outside"] * 2
                restored = moved and scaled == ["inside"] * 2
                changes[endpoint] = {"moved_outside": moved, "restored_inside": restored}
            by_law[law] = {"exact_coverage": float(exact_values["coverage"]), "methods": methods, "changes": changes}
        by_size[f"divisor_{divisor}"] = {"lengths": lengths, "laws": by_law}
    path = RESULTS / "shorter_synthetic.json"
    path.write_text(json.dumps({"seeds": {key: value[0] for key, value in SOURCES.items()},
                               "length_sets": by_size, "generated_rank_banks": manifest},
                              indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {path}.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=(*SOURCES, "report"))
    args = parser.parse_args()
    if args.stage in SOURCES:
        simulate(args.stage)
    else:
        report()
