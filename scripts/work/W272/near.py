#!/usr/bin/env python3
"""Probe exact continuation on certified late wrong singletons, before reveal."""

import argparse
import hashlib
import importlib.util
import signal
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from fixtures import (
    ALPHABET, BANK, BULK, CAP, HORIZONS, LENGTHS, NOTE, READERS, RESULT, ROOT, SIZE, TREE_ORDER, WIDTH,
    check_origin, menu, model, partition, reencrypt, stream,
)
from shared import ALTERNATIVE_CAP, BASE_CAP, shared_forecast
from population import NEARS, WORK
from run import file_pin, load, save
import engine
import oracle

controller = importlib.util.spec_from_file_location("w272_near_controller", ROOT / "scripts/work/W272/study.py")
study = importlib.util.module_from_spec(controller)
controller.loader.exec_module(study)


def ticket(seed):
    return WORK / f"packet-{seed}"


def prepare(path, seed):
    source_file = WORK / f"near-{seed}.private.json"
    if not source_file.exists():
        save(path / "unavailable.json", {"reason": "no certified source and schedule tuple"})
        return
    chosen = load(source_file)
    record = load(BANK)
    opening = record["entries"][chosen["bank_index"]]["opening"]
    paragraphs, _, late, _ = partition()
    edited = chosen["panel"]
    paragraph, offset, _ = chosen["origin"]
    replacement = paragraphs[paragraph - 1][offset:offset + LENGTHS[edited] - WIDTH + 1]
    assert replacement[0] == chosen["letter"] and replacement[0] != opening[edited][-1]
    rng = stream(seed, "near-other-suffixes")
    for attempt in range(1, 129):
        full, origins = list(opening), {}
        sibling_letters = set()
        try:
            for panel in TREE_ORDER:
                if panel == edited:
                    full[panel] = opening[panel][:-1] + replacement
                    origins[str(panel)] = chosen["origin"]
                    continue
                shared = model.FORKS[panel] == WIDTH
                suffix, origin = late.draw(opening[panel], LENGTHS[panel] - WIDTH, rng, sibling_letters if shared else ())
                full[panel] += suffix
                origins[str(panel)] = origin
                if shared:
                    sibling_letters.add(suffix[0])
        except ValueError:
            continue
        break
    else:
        save(path / "unavailable.json", {"reason": "late source support exhausted", "attempts": 128})
        return
    model.check_tree(full)
    assert all([row[:WIDTH] for row in full] != entry["opening"] for entry in record["entries"])
    schedule = menu()[chosen["schedule_index"]]
    deck = list(range(SIZE))
    stream(seed, "near-deck").shuffle(deck)
    a, b, depth = schedule
    reads = {ch: (a * i + b) % SIZE for i, ch in enumerate(ALPHABET)}
    wire = [model.encrypt(body, deck, depth, reads)[0] for body in full]
    save(path / "prefix.json.gz", {"bank": file_pin(BANK), "wire": [row[:WIDTH] for row in wire]})
    save(path / "hold.json.gz", [row[WIDTH:HORIZONS[-1]] for row in wire])
    save(path / "answers.private.json.gz", {
        "chosen": chosen, "origins": origins, "attempts": attempt, "full": full, "wire": wire, "deck": deck,
    })


def fit(path, seed):
    prefix_path = path / "prefix.json.gz"
    prefix = load(prefix_path)
    assert prefix["bank"] == file_pin(BANK)
    bank = [engine.encode(row["opening"], ALPHABET) for row in load(BANK)["entries"]]
    fits = engine.census(bank, prefix["wire"], menu(), SIZE, READERS)["shared"]
    replays = engine.binding_replays(bank, prefix["wire"], menu(),
                                     {"shared": fits, "separate": [[] for _ in bank]}, SIZE, READERS)
    save(path / "fit.sealed.json.gz", {"prefix": file_pin(prefix_path), "fits": fits, "replays": replays})


def forecast(path, seed):
    prefix_path, fit_path, hold_path = (path / n for n in ("prefix.json.gz", "fit.sealed.json.gz", "hold.json.gz"))
    prefix, fitted, held = map(load, (prefix_path, fit_path, hold_path))
    assert fitted["prefix"] == file_pin(prefix_path)
    bank = [engine.encode(row["opening"], ALPHABET) for row in load(BANK)["entries"]]
    predictions = {}
    earlier = None
    for horizon in HORIZONS:
        earlier = shared_forecast(bank, prefix["wire"], [row[:horizon - WIDTH] for row in held],
                                  menu(), fitted["fits"], SIZE, READERS, earlier)
        predictions[str(horizon)] = earlier
    save(path / "forecast.sealed.json.gz", {"fit": file_pin(fit_path), "hold": file_pin(hold_path), "results": predictions})


def score(path, seed):
    names = ("prefix", "hold", "fit.sealed", "forecast.sealed", "answers.private")
    paths = {name: path / f"{name}.json.gz" for name in names}
    pins = {name: file_pin(file) for name, file in paths.items()}
    prefix, held, fitted, forecasts, answer = [load(paths[name]) for name in names]
    assert fitted["prefix"] == pins["prefix"] and forecasts["fit"] == pins["fit.sealed"]
    assert forecasts["hold"] == pins["hold"] and prefix["bank"] == file_pin(BANK)
    chosen = answer["chosen"]
    bank_record = load(BANK)
    bank = bank_record["entries"]
    setting_index = chosen["schedule_index"]
    setting = menu()[setting_index]
    a, b, depth = setting
    mirror = SIZE - a, SIZE - 1 - b, SIZE - 1 - depth
    index, edited = chosen["bank_index"], chosen["panel"]
    crib = bank[index]["opening"]
    actual = answer["full"]
    assert [i for i, values in enumerate(fitted["fits"]) if values] == [index]
    assert setting_index in fitted["fits"][index]
    assert [(panel, cell + 1) for panel, (old, true) in enumerate(zip(crib, actual))
            for cell, (p, q) in enumerate(zip(old, true)) if p != q] == [(edited, WIDTH)]
    assert all([row[:WIDTH] for row in actual] != entry["opening"] for entry in bank)
    first, last = bank_record["bins"][2]["first"], bank_record["bins"][-1]["last"]
    sibling_letters = set()
    for panel in TREE_ORDER:
        shared = model.FORKS[panel] == WIDTH
        stub = crib[panel][:-1] if panel == edited else crib[panel]
        forbid = (crib[panel][-1],) if panel == edited else (sibling_letters if shared else ())
        segment = check_origin(stub, LENGTHS[panel] - len(stub), answer["origins"][str(panel)], first, last, forbid)
        assert actual[panel] == stub + segment
        if shared:
            sibling_letters.add(segment[0])
    code, wrong = engine.encode(actual, ALPHABET), engine.encode(crib, ALPHABET)
    original_slots = oracle.trace(wrong[edited][:-1], range(SIZE), setting)[1]
    u = original_slots[(a * wrong[edited][-1] + b) % SIZE]
    v = original_slots[(a * code[edited][WIDTH - 1] + b) % SIZE]
    assert u != v
    deck, physical = answer["deck"], answer["deck"].copy()
    physical[u], physical[v] = physical[v], physical[u]
    assert sorted(deck) == sorted(physical) == list(range(SIZE))
    corrected_wire = answer["wire"]
    assert prefix["wire"] == [row[:WIDTH] for row in corrected_wire]
    assert held == [row[WIDTH:HORIZONS[-1]] for row in corrected_wire]
    supplied = []
    for q, candidate, observed in zip(code, wrong, corrected_wire):
        assert reencrypt(q, deck, setting) == reencrypt(q, deck[::-1], mirror) == observed
        assert reencrypt(candidate, physical, setting) == reencrypt(candidate, physical[::-1], mirror) == observed[:WIDTH]
        tail = oracle.decode_toy(candidate, observed[WIDTH:], setting, physical, READERS)
        assert reencrypt(list(candidate) + tail, physical, setting) == observed[:WIDTH + len(tail)]
        supplied.append(len(tail) + WIDTH)
    metrics = {}
    for horizon in HORIZONS:
        result = forecasts["results"][str(horizon)]
        membership = Counter(row["state"] for row in result["memberships"])
        counts = Counter()
        for row in result["memberships"]:
            counts.update(row["stats"])
        selected = result["forecast"]
        grade = study.grade(selected, [row[WIDTH:horizon] for row in code])
        stages = [study.grade([row[left:left + 8] for row in selected],
                              [row[WIDTH + left:WIDTH + left + 8] for row in code], left)
                  for left in range(0, horizon - WIDTH, 8)]
        metrics[str(horizon)] = {"grade": grade, "blocks": stages, "states": membership, "work": counts,
                                 "unknown_cells": sum(row.get("unknown_cells", 0) for row in result["memberships"])}
    save(path / "score.json", {
        "seed": seed, "chosen": chosen, "source_attempts": answer["attempts"], "pins": pins,
        "train_schedules": fitted["fits"][index], "swapped_slots": [u, v], "supplied_deck_completed_through": supplied,
        "all_64_supplied": all(n >= 64 for n in supplied), "all_full_supplied": supplied == list(LENGTHS),
        "metrics": metrics,
    })


def launch(stage, seed):
    path = ticket(seed)
    if any((path / n).exists() for n in ("cap.json", "unavailable.json", f"{stage}.time.json")):
        return
    proc = subprocess.run([sys.executable, "-B", __file__, stage, "--seed", str(seed)])
    if proc.returncode in (124, -signal.SIGXCPU):
        save(path / "cap.json", {"stage": stage, "cpu_cap": CAP})
        print(stage, seed, "CPU cap", flush=True)
    else:
        proc.check_returncode()
        print(stage, seed, f"{load(path / (stage + '.time.json'))['cpu_seconds']:.3f} CPU s", flush=True)


def summarize():
    rows, incomplete = [], []
    for seed in NEARS:
        path = ticket(seed)
        for name in ("cap.json", "unavailable.json"):
            if (path / name).exists():
                incomplete.append({"seed": seed, **load(path / name)})
                break
        else:
            row = load(path / "score.json")
            row["timing"] = {stage: load(path / f"{stage}.time.json") for stage in study.STAGES}
            rows.append(row)
    save(RESULT / "near.json", {
        "rows": rows, "incomplete": incomplete, "bank": file_pin(BANK),
        "cpu_seconds_completed_tickets": sum(d["cpu_seconds"] for row in rows for d in row["timing"].values()),
        "population": file_pin(RESULT / "population.json"),
    })
    print("Near-alias probes scored", len(rows), "incomplete", len(incomplete), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", *study.STAGES, "summarize"))
    parser.add_argument("--seed", type=int, choices=NEARS)
    args = parser.parse_args()
    if args.seed is not None:
        study.ticket = ticket
        study.OPERATIONS = dict(zip(study.STAGES, (prepare, fit, forecast, score)))
        return study.run_worker(args.stage, args.seed)
    if args.stage == "run":
        fixed = NOTE.read_text().split("### Follow-up 2", 1)[1].split("\n## Results\n", 1)[0]
        save(RESULT / "near_protocol.json", {
            "files": {name: file_pin(ROOT / f"scripts/work/W272/{name}") for name in ("near.py", "shared.py", "shared.c")},
            "native": file_pin(BULK / "shared.so"), "population": file_pin(RESULT / "population.json"),
            "follow_up_sha256": hashlib.sha256(fixed.encode()).hexdigest(), "cpu_cap": CAP,
            "shared_node_caps": {"base": BASE_CAP, "alternative": ALTERNATIVE_CAP},
        })
    for stage in study.STAGES:
        if args.stage in (stage, "run"):
            with ThreadPoolExecutor(max_workers=2) as pool:
                list(pool.map(lambda seed: launch(stage, seed), NEARS))
    if args.stage in ("run", "summarize"):
        summarize()
    return 0


if __name__ == "__main__":
    sys.exit(main())
