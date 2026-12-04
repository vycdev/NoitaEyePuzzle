#!/usr/bin/env python3
"""Prepare, seal, forecast and evaluate synthetic W240 crib banks."""

import argparse
import hashlib
import itertools
import json
import math
import resource
import signal
import subprocess
import sys
import time
from collections import Counter

from source import INVENTORIES, ROOT, model, prepare, runes, stream
from engine import (
    BULK, MODES, RESULT, action_menu, binding_replays, census, encode, forecast_args, forecast_bank,
)

import force
import oracle
from run import file_pin, json_bytes, load, save


CAP = 60.0
STAGES = ("prepare", "fit", "predict", "score")
PACKETS = tuple((inventory, seed) for inventory, seeds in INVENTORIES.items() for seed in seeds)


class CpuCap(Exception):
    pass


def stop_at_cap(signum, frame):
    raise CpuCap()


def pin_note(section, end):
    note = (ROOT / "notes/work/WORK_W240.md").read_text(encoding="utf-8")
    fixed_text = note.split(section, 1)[1].split(end, 1)[0]
    return hashlib.sha256(fixed_text.encode()).hexdigest()


def manifest(directory):
    inputs = [
        *model.SOURCES.values(),
        "scripts/tier1_affine_rank_insertion.py", "scripts/tier1_insertion_crib_projection.py",
        *("scripts/work/W122/" + name for name in (
            "model.py", "run.py", "oracle.py", "slots.py", "force.py", "natural_library.py", "continuation.py",
        )),
        *("scripts/work/W240/" + name for name in ("source.py", "engine.py", "study.py", "menu.c")),
    ]
    save(directory / "inputs.json", {
        "files": {name: file_pin(ROOT / name) for name in inputs},
        "protocol_sha256": pin_note("## Test as fixed before running\n", "\n## What was run\n"),
        "python": sys.version,
        "menu_sha256": {
            inv: hashlib.sha256(json_bytes(action_menu(inv))).hexdigest() for inv in INVENTORIES
        },
        "rune_normalized_lengths": {
            inventory: list(map(len, runes(inventory))) for inventory in INVENTORIES
        },
    })


def generate(path, inventory, seed):
    prefix, hold, answers = prepare(inventory, seed, action_menu(inventory))
    for name, value in (("prefix", prefix), ("hold-cipher", hold), ("answers", answers)):
        save(path / f"{name}.json.gz", value)


def fit(path, inventory, seed):
    prefix_path = path / "prefix.json.gz"
    prefix = load(prefix_path)
    alphabet, menu = model.ALPHABETS[inventory], action_menu(inventory)
    bank = [encode(rows, alphabet) for rows in prefix["bank"]]
    wire = prefix["wire"]
    fits = census(bank, wire, menu, model.SIZE, len(alphabet))
    replays = binding_replays(bank, wire, menu, fits, model.SIZE, len(alphabet))
    save(path / "fitted.sealed.json.gz", {
        "prefix": file_pin(prefix_path), "fits": fits, "replays": replays,
    })


def predict(path, inventory, seed):
    prefix_path = path / "prefix.json.gz"
    sealed_path = path / "fitted.sealed.json.gz"
    extra_path = path / "hold-cipher.json.gz"
    sealed = load(sealed_path)
    assert sealed["prefix"] == file_pin(prefix_path)
    prefix, hold = load(prefix_path), load(extra_path)
    alphabet, menu = model.ALPHABETS[inventory], action_menu(inventory)
    bank = [encode(rows, alphabet) for rows in prefix["bank"]]
    forecasts = forecast_bank(
        bank, prefix["wire"], hold["wire"], menu, sealed["fits"], model.SIZE, len(alphabet)
    )
    save(path / "forecast.sealed.json.gz", {
        "fit": file_pin(sealed_path), "hold": file_pin(extra_path), "forecasts": forecasts,
    })


def grade(rows, actual, alphabet):
    correct = errors = 0
    counts = [0] * len(actual)
    display = []
    for panel, (prediction, text) in enumerate(zip(rows, actual)):
        assert len(prediction) == len(text)
        converted = ["·" if p is None else alphabet[p] for p in prediction]
        for letter, expected in zip(converted, text):
            if letter != "·":
                correct += letter == expected
                errors += letter != expected
                counts[panel] += 1
        display.append("".join(converted))
    return {
        "correct": correct, "errors": errors, "panels": sum(n > 0 for n in counts),
        "complete_panels": sum(n == model.HOLD for n in counts), "per_panel": counts, "rows": display,
        "qualifies": correct >= 8 and sum(n > 0 for n in counts) >= 3 and errors == 0,
    }


def score(path, inventory, seed):
    paths = {name: path / f"{name}.json.gz" for name in (
        "prefix", "hold-cipher", "answers", "fitted.sealed", "forecast.sealed",
    )}
    pins = {name: file_pin(file) for name, file in paths.items()}
    prefix, hold, answers, sealed, predicted = [load(file) for file in paths.values()]
    assert sealed["prefix"] == pins["prefix"] and predicted["fit"] == pins["fitted.sealed"]
    assert predicted["hold"] == pins["hold-cipher"]
    menu = action_menu(inventory)
    alphabet = model.ALPHABETS[inventory]
    labels = answers["labels"]
    truth = labels.index("truth")
    planted = tuple(answers["schedule"])
    plant_index = menu.index(planted)
    a, b, depth = planted
    mirror = (model.SIZE - a, model.SIZE - 1 - b, model.SIZE - 1 - depth)
    for body, wire in zip(encode(answers["bodies"], alphabet), answers["wire"]):
        assert oracle.trace(body, answers["deck"], planted)[0] == wire
        assert oracle.trace(body, answers["deck"][::-1], mirror)[0] == wire
    assert [row[:model.CRIB] for row in answers["wire"]] == prefix["wire"]
    assert [row[model.CRIB:model.CRIB + model.HOLD] for row in answers["wire"]] == hold["wire"]
    assert [row[:model.CRIB] for row in answers["bodies"]] == prefix["bank"][truth]
    actual = [row[model.CRIB:model.CRIB + model.HOLD] for row in answers["bodies"]]
    modes = {}
    distances = [
        sum(a != b for row, correct in zip(candidate, prefix["bank"][truth]) for a, b in zip(row, correct))
        for candidate in prefix["bank"]
    ]
    assert distances.count(0) == 1
    for mode in MODES:
        fit_lists = sealed["fits"][mode]
        assert plant_index in fit_lists[truth]
        present = [i for i, indices in enumerate(fit_lists) if indices]
        absent = [i for i in present if i != truth]
        record = predicted["forecasts"][mode]
        present_score = grade(record["present"], actual, alphabet)
        absent_score = grade(record["leave_one_out"][truth], actual, alphabet)
        assert present_score["errors"] == 0
        assert all(record["members"][truth][i] is not None for i in range(len(actual)))
        modes[mode] = {
            "legal_members": [dict(index=i, kind=labels[i], distance=distances[i], schedules=len(fit_lists[i]),
                                   at_planted_schedule=plant_index in fit_lists[i]) for i in present],
            "truth_schedule_indices": fit_lists[truth],
            "sole_true": present == [truth], "absent_singleton": len(absent) == 1,
            "absent_count": len(absent), "forecasts_present": present_score, "forecasts_absent": absent_score,
            "contradicted_schedule_memberships": sum(record["contradictions"]),
            "truth_only_forecast": grade(record["members"][truth], actual, alphabet),
        }
    save(path / "score.json", {
        "seed": seed, "inventory": inventory, "menu": len(menu),
        "source_attempts": answers["source_attempts"], "rival_attempts": answers["rival_attempts"],
        "planted_schedule": planted, "planted_index": plant_index, "truth_index": truth,
        "full_labels": len({g for row in answers["wire"] for g in row}),
        "prefix_labels": len({g for row in prefix["wire"] for g in row}),
        "terminal": answers["terminal"], "actual_hold": actual, "modes": modes,
        "replays": sealed["replays"], "pins": pins,
    })


OPERATIONS = dict(zip(STAGES, (generate, fit, predict, score)))


def packet_path(directory, inventory, seed):
    return directory / f"{inventory}-{seed}"


def stamped_stage(directory, stage, inventory, seed):
    began, wall = time.process_time(), time.monotonic()
    path = packet_path(directory, inventory, seed)
    path.mkdir(exist_ok=True)
    earlier = STAGES[:STAGES.index(stage)]
    used = sum(load(path / f"{step}.time.json")["cpu_seconds"] for step in earlier)
    remaining = CAP - used
    if remaining <= 1:
        raise CpuCap()
    signal.signal(signal.SIGPROF, stop_at_cap)
    signal.setitimer(signal.ITIMER_PROF, remaining)
    # Native work also inherits an operating-system CPU limit per stage.
    resource.setrlimit(resource.RLIMIT_CPU, (math.ceil(remaining), math.ceil(remaining) + 1))
    try:
        OPERATIONS[stage](path, inventory, seed)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    elapsed = time.process_time() - began
    if elapsed > remaining:
        raise CpuCap()
    save(path / f"{stage}.time.json", {"cpu_seconds": elapsed, "wall_seconds": time.monotonic() - wall})


def run_stage(directory, stage):
    if stage == "prepare":
        manifest(directory)
    for inventory, seed in PACKETS:
        path = packet_path(directory, inventory, seed)
        if (path / "cap.json").exists() or (path / f"{stage}.time.json").exists():
            continue
        command = [
            sys.executable, "-B", __file__, stage, "--run", directory.name, "--packet", inventory, str(seed),
        ]
        completed = subprocess.run(command)
        if completed.returncode in (124, -signal.SIGXCPU):
            save(path / "cap.json", {"stage": stage, "cpu_budget_seconds": CAP})
            print(inventory, seed, stage, "CPU cap", flush=True)
        else:
            completed.check_returncode()
            used = load(path / f"{stage}.time.json")["cpu_seconds"]
            print(inventory, seed, stage, f"{used:.3f} CPU s", flush=True)


def toy_audit():
    size, n, width = 5, 3, 4
    decks = list(itertools.permutations(range(size)))
    menu = oracle.menu(size, n)
    counts = Counter()
    for seed in range(240800, 240824):
        rng = stream(seed, "toy")
        deck, schedule = rng.choice(decks), rng.choice(menu)
        root = [rng.randrange(n) for _ in range(2)]
        bodies = [root + [p] + [rng.randrange(n) for _ in range(5)] for p in range(n)]
        wire = [oracle.trace(row, deck, schedule)[0] for row in bodies]
        prefix, extra = [row[:width] for row in wire], [row[width:] for row in wire]
        truth = tuple(tuple(body[:width]) for body in bodies)
        edit = list(truth)
        edit[0] = edit[0][:-1] + ((edit[0][-1] + 1) % n,)
        bank = [truth, tuple(edit)]
        while len(bank) < 4:
            common = tuple(rng.randrange(n) for _ in range(2))
            forks = rng.sample(range(n), n)
            rival = tuple(common + (p, rng.randrange(n)) for p in forks)
            if rival not in bank:
                bank.append(rival)
        fits = census(bank, prefix, menu, size, n)
        binding_replays(bank, prefix, menu, fits, size, n)
        aggregate = forecast_bank(bank, prefix, extra, menu, fits, size, n)
        for member, cribs in enumerate(bank):
            for index, candidate in enumerate(menu):
                by_panel = [
                    {key for key in decks if oracle.trace(crib, key, candidate)[0] == observed}
                    for crib, observed in zip(cribs, prefix)
                ]
                joint = set.intersection(*by_panel)
                counts.update(shared_complete_deck_checks=len(decks), panel_complete_deck_checks=n * len(decks),
                              census_memberships=1)
                assert (index in fits["shared"][member]) == bool(joint)
                assert (index in fits["separate"][member]) == all(by_panel)
                if all(by_panel):
                    for panel, keys in enumerate(by_panel):
                        args = forecast_args(
                            [cribs[panel]], [prefix[panel]], [extra[panel]], candidate, size, n
                        )
                        verify_extensions(args, keys, counts)
                if joint:
                    args = forecast_args(cribs, prefix, extra, candidate, size, n)
                    verify_extensions(args, joint, counts)
        for mode in MODES:
            for panel, row in enumerate(aggregate[mode]["present"]):
                assert all(p is None or p == bodies[panel][width + i] for i, p in enumerate(row))
        counts["packets"] += 1
    return counts


def verify_extensions(args, keys, counts):
    cribs, extra, schedule, _, _, n = args
    status, forecasts, learned, _ = force.verified(*args)
    counts["continuation_checks"] += len(keys)
    for key in keys:
        decoded = [oracle.decode_toy(crib, wire, schedule, key, n) for crib, wire in zip(cribs, extra)]
        if all(len(row) == len(wire) for row, wire in zip(decoded, extra)):
            counts["legal_extensions"] += 1
            assert status in {"complete", "stalled"}
            assert all(key[slot] == glyph for glyph, slot in learned)
            for prediction, text in zip(forecasts, decoded):
                assert prediction == text[:len(prediction)]
                counts["forecast_cells_replayed"] += len(prediction)


def summarize(directory):
    rows = []
    for inventory, seed in PACKETS:
        path = packet_path(directory, inventory, seed)
        if (path / "cap.json").exists():
            rows.append({"inventory": inventory, "seed": seed, "cap": load(path / "cap.json")})
            continue
        row = load(path / "score.json")
        row["timing"] = {stage: load(path / f"{stage}.time.json") for stage in STAGES}
        assert sum(t["cpu_seconds"] for t in row["timing"].values()) <= CAP
        rows.append(row)
    totals = {}
    for inventory in INVENTORIES:
        totals[inventory] = {}
        for mode in MODES:
            count = Counter(planned=12)
            for row in rows:
                if row["inventory"] != inventory:
                    continue
                if "cap" in row:
                    count["capped"] += 1
                    continue
                result = row["modes"][mode]
                count.update(
                    finished=1, sole_true=result["sole_true"], absent_singleton=result["absent_singleton"],
                    absent_any=result["absent_count"] > 0, select_and_forecast=(
                        result["sole_true"] and result["forecasts_present"]["qualifies"]
                    ),
                    correct=result["forecasts_present"]["correct"], errors=result["forecasts_present"]["errors"],
                    forecast_packets=result["forecasts_present"]["qualifies"],
                    complete_panels=result["forecasts_present"]["complete_panels"],
                    absent_correct=result["forecasts_absent"]["correct"],
                    absent_errors=result["forecasts_absent"]["errors"],
                    absent_forecast_packets=result["forecasts_absent"]["qualifies"],
                    truth_only_correct=result["truth_only_forecast"]["correct"],
                    truth_only_qualifies=result["truth_only_forecast"]["qualifies"],
                    surviving_local=sum(e["kind"] == "terminal" for e in result["legal_members"]),
                    surviving_rival=sum(e["kind"] == "rival" for e in result["legal_members"]),
                    **{k: row["replays"][k] for k in ("shared_memberships", "separate_memberships")
                       if k.startswith(mode)}
                )
            totals[inventory][mode] = dict(count)
    qualifies = all(
        stats["finished"] == 12 and stats["sole_true"] >= 9 and stats["absent_singleton"] <= 1
        and stats["forecast_packets"] >= 8
        for stats in (langs["shared"] for langs in totals.values())
    )
    toy_start = time.process_time()
    toys = toy_audit()
    output = {
        "qualifies_crib_prerequisite": qualifies, "totals": totals, "packets": rows, "tiny": toys,
        "tiny_cpu_seconds": time.process_time() - toy_start, "inputs": load(directory / "inputs.json"),
    }
    save(RESULT / "primary.json", output)
    print(json.dumps({"qualifies": qualifies, "totals": totals, "tiny": toys}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=(*STAGES, "run", "summarize", "toy"))
    parser.add_argument("--run", default="primary")
    parser.add_argument("--packet", nargs=2)
    args = parser.parse_args()
    assert args.run.isalnum()
    directory = BULK / args.run
    directory.mkdir(exist_ok=True)
    if args.packet:
        inventory, seed = args.packet[0], int(args.packet[1])
        assert (inventory, seed) in PACKETS
        try:
            stamped_stage(directory, args.stage, inventory, seed)
        except CpuCap:
            sys.exit(124)
    elif args.stage == "toy":
        print(dict(toy_audit()))
    elif args.stage == "summarize":
        summarize(directory)
    else:
        for stage in STAGES if args.stage == "run" else (args.stage,):
            run_stage(directory, stage)
        if args.stage == "run":
            summarize(directory)


if __name__ == "__main__":
    main()
