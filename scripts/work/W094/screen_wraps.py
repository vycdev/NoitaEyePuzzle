#!/usr/bin/env python3
"""Run the frozen atlas-wrap screen and the W074 conditional references."""

import hashlib
import json
import random
import runpy
import subprocess
import time
from collections import Counter
from fractions import Fraction
from pathlib import Path

from audit import physical_replay, replay_rows
from controls import calibrate
from wraps import ATLAS, CSV, MESSAGES, NOTE, OUT, ROOT, load_inputs, maps, menu, score

from catalogue import ATTEMPT_CAP, BRUTE, CUTS, REPLICATES, WRAPPER, cut_replay, make_catalogue
from catalogue import selector, shape_packet, verify_selector
from flanks import draw, free_runs, geometry
from replay import digest
from robust_flanks import multiplicity_groups

LAWS = (("rotation", 94012026), ("shape", 94022026), ("shuffle", 94032026))


def build_packet(bodies, protected, runs, mode, rng, grouping):
    if mode == "shape":
        return shape_packet(bodies, protected, runs, grouping, rng)
    return draw(bodies, protected, runs, mode, rng)[0]


def references(process, brute, bodies, entries, trials, charts, observed):
    protected, _ = geometry(bodies, entries)
    runs, movable = free_runs(bodies, protected)
    grouping = [multiplicity_groups(run["values"]) for run in runs]
    expected = make_catalogue(entries)
    reports = {}
    for mode, seed in LAWS:
        started = time.monotonic()
        rng = random.Random(seed)
        reasons = Counter()
        hist = Counter()
        raw_hist = Counter()
        dispositions = Counter()
        accepted = []
        proposals = []
        runtime_error = None
        for attempt in range(1, ATTEMPT_CAP + 1):
            try:
                packet = build_packet(bodies, protected, runs, mode, rng, grouping)
            except RuntimeError as err:
                runtime_error = str(err)
                break
            cuts, endpoints = selector(process, packet)
            assert cuts == cut_replay(packet)
            if attempt <= 2:
                assert verify_selector(brute, packet, endpoints)
            row = {"attempt": attempt, "digest": digest(packet)}
            if cuts != CUTS:
                reason = "cut_mismatch"
            elif endpoints != expected:
                reason = "catalogue_mismatch"
            else:
                reason = "accepted"
                tally = score(packet, trials, charts)
                hist[tally["T"]] += 1
                raw_hist[len(tally["hits"])] += 1
                dispositions.update(tally["counts"])
                accepted.append({"attempt": attempt, "T": tally["T"], "hits": tally["hits"]})
            reasons[reason] += 1
            proposals.append({**row, "status": reason})
            if len(accepted) == REPLICATES:
                break
        exceed = sum(n for t, n in hist.items() if t >= observed)
        tail = str(Fraction(exceed + 1, REPLICATES + 1)) if len(accepted) == REPLICATES else None
        reports[mode] = {
            "seed": seed, "proposals": proposals, "reasons": reasons, "accepted": accepted,
            "T_histogram": hist, "raw_hit_histogram": raw_hist, "exceedances": exceed,
            "row_counts": dispositions, "tail": tail, "runtime_error": runtime_error,
            "wall_seconds": round(time.monotonic() - started, 6),
        }
        print(json.dumps({"reference": mode, "reasons": reasons, "T": hist, "tail": tail,
                          "wall_seconds": reports[mode]["wall_seconds"]}), flush=True)
    mask = {
        "protected": {k: sorted(v) for k, v in protected.items()},
        "rotation_movable_cells": {k: sorted(v) for k, v in movable.items()},
        "runs": [[r["name"], r["lo"], r["hi"], len(r["rotations"])] for r in runs],
    }
    return reports, mask


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def write_receipt(name, report):
    path = OUT / name
    payload = (json.dumps(report, separators=(",", ":"), ensure_ascii=False) + "\n").encode()
    assert len(payload) < 1024 * 1024, len(payload)
    path.write_bytes(payload)


def main():
    started = time.monotonic()
    controls = calibrate()
    bodies, entries = load_inputs()
    physical_count = physical_replay(bodies)
    trials = menu(entries)
    assert len(trials) == 144
    charts = maps(bodies, entries)
    observed = score(bodies, trials, charts, keep_rows=True)
    _, _, certificates = replay_rows(bodies, trials, observed)
    brute = runpy.run_path(str(BRUTE))["brute_detector"]
    with subprocess.Popen(["node", str(WRAPPER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True) as process:
        cuts, endpoints = selector(process, bodies)
        assert cuts == cut_replay(bodies) == CUTS
        assert endpoints == make_catalogue(entries) and verify_selector(brute, bodies, endpoints)
        print(json.dumps({"eye_counts": observed["counts"], "T": observed["T"],
                          "components": observed["components"]}), flush=True)
        nulls, mask = references(process, brute, bodies, entries, trials, charts, observed["T"])
    assert process.returncode == 0
    tails = [nulls[mode]["tail"] for mode in ("rotation", "shape")]
    verdict = "UNCLEAR"
    if all(tail is not None for tail in tails):
        if not observed["hits"]:
            verdict = "NOTHING"
        elif observed["T"] >= 2 and all(Fraction(tail) <= Fraction(1, 20) for tail in tails):
            verdict = "SIGNAL"
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n\n", 1)[1]
    protocol = protocol.split("\n## ", 1)[0].strip()
    report = {
        "inputs": {str(path.relative_to(ROOT)): sha256(path.read_bytes())
                   for path in (ATLAS, CSV, MESSAGES)},
        "protocol_sha256": sha256(protocol.encode()),
        "source_sha256": {str(p.relative_to(ROOT)): sha256(p.read_bytes()) for p in
                          sorted(Path(__file__).resolve().parent.glob("*.py"))},
        "physical_trigrams_verified": physical_count,
        "controls": controls, "nominal_rows": len(trials), "cuts": cuts, "endpoints": endpoints,
        "observed": observed, "certificates": certificates, "mask": mask, "nulls": nulls,
        "verdict": verdict, "wall_seconds": round(time.monotonic() - started, 6),
    }
    write_receipt("screen.json", report)
    print(json.dumps({"verdict": verdict, "wall_seconds": report["wall_seconds"]}), flush=True)


if __name__ == "__main__":
    main()
