#!/usr/bin/env python3
"""Reproduce the W122 preparation, exact menu scan, and withholding stages."""

import argparse
import gzip
import hashlib
import json
import math
import time
from collections import Counter

import model
import oracle
import slots


ROOT = model.ROOT
BULK = ROOT / "generated/work_W122"
RESULT = ROOT / "results/work/W122/primary.json"
CPU_BUDGET = 1200


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n").encode()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def file_pin(path):
    return {"bytes": path.stat().st_size, "sha256": sha(path)}


def save(path, data):
    raw = json_bytes(data)
    if path.suffix == ".gz":
        raw = gzip.compress(raw, mtime=0)
    with path.open("xb") as target:
        target.write(raw)


def load(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def codes(cribs, inventory):
    alphabet = model.ALPHABETS[inventory]
    return [[alphabet.index(ch) for ch in row] for row in cribs]


def verified_menu(inventory):
    n = len(model.ALPHABETS[inventory])
    menu = model.eligible(n)
    assert menu == oracle.menu(model.SIZE, n)
    mirrored = {(model.SIZE - a, model.SIZE - 1 - b, model.SIZE - 1 - k) for a, b, k in menu}
    assert set(menu) | mirrored == set(oracle.menu(model.SIZE, n, representatives=False))
    return menu


def prepare(directory):
    sources, packets, hold, truth = {}, [], [], []
    for inventory, cohort in model.SEEDS.items():
        verse = model.Verse(inventory)
        sources[inventory] = verse.source
        menu = verified_menu(inventory)
        for seed in cohort:
            packet, withheld, answers = model.plant_packet(verse, inventory, seed, menu)
            packets.append(packet)
            hold.append(withheld)
            truth.append(answers)
    exact_sources = [
        "scripts/tier1_affine_rank_insertion.py", "scripts/tier1_insertion_crib_projection.py",
        "scripts/work/W122/model.py", "scripts/work/W122/oracle.py",
        "scripts/work/W122/slots.py", "scripts/work/W122/run.py",
    ]
    protocol = (ROOT / "notes/work/WORK_W122.md").read_text(encoding="utf-8")
    fixed_text = protocol.split("## Test as fixed before running\n", 1)[1].split("\n## What was run\n", 1)[0]
    save(directory / "inputs.json", {
        "books": sources,
        "code": {path: file_pin(ROOT / path) for path in exact_sources},
        "fixed_test_sha256": hashlib.sha256(fixed_text.encode()).hexdigest(),
    })
    save(directory / "prefix.json.gz", packets)
    save(directory / "hold-cipher.json.gz", hold)
    save(directory / "answers.json.gz", truth)


def scan_menu(cribs, cipher, menu, inventory, began):
    n = len(model.ALPHABETS[inventory])
    rejections, survivors = [], []
    for index, schedule in enumerate(menu):
        if index % 256 == 0 and time.process_time() - began >= CPU_BUDGET:
            raise TimeoutError("Primary menu and literal replay CPU budget exhausted")
        found = slots.scan(cribs, cipher, schedule, model.SIZE, n)
        assert found == oracle.scan(cribs, cipher, schedule, model.SIZE), (schedule, found)
        conflict, bindings = found
        if conflict is not None:
            rejections.append((index, *conflict))
        else:
            survivors.append((index, bindings))
    return {"rejections": rejections, "survivors": survivors}


def scan(directory):
    began, wall = time.process_time(), time.monotonic()
    packets = load(directory / "prefix.json.gz")
    menus = {inventory: verified_menu(inventory) for inventory in model.SEEDS}
    records = []
    for packet in packets:
        inventory, seed = packet["inventory"], packet["seed"]
        record = {"seed": seed, "arms": {}}
        for arm in model.ARMS:
            arm_start = time.process_time()
            record["arms"][arm] = scan_menu(
                codes(packet["cribs"][arm], inventory), packet["cipher"], menus[inventory], inventory, began
            )
            arm_time = time.process_time() - arm_start
            print(seed, arm, f"{arm_time:.3f} CPU s", flush=True)
        records.append(record)
    assert time.process_time() - began < CPU_BUDGET
    save(directory / "scan.sealed.json.gz", records)
    save(directory / "scan.receipt.json", {
        "cpu_seconds": time.process_time() - began,
        "wall_seconds": time.monotonic() - wall,
        "prefix": file_pin(directory / "prefix.json.gz"),
        "certificates": file_pin(directory / "scan.sealed.json.gz"),
        "menu_sha256": {inventory: hashlib.sha256(json_bytes(menu)).hexdigest() for inventory, menu in menus.items()},
    })


def consensus(projections, width, body_count):
    result = [[None] * width for _ in range(body_count)]
    if not projections:
        return result
    for body, sample in enumerate(projections[0]):
        for i, p in enumerate(sample):
            if p is not None and all(rows[body][i] == p for rows in projections[1:]):
                result[body][i] = p
    return result


def predict(directory):
    packets = load(directory / "prefix.json.gz")
    holds = load(directory / "hold-cipher.json.gz")
    sealed = load(directory / "scan.sealed.json.gz")
    receipt = load(directory / "scan.receipt.json")
    assert receipt["certificates"] == file_pin(directory / "scan.sealed.json.gz")
    assert receipt["prefix"] == file_pin(directory / "prefix.json.gz")
    menus = {inventory: model.eligible(len(model.ALPHABETS[inventory])) for inventory in model.SEEDS}
    records = []
    for packet, hold, scan_record in zip(packets, holds, sealed):
        inventory, seed = packet["inventory"], packet["seed"]
        assert seed == hold["seed"] == scan_record["seed"]
        n = len(model.ALPHABETS[inventory])
        record = {"seed": seed, "arms": {}}
        for arm in model.ARMS:
            cribs = codes(packet["cribs"][arm], inventory)
            projected = []
            for index, bindings in scan_record["arms"][arm]["survivors"]:
                schedule = menus[inventory][index]
                args = (cribs, hold["cipher"], schedule, bindings, model.SIZE, n)
                found = slots.project(*args)
                assert found == oracle.project(*args), (seed, arm, schedule)
                projected.append((index, found))
            record["arms"][arm] = {
                "by_schedule": projected,
                "consensus": consensus([p for _, p in projected], model.HOLD, len(model.NAMES)),
            }
        records.append(record)
    path = directory / "predictions.sealed.json.gz"
    save(path, records)
    save(directory / "predictions.receipt.json", {
        "predictions": file_pin(path), "scan": receipt["certificates"],
        "hold_cipher": file_pin(directory / "hold-cipher.json.gz"),
    })


def projection_score(rows, withheld, alphabet):
    counts = Counter(covered=0, correct=0)
    by_clock = [0] * model.HOLD
    display = []
    for row, expected in zip(rows, withheld):
        display.append("".join("·" if p is None else alphabet[p] for p in row))
        for i, p in enumerate(row):
            if p is not None:
                counts["covered"] += 1
                counts["correct"] += alphabet[p] == expected[i]
                by_clock[i] += 1
    return {**counts, "by_clock": by_clock, "rows": display}


def score(directory, result):
    packets = load(directory / "prefix.json.gz")
    sealed = load(directory / "scan.sealed.json.gz")
    forecasts = load(directory / "predictions.sealed.json.gz")
    answer = load(directory / "answers.json.gz")
    scan_receipt = load(directory / "scan.receipt.json")
    forecast_receipt = load(directory / "predictions.receipt.json")
    assert scan_receipt["certificates"] == file_pin(directory / "scan.sealed.json.gz") == forecast_receipt["scan"]
    assert forecast_receipt["predictions"] == file_pin(directory / "predictions.sealed.json.gz")
    menus = {inventory: model.eligible(len(model.ALPHABETS[inventory])) for inventory in model.SEEDS}
    rows = []
    for packet, scan_record, forecast, expected in zip(packets, sealed, forecasts, answer):
        seed, inventory = packet["seed"], packet["inventory"]
        assert seed == scan_record["seed"] == forecast["seed"] == expected["seed"]
        alphabet, menu = model.ALPHABETS[inventory], menus[inventory]
        schedule = tuple(expected["schedule"])
        planted = menu.index(schedule)
        a, b, k = schedule
        mirror = (model.SIZE - a, model.SIZE - 1 - b, model.SIZE - 1 - k)
        body_codes = codes(expected["bodies"], inventory)
        for body, wire in zip(body_codes, expected["cipher"]):
            assert oracle.trace(body, expected["deck"], schedule)[0] == wire
            assert oracle.trace(body, expected["deck"][::-1], mirror)[0] == wire
        withheld = [row[model.CRIB:model.CRIB + model.HOLD] for row in expected["bodies"]]
        bound = len({c for row in packet["cipher"] for c in row})
        row = {
            "seed": seed,
            "inventory": inventory,
            "menu": len(menu),
            "logical_menu": 2 * len(menu),
            "planted_schedule": schedule,
            "plant_index": planted,
            "attempts": expected["attempts"],
            "eligible_swaps": expected["eligible_swaps"],
            "swap_choice": expected["swap_choice"],
            "prefix_labels": bound,
            "full_body_labels": len({c for row in expected["cipher"] for c in row}),
            "deck_completions_per_survivor": str(math.factorial(model.SIZE - bound)),
            "arms": {},
        }
        for arm in model.ARMS:
            census, projection = scan_record["arms"][arm], forecast["arms"][arm]
            survivors = census["survivors"]
            rejected = census["rejections"]
            assert len(survivors) + len(rejected) == len(menu)
            assert all(len(binding) == bound for _, binding in survivors)
            row["arms"][arm] = {
                "representatives": len(survivors),
                "logical_schedules": 2 * len(survivors),
                "survivor_indices": [i for i, _ in survivors],
                "planted_survives": any(i == planted for i, _ in survivors),
                "difference_cells": sum(
                    x != y for crib, correct in zip(packet["cribs"][arm], packet["cribs"]["true"])
                    for x, y in zip(crib, correct)
                ),
                "conflicts_by_direction": dict(Counter(kind for _, _, _, kind in rejected)),
                "cross_body_first_conflicts": sum(
                    x // model.CRIB != y // model.CRIB for _, x, y, _ in rejected
                ),
                "consensus": projection_score(projection["consensus"], withheld, alphabet),
            }
            if arm == "true" and row["arms"][arm]["planted_survives"]:
                truth_projection = dict(projection["by_schedule"])[planted]
                row["true_schedule_projection"] = projection_score(truth_projection, withheld, alphabet)
        rows.append(row)
    true = sum(row["arms"]["true"]["planted_survives"] for row in rows)
    narrow = sum(100 * row["arms"]["true"]["representatives"] <= row["menu"] for row in rows)
    wrong = {arm: sum(bool(row["arms"][arm]["representatives"]) for row in rows) for arm in model.ARMS[1:]}
    verdict = true == 8 and narrow >= 6 and all(count <= 1 for count in wrong.values())
    save(result, {
        "qualifies": verdict, "planted_survives": true, "at_most_one_percent": narrow,
        "wrong_crib_packets_with_survivor": wrong, "packets": rows, "toy": oracle.check_toys(),
        "scan": scan_receipt, "predictions": forecast_receipt, "inputs": load(directory / "inputs.json"),
        "bulk": {
            name: file_pin(directory / name) for name in (
                "prefix.json.gz", "hold-cipher.json.gz", "answers.json.gz",
                "scan.sealed.json.gz", "predictions.sealed.json.gz",
            )
        },
    })
    print(json.dumps({"qualifies": verdict, "true": true, "narrow": narrow, "controls": wrong}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "scan", "predict", "score"))
    parser.add_argument("--directory", type=type(BULK), default=BULK)
    parser.add_argument("--result", type=type(RESULT), default=RESULT)
    args = parser.parse_args()
    args.directory.mkdir(parents=True, exist_ok=True)
    if args.stage == "score":
        score(args.directory, args.result)
    else:
        {"prepare": prepare, "scan": scan, "predict": predict}[args.stage](args.directory)
