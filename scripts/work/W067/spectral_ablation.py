"""Compare short and long triplet-count evidence on fresh synthetic packets."""

import argparse
from collections import Counter
from pathlib import Path
from time import perf_counter

import numpy as np
from scipy.linalg import null_space

import experiment as base
import followup
import spectral


CELLS = {
    f"{training}_{scales}": (training, intervals)
    for training in (2, 4, 6)
    for scales, intervals in (("triplet", (1,)), ("multiscale", (1, 2, 4, 8, 16)))
}
DATASET = "stress_disjoint"


def select():
    started, wall = base.utc(), perf_counter()
    path = base.GENERATED / f"{DATASET}_training.json"
    training = base.load_json(path)
    assert len(training) == 16
    assert all(tuple(map(len, bodies)) == base.LENGTHS[:6] for bodies in training.values())
    basis = null_space(np.ones((1, spectral.N)))
    cells = {}
    for cell, (length, intervals) in CELLS.items():
        spectral.INTERVALS = intervals
        rows = {}
        for packet, body_list in training.items():
            bodies = body_list[:length]
            row = []
            for phase in range(3):
                summary, bank = spectral.phase_menu(bodies, phase, int(packet[1:]), basis)
                legal = [
                    key for key, _ in bank
                    if base.valid(base.split_score(bodies, phase, [int(c) for c in key]))
                ]
                assert len(legal) == summary["verified_candidates"]
                first = summary["best_verified_chart"]
                assert first == (tuple(map(int, min(legal))) if legal else None)
                row.append({"phase": phase, "unique_candidates": len(bank), "legal": sorted(legal)})
            rows[packet] = row
        cells[cell] = rows
    selection = base.RESULTS / "spectral_ablation_selection.json"
    base.save_json(selection, {
        "started_utc": started, "sealed_utc": base.utc(), "wall_seconds": perf_counter() - wall,
        "training_sha256": base.digest(path), "spectral_source_sha256": base.digest(Path(spectral.__file__)),
        "cells": cells, "prediction": base.PREDICTION,
    })
    base.save_json(base.RESULTS / "spectral_ablation_seal.json",
                   {"selection_sha256": base.digest(selection), "sealed_utc": base.utc()})
    print(f"Sealed {len(cells)} spectral ablation cells", flush=True)


def grade():
    path = base.RESULTS / "spectral_ablation_selection.json"
    seal = base.load_json(base.RESULTS / "spectral_ablation_seal.json")
    assert seal["selection_sha256"] == base.digest(path)
    selection = base.load_json(path)
    assert selection["prediction"] == base.PREDICTION
    data = {}
    for name, metadata in base.load_json(base.RESULTS / f"{DATASET}_inputs.json")["fingerprints"].items():
        path = base.GENERATED / f"{DATASET}_{name}.json"
        assert base.digest(path) == metadata["sha256"]
        data[name] = base.load_json(path)
    assert selection["training_sha256"] == base.digest(base.GENERATED / f"{DATASET}_training.json")
    aggregate, rows = {}, {}
    for cell, selected in selection["cells"].items():
        counts = Counter()
        cell_rows = {}
        for packet, phases in selected.items():
            answer = data["answers"][packet]
            arm = answer["arm"]
            true_chart = "".join(map(str, base.canonical(answer["chart"])))
            true_phase = answer["phase"]
            training = data["training"][packet][:CELLS[cell][0]]
            assert tuple(map(len, data["holdout"][packet])) == base.LENGTHS[6:]
            followup.assert_no_double(training + data["holdout"][packet])
            oracle = base.split_score(data["holdout"][packet], true_phase, answer["chart"])
            if arm == "plant":
                assert base.valid(oracle)
                reset = data["reset"][packet]
                assert base.split_score(reset["holdout"], true_phase, reset["chart"]) == oracle
            row = {"arm": arm, "pair": answer["pair"], "true_phase": true_phase}
            assert [r["phase"] for r in phases] == list(range(3))
            counts["unique_candidates"] += sum(r["unique_candidates"] for r in phases)
            row["generating_chart_in_menu"] = true_chart in phases[true_phase]["legal"]
            counts[f"{arm}_generating_chart_in_menu"] += row["generating_chart_in_menu"]
            winner = next((p for p in phases if p["legal"]), None)
            counts[f"{arm}_candidate"] += winner is not None
            row["pass"] = False
            if winner:
                phase, chart = winner["phase"], list(map(int, winner["legal"][0]))
                assert base.valid(base.split_score(training, phase, chart))
                score = base.split_score(data["holdout"][packet], phase, chart)
                row.update(phase=phase, holdout=score, **{"pass": base.passes(score)})
                if arm == "plant":
                    control = base.split_score(data["reset"][packet]["holdout"], phase, chart)
                    row["reset_pass"] = base.passes(control)
                    counts["reset_pass"] += row["reset_pass"]
            counts[f"{arm}_pass"] += row["pass"]
            cell_rows[packet] = row
        aggregate[cell] = dict(counts)
        rows[cell] = cell_rows
    base.save_json(base.RESULTS / "spectral_ablation_grade.json", {
        "graded_utc": base.utc(), "counts": aggregate, "packets": rows,
    })
    print(aggregate, flush=True)


if __name__ == "__main__":
    commands = {
        "generate": lambda: followup.fresh_generate(DATASET, "s", 28000, 6740000, 6740100, 6740200),
        "select": select, "grade": grade,
    }
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=commands)
    commands[parser.parse_args().command]()
