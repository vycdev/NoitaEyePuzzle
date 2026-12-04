"""Measure primary-null mobility and repeat the screen under a bigram null."""

import json
import random
from fractions import Fraction
from pathlib import Path
from time import perf_counter

import entry_alias
import replay
import run
import screen
import shuffle_models

SEED = 202612042433


def compact_score(scored):
    return [len(screen.panel_pairs(scored[arm][0])) for arm in run.ARMS]


def tails(scored_eye, draws, key):
    maxima = [max(row[key][1:]) - row[key][0] for row in draws]
    result = {}
    for arm in run.ARMS[1:]:
        delta = scored_eye[arm]["delta"]
        exceed = sum(value >= delta for value in maxima)
        tail = (1 + exceed) / (1 + len(maxima))
        result[arm] = {"exceedances": exceed, "inclusive_tail": tail,
                       "qualifies": (delta > 0 and tail <= .05 and
                                     len(scored_eye[arm]["specific_disjoint_pairs"]) >= 2)}
    return result


def support_table(bodies, runs):
    table = []
    for panel, body, panel_runs in zip(run.PANELS, bodies, runs):
        for start, stop in panel_runs:
            observed = body[start:stop]
            endpoint = shuffle_models.endpoint_support(observed)
            bigram = shuffle_models.euler_support(observed)
            assert endpoint >= bigram >= 1
            table.append({"panel": panel, "run": [start, stop],
                          "endpoint_support": endpoint, "bigram_support": bigram})
    return table


def summarize_shuffle(draws, support, support_key):
    run_identity_rates = []
    for index, row in enumerate(support):
        moves = [trial["moved"][index] for trial in draws]
        run_identity_rates.append({
            "panel": row["panel"], "run": row["run"], "support": row[support_key],
            "identities": moves.count(0), "moved_cell_sum": sum(moves),
            "expected_identity_probability": float(Fraction(1, row[support_key])),
        })
    variable = [row for row in run_identity_rates if row["support"] > 1]
    expected_identity = sum(row["expected_identity_probability"] for row in run_identity_rates)
    proposals = [count for trial in draws for count in trial["proposals"]]
    return {
        "trials": len(draws), "runs": len(support), "variable_runs": len(variable),
        "variable_run_trigrams": sum(row["run"][1] - row["run"][0] for row in variable),
        "variable_run_identity_count": sum(row["identities"] for row in variable),
        "variable_run_draws": len(variable) * len(draws),
        "all_run_identity_count": sum(row["identities"] for row in run_identity_rates),
        "all_run_draws": len(support) * len(draws),
        "packet_identities": sum(not any(trial["moved"]) for trial in draws),
        "expected_mean_identity_runs": expected_identity,
        "max_proposals": max(proposals, default=0), "sum_proposals": sum(proposals),
        "mean_moved_cells": sum(sum(row["moved"]) for row in draws) / max(1, len(draws)),
        "by_run": run_identity_rates,
    }


def scan_null(bodies, runs, starts, mode, primary_nulls):
    rng = random.Random(run.SEED if mode == "endpoint" else SEED)
    draws = []
    cap = None
    for replicate in range(run.REPLICATES):
        try:
            if mode == "endpoint":
                shuffled, diagnostics = run.shuffle_runs(bodies, runs, rng)
            else:
                shuffled, diagnostics = shuffle_models.shuffle_euler(bodies, runs, rng)
        except run.ShuffleCap as error:
            cap = str(error)
            break
        run.check_shuffle(bodies, shuffled, runs)
        tapes = ["".join(body) for body in shuffled]
        score = {arm: replay.scan(tapes, starts, run.WIDTH, arm) for arm in run.ARMS}
        if mode == "endpoint":
            original = primary_nulls[replicate]
            assert diagnostics == list(map(tuple, original["shuffle"]))
            assert run.serialize(score) == original["scores"]
        else:
            assert all(score[arm] == screen.scan(tapes, starts, run.WIDTH, arm) for arm in run.ARMS)
        filtered, aliases = entry_alias.partition(tapes, score, run.WIDTH)
        proposals, moved = zip(*diagnostics)
        draws.append({"unfiltered": compact_score(score), "alias_free": compact_score(filtered),
                      "aliases": [len(aliases[arm]) for arm in run.ARMS],
                      "proposals": proposals, "moved": moved})
    return draws, cap


def main():
    start = perf_counter()
    primary = json.loads((run.OUTPUT / "primary.json").read_text())
    assert primary["null_cap"] is None
    protocol = run.REPORT.read_bytes().split(b"### Follow-up A", 1)[1]
    protocol = protocol.split(b"\n## Results", 1)[0].split(b"\n### Follow-up B", 1)[0].rstrip()
    files = ("screen.py", "replay.py", "run.py", "entry_alias.py", "shuffle_models.py", "sensitivity.py")
    hashes = {name: run.digest(Path(__file__).with_name(name)) for name in files}
    counts = shuffle_models.finite_checks()
    alias_checks = entry_alias.finite_checks()
    bodies, _, runs, inputs = run.load()
    assert primary["input_sha256"] == inputs
    starts = run.starts_of(runs, run.WIDTH)
    support = support_table(bodies, runs)
    eye = run.score(bodies, starts, run.WIDTH)
    eye_unfiltered = run.serialize(eye)
    assert eye_unfiltered == primary["eye_scores"]
    assert run.literal_receipt(bodies, eye, starts, run.WIDTH) == primary["eye_replay"]
    filtered, aliases = entry_alias.partition(["".join(body) for body in bodies], eye, run.WIDTH)
    eye_filtered = run.serialize(filtered)

    analyses = {}
    for mode, support_key in (("endpoint", "endpoint_support"), ("bigram", "bigram_support")):
        nulls, cap = scan_null(bodies, runs, starts, mode, primary["nulls"])
        analyses[mode] = {
            "cap": cap, "nulls": nulls, "identity": summarize_shuffle(nulls, support, support_key),
        }
        if not cap:
            analyses[mode]["unfiltered_tails"] = tails(eye_unfiltered, nulls, "unfiltered")
            analyses[mode]["alias_free_tails"] = tails(eye_filtered, nulls, "alias_free")
    for arm in run.ARMS[1:]:
        restored = analyses["endpoint"]["unfiltered_tails"][arm]
        assert all(restored[key] == value for key, value in primary["tails"][arm].items())

    result = {"source_sha256": hashes, "protocol_sha256": run.w021.sha256(protocol),
              "input_sha256": inputs, "sampler_finite_checks": counts, "alias_checks": alias_checks,
              "run_support": support, "eye_aliases": aliases, "eye_alias_free": eye_filtered,
              "analyses": analyses, "bigram_seed": SEED, "elapsed_seconds": perf_counter() - start}
    run.save("sensitivity.json", result)
    print(json.dumps({mode: {key: value for key, value in section.items()
                             if key in ("cap", "unfiltered_tails", "alias_free_tails")}
                      for mode, section in analyses.items()}), flush=True)


if __name__ == "__main__":
    main()
