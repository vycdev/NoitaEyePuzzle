"""Replicate the frozen candidate menu with two sealed training rankings."""

import argparse
from collections import Counter
from pathlib import Path
from time import perf_counter

import numpy as np
from scipy.linalg import null_space

import experiment as base
import spectral


CHOICES = ("lexicographic", "lowest_gram_loss")


def select():
    started, wall = base.utc(), perf_counter()
    path = base.GENERATED / "likelihood_training.json"
    training = base.load_json(path)
    assert len(training) == 16
    assert all(tuple(map(len, bodies)) == base.LENGTHS[:6] for bodies in training.values())
    basis = null_space(np.ones((1, spectral.N)))
    rows = {}
    for packet, bodies in training.items():
        decision = {choice: None for choice in CHOICES}
        menu = []
        for phase in range(3):
            receipt, bank = spectral.phase_menu(bodies, phase, int(packet[1:]), basis)
            menu.append(receipt)
            first = receipt["best_verified_chart"]
            if first is None or decision["lexicographic"] is not None:
                continue
            legal = [
                (loss, [int(c) for c in key]) for key, loss in bank
                if base.valid(base.split_score(bodies, phase, [int(c) for c in key]))
            ]
            assert tuple(min(chart for _, chart in legal)) == first
            _, minimum = min(legal)
            decision["lexicographic"] = {"phase": phase, "chart": first}
            decision["lowest_gram_loss"] = {"phase": phase, "chart": minimum}
        rows[packet] = {**decision, "menu": menu}
    sealed = base.RESULTS / "spectral_replicate_selection.json"
    base.save_json(sealed, {
        "started_utc": started, "sealed_utc": base.utc(), "wall_seconds": perf_counter() - wall,
        "opened_input": "likelihood_training.json", "training_sha256": base.digest(path),
        "spectral_source_sha256": base.digest(Path(spectral.__file__)),
        "prediction": base.PREDICTION, "packets": rows,
    })
    base.save_json(base.RESULTS / "spectral_replicate_seal.json",
                   {"selection_sha256": base.digest(sealed), "sealed_utc": base.utc()})
    print(f"Sealed both spectral decisions for {len(rows)} replication packets", flush=True)


def grade():
    selected = base.RESULTS / "spectral_replicate_selection.json"
    seal = base.load_json(base.RESULTS / "spectral_replicate_seal.json")
    assert seal["selection_sha256"] == base.digest(selected)
    selection = base.load_json(selected)
    assert selection["prediction"] == base.PREDICTION
    data = {}
    for name, metadata in base.load_json(base.RESULTS / "likelihood_inputs.json")["fingerprints"].items():
        path = base.GENERATED / f"likelihood_{name}.json"
        assert base.digest(path) == metadata["sha256"]
        data[name] = base.load_json(path)
    assert selection["training_sha256"] == base.digest(base.GENERATED / "likelihood_training.json")
    counts = {choice: Counter() for choice in CHOICES}
    results = {}
    for packet, predicted in selection["packets"].items():
        answer = data["answers"][packet]
        arm, true_chart = answer["arm"], answer["chart"]
        row = {"arm": arm, "pair": answer["pair"], "true_phase": answer["phase"]}
        for choice in CHOICES:
            candidate = predicted[choice]
            row[choice] = None
            if candidate is None:
                continue
            phase, chart = candidate["phase"], candidate["chart"]
            assert base.valid(base.split_score(data["training"][packet], phase, chart))
            fit = base.split_score(data["holdout"][packet], phase, chart)
            counts[choice][f"{arm}_candidate"] += 1
            counts[choice][f"{arm}_pass"] += base.passes(fit)
            result = {
                "holdout": fit, "pass": base.passes(fit), "phase": phase,
                "true_partition": tuple(chart) == base.canonical(true_chart),
            }
            if packet in data["reset"]:
                reset = base.split_score(data["reset"][packet]["holdout"], phase, chart)
                result["reset"] = reset
                counts[choice]["reset_pass"] += base.passes(reset)
            row[choice] = result
        results[packet] = row
    statuses = {
        choice: {
            "qualified": x["plant_pass"] >= 7 and max(x["null_pass"], x["reset_pass"]) <= 1,
            "counts": dict(x),
        }
        for choice, x in counts.items()
    }
    base.save_json(base.RESULTS / "spectral_replicate_grade.json",
                   {"graded_utc": base.utc(), "choices": statuses, "packets": results})
    print(statuses, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("select", "grade"))
    {"select": select, "grade": grade}[parser.parse_args().command]()
