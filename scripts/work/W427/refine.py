"""Fresh calibration banks to resolve the 4% boundary of the no-double laws."""

import argparse
import json
import math
import time

import numpy as np

from audit import audit_words, rational_scores
from moments import run_moments
from screen import (ENDPOINTS, K, LENGTHS, RESULTS, SCRATCH, band_decision,
                    build_packet, fit_cell, panel_ranks_and_coverage, primary_ranks,
                    primary_words, read_eye, rng_for, sha256, verify_packet, wilson)

DRAWS = 200000
SOURCES = {
    "primary": (4272026120503, primary_words, primary_ranks),
    "independent": (4272026120504, audit_words, panel_ranks_and_coverage),
}


def bank_path(method, law):
    return SCRATCH / f"refine_{method}_{law}.npz"


def simulate(method):
    seed, sampler, ranker = SOURCES[method]
    for stream, law in enumerate(("no_double", "fixed_66"), 1):
        start = time.perf_counter()
        rng = rng_for(seed, stream)
        scores = []
        coverage = []
        trim_coverage = []
        for offset in range(0, DRAWS, 2000):
            packet = build_packet(rng, law, LENGTHS, min(2000, DRAWS - offset), sampler)
            verify_packet(packet, law)
            ranks, complete, trim_complete = ranker(packet)
            scores.append(ranks)
            coverage.append(complete)
            trim_coverage.append(trim_complete)
            if offset == 0:
                for i in range(8):
                    word = tuple(tuple(words[i]) for words in packet)
                    expected = rational_scores(word, K)
                    _, _, lcm = (sum(LENGTHS), sum(LENGTHS) - len(LENGTHS), math.lcm(*LENGTHS))
                    terms = (sum(LENGTHS), sum(LENGTHS) - len(LENGTHS), sum(LENGTHS))
                    scale = (terms[0], terms[1], lcm)
                    assert tuple((r + n) * d / K for r, n, d in zip(expected, terms, scale)) == tuple(ranks[i])
        np.savez_compressed(bank_path(method, law), ranks=np.concatenate(scores),
                            complete=np.concatenate(coverage), trim_complete=np.concatenate(trim_coverage))
        print(f"{method} {law}: {DRAWS:,} packets, {sum(x.sum() for x in coverage):,} complete, "
              f"{time.perf_counter() - start:.3f}s", flush=True)


def report():
    run_moments()
    exact = json.loads((RESULTS / "moments.json").read_text(encoding="utf-8"))["finite_moments"]
    primary = json.loads((RESULTS / "calibration.json").read_text(encoding="utf-8"))
    observed = np.asarray(primary["eye"]["ranks"])
    replay = primary_ranks(tuple(w[None, :] for w in read_eye()))[0][0]
    np.testing.assert_array_equal(observed, replay)
    rows = {}
    manifest = {}
    for method in SOURCES:
        rows[method] = {}
        for law in ("no_double", "fixed_66"):
            path = bank_path(method, law)
            manifest[path.name] = {"bytes": path.stat().st_size, "sha256": sha256(path)}
            with np.load(path, allow_pickle=False) as receipt:
                ranks, complete = receipt["ranks"], receipt["complete"]
            p = exact[law]["coverage_probability"]
            coverage_z = (complete.mean() - p) / math.sqrt(p * (1 - p) / len(complete))
            assert abs(coverage_z) < 6
            rows[method][law] = {"coverage_z": coverage_z}
            for subset, selection in (("unconditional", ranks), ("full_coverage", ranks[complete])):
                cell = fit_cell(selection, observed)
                for endpoint, result in cell["cells"].items():
                    ci = wilson(result["tabular_hits"], len(selection), 1 - 0.05 / 12)
                    result["simultaneous_wilson"] = ci
                    result["band"] = band_decision(ci)
                    exact_mean = exact[law][subset][endpoint]["mean"]
                    z = (result["null_mean"] - exact_mean) * math.sqrt(len(selection)) / result["null_sd"]
                    assert abs(z) < 6
                    result["exact_mean_z"] = z
                rows[method][law][subset] = cell

    # Check the corresponding 20,000-packet means as well, including the IID law.
    first_look = {}
    for key in ("primary", "independent"):
        first_look[key] = {}
        for law, values in primary[key]["laws"].items():
            first_look[key][law] = {}
            n = values["unconditional"]["draws"]
            p = exact[law]["coverage_probability"]
            coverage_z = (values["complete_coverage_count"] / n - p) / math.sqrt(p * (1 - p) / n)
            assert abs(coverage_z) < 6
            first_look[key][law]["coverage_z"] = coverage_z
            for subset in ("unconditional", "full_coverage"):
                cell = values[subset]
                deviations = {}
                for endpoint, result in cell["cells"].items():
                    expected = exact[law][subset][endpoint]["mean"]
                    z = (result["null_mean"] - expected) * math.sqrt(cell["draws"]) / result["null_sd"]
                    assert abs(z) < 6
                    deviations[endpoint] = z
                first_look[key][law][subset] = deviations

    agreement = {}
    for law in ("no_double", "fixed_66"):
        for subset in ("unconditional", "full_coverage"):
            one, two = [method[law][subset]["cells"] for method in rows.values()]
            for endpoint in ENDPOINTS:
                a, b = [bank[endpoint]["band"] for bank in (one, two)]
                key = "/".join((law, subset, endpoint))
                agreement[key] = a if a == b else "unresolved"

    path = RESULTS / "refinement.json"
    path.write_text(json.dumps({"seeds": {key: value[0] for key, value in SOURCES.items()},
                               "fresh_banks": rows, "prior_banks_vs_exact": first_look,
                               "band_agreement": agreement, "generated_rank_banks": manifest},
                              indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {path}. {agreement}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=(*SOURCES, "report"))
    args = parser.parse_args()
    if args.stage in SOURCES:
        simulate(args.stage)
    else:
        report()
