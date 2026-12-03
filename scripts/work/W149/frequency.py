"""Paired W104 emission factorial under the original W149 hidden-phase queries."""

import argparse
import hashlib
import itertools
import random
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter

import run
import common as c
import factorial
import opaque
from generate import rotation_control, swap_neighborhood
from grade import doubled_mask

import audit


NCASES = 24
CELLS = ("independent_uniform", "independent_zipf", "shared_uniform", "shared_zipf")
ROLES = ("chart", "trace", "discarded_emit", "uniforms", "swap", "rotation")


def artifact(stage):
    return run.GENERATED / f"frequency_{stage}.json"


def receipt(stage):
    return run.RESULTS / f"frequency_{stage}.json"


def tree_seeds(index):
    return [int.from_bytes(hashlib.sha256(f"W149/factorial/{index}/{role}".encode()).digest()[:8], "big")
            for role in ROLES]


def generate():
    start, wall = c.utc(), perf_counter()
    protocol = run.GENERATED / "frequency_protocol.md"
    with protocol.open("xb") as f:
        f.write(run.NOTE.read_bytes())
    extras = [run.SCRIPTS / "frequency.py", run.PRIOR / "factorial.py", run.PRIOR / "certify.py"]
    sources = run.source_paths() + extras
    freeze = {"protocol": c.record(protocol),
              "sources": {str(path.relative_to(run.ROOT)): c.record(path) for path in sources}}
    c.save(receipt("freeze"), {"utc": c.utc(), **freeze})
    stages = ("training", "queries", "phase_oracle", "answers")
    payload = {name: {} for name in stages}

    for index in range(NCASES):
        seeds = tree_seeds(index)
        source = opaque.OpaqueSource(seeds[:3], exponent=0.6)
        latent, states = source.generate_tree()
        traces = [state.classes for state in latent]
        rng = random.Random(seeds[3])
        uniforms = [[rng.random() for _ in range(size)] for size in c.LENGTHS]
        for cell in CELLS:
            base = f"f{index:02d}_{cell}"
            labels = factorial.emit(traces, source.groups, uniforms, 0.6 if cell.endswith("zipf") else 0,
                                    cell.startswith("shared"))
            plant = labels[6:]
            minimum, eligible, support = swap_neighborhood(plant, source.chart, source.phase, opaque.PROTECT)
            bi, a, b = random.Random(seeds[4]).choice(eligible)
            swapped = [body.copy() for body in plant]
            swapped[bi][a], swapped[bi][b] = swapped[bi][b], swapped[bi][a]
            rotated, receipt_rotation = rotation_control(plant, opaque.PROTECT - 19, random.Random(seeds[5]))
            arms = {"plant": plant, "swap": swapped, "rotation": rotated}
            payload["training"][base] = labels[:6]
            payload["queries"][base] = [
                {arm: run.slice_queries(bodies, phase) for arm, bodies in arms.items()} for phase in range(3)
            ]
            payload["phase_oracle"][base] = source.phase
            chart = c.prior.canonical(source.chart)
            truth = {
                "phase": source.phase, "chart": source.chart, "ranks": source.groups, "seeds": seeds,
                "classes": traces, "states": states,
                "swap": {"edit": (bi, a, b), "violations": minimum, "menu": support},
                "rotation": receipt_rotation,
                "profiles": {arm: opaque.profile_answers(bodies, chart, source.phase) for arm, bodies in arms.items()},
            }
            payload["answers"][base] = {"arms": arms, "truth": truth}
    for stage, rows in payload.items():
        c.save(artifact(stage), rows)
    c.save(receipt("inputs"), {"began_utc": start, "sealed_utc": c.utc(), "wall_seconds": perf_counter() - wall,
           "freeze": c.record(receipt("freeze")), "files": {name: c.record(artifact(name)) for name in stages}})
    print(f"Sealed {NCASES} four-cell matched class trees", flush=True)


def inputs():
    manifest = c.load(receipt("inputs"))
    path = receipt("freeze")
    c.verify(path, manifest["freeze"])
    freeze = c.load(path)
    c.verify(run.GENERATED / "frequency_protocol.md", freeze["protocol"])
    for name, metadata in freeze["sources"].items():
        c.verify(run.ROOT / name, metadata)
    return manifest["files"]


def load(stage, files):
    path = artifact(stage)
    c.verify(path, files[stage])
    return c.load(path)


def sealed(stage):
    return load(stage, c.load(receipt(stage + "_seal"))["files"])


def select(stage):
    start, wall = c.utc(), perf_counter()
    files = inputs()
    training = load("training", files)
    if stage == "choose":
        tasks = {key: {"training": body, "serial": int(key[1:3])} for key, body in training.items()}
    else:
        fitted = sealed("choose")["packets"]
        queries = load("queries", files)
        phases = load("phase_oracle", files)
        tasks = {key: {"training": body, "selection": fitted[key], "queries": queries[key], "phase_oracle": phases[key]}
                 for key, body in training.items()}
    with ThreadPoolExecutor(max_workers=2) as pool:
        result = dict(pool.map(lambda job: run.run_packet(stage, job), tasks.items()))
    if stage == "forecast":
        assert all(result[key]["cpu_seconds"] + fitted[key]["cpu_seconds"] < 90 for key in result)
    c.save(artifact(stage), {"began_utc": start, "sealed_utc": c.utc(), "wall_seconds": perf_counter() - wall,
                            "cpu_seconds": sum(row["cpu_seconds"] for row in result.values()), "packets": result})
    c.save(receipt(stage + "_seal"), {"utc": c.utc(), "files": {stage: c.record(artifact(stage))}})


def independent_control_audit(training, arms, truth):
    phase, chart = truth["phase"], truth["chart"]
    assert tuple(map(len, training + arms["plant"])) == c.LENGTHS
    assert [[chart[x] for x in body] for body in training + arms["plant"]] == truth["classes"]
    assert audit.valid_classes(training + arms["plant"], phase, chart)
    for arm, bodies in arms.items():
        for test, plant in zip(bodies, arms["plant"]):
            assert Counter(test) == Counter(plant) and test[:opaque.PROTECT] == plant[:opaque.PROTECT]
            assert all(a != b for a, b in zip(test, test[1:]))
        actual = opaque.profile_answers(bodies, chart, phase)
        assert [list(map(list, body)) for body in actual] == truth["profiles"][arm]
    bi, a, b = truth["swap"]["edit"]
    assert opaque.PROTECT <= a < b
    expected = [body.copy() for body in arms["plant"]]
    expected[bi][a], expected[bi][b] = expected[bi][b], expected[bi][a]
    assert expected == arms["swap"]
    assert [doubled_mask(body, chart, phase) for body in expected] == [
        doubled_mask(body, chart, phase) for body in arms["plant"]]
    assert not audit.valid_classes(expected, phase, chart)
    assert truth["swap"]["violations"] == min(map(int, truth["swap"]["menu"]))
    for body, tested, start, offset in zip(arms["plant"], arms["rotation"],
                                          truth["rotation"]["starts"], truth["rotation"]["offsets"]):
        assert offset % 3 and start >= opaque.PROTECT
        assert tested == body[:start] + body[start + offset:] + body[start:start + offset]


def grade():
    begin, wall = c.utc(), perf_counter()
    files = inputs()
    fitting, forecast = sealed("choose"), sealed("forecast")
    training = load("training", files)
    queries = load("queries", files)
    answers = load("answers", files)
    cohorts = {cell: Counter() for cell in CELLS}
    per_case = {}
    for case, trained in training.items():
        index, cell = case.split("_", maxsplit=1)
        record, output = fitting["packets"][case], forecast["packets"][case]
        arms, truth = (answers[case][field] for field in ("arms", "truth"))
        if cell.startswith("shared"):
            opaque.audit_tree(trained, arms, truth)
        else:
            independent_control_audit(trained, arms, truth)
        audit.verify_queries(queries[case], arms)
        assert truth["seeds"] == tree_seeds(int(index[1:]))
        for sibling in CELLS:
            paired = answers[f"{index}_{sibling}"]["truth"]
            for field in ("classes", "ranks", "chart", "phase", "seeds", "states"):
                assert truth[field] == paired[field]
        phase = truth["phase"]
        target = cohorts[cell]
        row = per_case[case] = {
            "phase": phase, "statuses": [p["status"] for p in record.get("phases", [])],
            "certified": record.get("certified_phase") is not None, "scores": {},
        }
        target["unique_phases"] += row["certified"]
        target["stage_caps"] += "cap" in record or "cap" in output
        target["fit_cpu_seconds"] += record["cpu_seconds"]
        target["forecast_cpu_seconds"] += output["cpu_seconds"]
        if row["certified"]:
            assert phase == record["certified_phase"]
        for answer in record.get("phases", []):
            status, test_phase = answer["status"], answer["phase"]
            target["phase_" + status] += 1
            if phase == test_phase:
                target["true_phase_" + status] += 1
            if status == "sat":
                assert audit.valid_chart(c.SIZES, trained, test_phase, answer["chart"])
            if status == "unsat":
                assert phase != test_phase
        actual = audit.reference(arms, phase, c.prior.canonical(truth["chart"]))
        if "cap" not in record and "cap" not in output:
            audit.replay_finite(trained, record, queries[case], output.get("finite"))
        for method in ("finite", "exact", "supplied_phase"):
            readout = output.get(method)
            outcome = row["scores"][method] = {}
            if readout and method != "finite":
                audit.replay_probe(trained, queries[case], readout)
                probe = readout["probe"]
                target[method + "_unresolved_multisets"] += len(probe["unresolved"])
                target[method + "_training_" + probe["training_status"]] += 1
            for arm in c.ARMS:
                profiles = readout["arms"][arm] if readout else [[], [], []]
                scored = audit.summarize_arm(profiles, actual[arm], readout and readout["phase"] == phase)
                outcome[arm] = {"profiles": scored["profiles"], "verified_links": len(scored["verified"]),
                                "accept": scored["accept"], "wrong": scored["wrong_profiles"]}
                if method != "finite":
                    assert scored["wrong_profiles"] == 0
                for field, value in outcome[arm].items():
                    target[f"{method}_{arm}_{field}"] += value
            target[f"{method}_plant_18"] += outcome["plant"]["profiles"] >= 18

    pairs = (("independent_uniform", "independent_zipf"), ("shared_uniform", "shared_zipf"),
             ("independent_uniform", "shared_uniform"), ("independent_zipf", "shared_zipf"))
    paired = {}
    for left, right in pairs:
        matches = {"unique_phase": Counter(), "exact_18": Counter()}
        for i in range(NCASES):
            a, b = (per_case[f"f{i:02d}_{cell}"] for cell in (left, right))
            matches["unique_phase"][f"{int(a['certified'])}/{int(b['certified'])}"] += 1
            qualified = [int(x["scores"]["exact"]["plant"]["profiles"] >= 18) for x in (a, b)]
            matches["exact_18"][f"{qualified[0]}/{qualified[1]}"] += 1
        paired[left + "/" + right] = matches
    c.save(receipt("grade"), {
        "began_utc": begin, "ended_utc": c.utc(), "wall_seconds": perf_counter() - wall,
        "choose": {k: v for k, v in fitting.items() if k != "packets"},
        "forecast": {k: v for k, v in forecast.items() if k != "packets"},
        "cells": cohorts, "paired": paired, "packets": per_case,
    })
    for name, results in cohorts.items():
        print(name, dict(results), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "choose", "forecast", "grade"))
    stage = parser.parse_args().stage
    if stage == "generate":
        generate()
    elif stage == "grade":
        grade()
    else:
        select(stage)
