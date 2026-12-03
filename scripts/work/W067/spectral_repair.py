"""Blindly test the balanced radius-two expansion of the spectral menu."""

import argparse
import itertools
from collections import Counter
from time import perf_counter

import numpy as np
from scipy.linalg import null_space

import ambiguity
import experiment as base
import followup
import spectral


DATASET = "repair"
MODES = ("baseline", "repaired")


def generate():
    audit = base.load_json(base.RESULTS / "seed_audit.json")
    old_seeds = set(itertools.chain.from_iterable(
        seeds for cohort in audit["seeds_by_role"].values() for seeds in cohort.values()
    ))
    new_seeds = {38000 + offset + i for offset in (4900100, 4900200, 4900300, 4900400) for i in range(8)}
    new_seeds |= {6750000} | {offset + i for offset in (6750100, 6750200) for i in range(8)}
    assert len(new_seeds) == 49 and not new_seeds & old_seeds
    followup.fresh_generate(DATASET, "r", 38000, 6750000, 6750100, 6750200)


def select():
    started, wall = base.utc(), perf_counter()
    path = base.GENERATED / "repair_training.json"
    training = base.load_json(path)
    assert len(training) == 16
    assert all(tuple(map(len, bodies)) == base.LENGTHS[:6] for bodies in training.values())
    basis = null_space(np.ones((1, spectral.N)))
    rows = {}
    for packet, bodies in training.items():
        picks = {mode: None for mode in MODES}
        attempts = []
        for phase in range(3):
            receipt, bank = spectral.phase_menu(bodies, phase, int(packet[1:]), basis)
            raw = [(loss, tuple(map(int, key))) for key, loss in bank]
            _, center = min(raw)
            nearby = ambiguity.radius_two(center, base.SIZES)
            windows = ambiguity.triplet_labels(bodies, phase)
            before = {chart for _, chart in raw if ambiguity.recurrence(windows, chart)}
            after = before | {chart for chart in nearby if ambiguity.recurrence(windows, chart)}
            assert len(before) == receipt["verified_candidates"]
            for chart in after:
                assert base.valid(base.split_score(bodies, phase, chart))
                assert ambiguity.prefix_identity(windows, chart)
            attempts.append({
                "phase": phase, "raw_candidates": len(raw), "nearby_candidates": len(nearby),
                "union_size": len({chart for _, chart in raw} | nearby),
                "baseline_legal": len(before), "repaired_legal": len(after),
            })
            for mode, choices in zip(MODES, (before, after)):
                if picks[mode] is None and choices:
                    picks[mode] = {"phase": phase, "chart": min(choices)}
        rows[packet] = {**picks, "attempts": attempts}
    out = base.RESULTS / "repair_selection.json"
    base.save_json(out, {
        "started_utc": started, "sealed_utc": base.utc(), "wall_seconds": perf_counter() - wall,
        "training_sha256": base.digest(path), "prediction": base.PREDICTION,
        "packets": rows,
    })
    base.save_json(base.RESULTS / "repair_seal.json",
                   {"selection_sha256": base.digest(out), "sealed_utc": base.utc()})
    print(f"Sealed {len(rows)} paired baseline and repair decisions", flush=True)


def grade():
    path = base.RESULTS / "repair_selection.json"
    seal = base.load_json(base.RESULTS / "repair_seal.json")
    assert seal["selection_sha256"] == base.digest(path)
    selected = base.load_json(path)
    assert selected["prediction"] == base.PREDICTION
    raw = {}
    for name, metadata in base.load_json(base.RESULTS / "repair_inputs.json")["fingerprints"].items():
        p = base.GENERATED / f"repair_{name}.json"
        assert base.digest(p) == metadata["sha256"]
        raw[name] = base.load_json(p)
    assert selected["training_sha256"] == base.digest(base.GENERATED / "repair_training.json")
    counts = {mode: Counter() for mode in MODES}
    rows, pairs = {}, {}
    for packet, receipt in selected["packets"].items():
        truth = raw["answers"][packet]
        arm, true_chart, true_phase = truth["arm"], truth["chart"], truth["phase"]
        training, heldout = raw["training"][packet], raw["holdout"][packet]
        assert tuple(map(len, training + heldout)) == base.LENGTHS
        followup.assert_no_double(training + heldout)
        assert [[true_chart[label] for label in body] for body in training + heldout] == truth["classes"]
        reset = raw["reset"].get(packet)
        if reset:
            followup.assert_no_double(reset["holdout"])
            oracle = base.split_score(heldout, true_phase, true_chart)
            assert base.valid(oracle)
            assert base.split_score(reset["holdout"], true_phase, reset["chart"]) == oracle
        row = {"arm": arm, "pair": truth["pair"], "true_phase": true_phase}
        pairs.setdefault(truth["pair"], {})[arm] = truth
        for mode, counter in counts.items():
            candidate = receipt[mode]
            row[mode] = None
            if candidate is None:
                continue
            phase, chart = candidate["phase"], candidate["chart"]
            assert base.valid(base.split_score(training, phase, chart))
            fit = base.split_score(heldout, phase, chart)
            assert base.valid(fit) == ambiguity.prefix_identity(ambiguity.triplet_labels(heldout, phase), chart)
            counter[f"{arm}_candidate"] += 1
            counter[f"{arm}_pass"] += base.passes(fit)
            result = {
                "phase": phase, "holdout": fit, "pass": base.passes(fit),
                "true_chart": tuple(chart) == base.canonical(true_chart),
            }
            if reset:
                check = base.split_score(reset["holdout"], phase, chart)
                result["reset"] = check
                counter["reset_pass"] += base.passes(check)
            row[mode] = result
        rows[packet] = row
    matches = renames = 0
    for two in pairs.values():
        plant, null = two["plant"], two["null"]
        matched, renamed = base.match_patterns(plant["classes"], null["classes"], plant["phase"])
        matches += matched
        renames += renamed
    outcomes = {
        mode: {
            "qualified": result["plant_pass"] >= 7 and max(result["null_pass"], result["reset_pass"]) <= 1,
            "counts": dict(result),
        }
        for mode, result in counts.items()
    }
    base.save_json(base.RESULTS / "repair_grade.json", {
        "graded_utc": base.utc(), "matched_profiles": matches, "renamed_imperfect_triplets": renames,
        "outcomes": outcomes, "packets": rows,
    })
    print(outcomes, flush=True)


if __name__ == "__main__":
    commands = {"generate": generate, "select": select, "grade": grade}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=commands)
    commands[parser.parse_args().command]()
