#!/usr/bin/env python3
"""Seal and evaluate forced continuation on the next eight synthetic cells."""

import argparse
import itertools
import random
import time
from collections import Counter

import force
import model
import oracle
import slots
from run import BULK, ROOT, codes, consensus, file_pin, load, projection_score, save, verified_menu


WORK = BULK / "forcing"
CAP = 120
STRATEGIES = ("crib_only", "independent", "joint")


def prepare():
    parents = load(BULK / "prefix.json.gz")
    holds = load(BULK / "hold-cipher.json.gz")
    truths = load(BULK / "answers.json.gz")
    indices = [
        {"seed": row["seed"], "indices": row["arms"]["true"]["survivor_indices"]}
        for row in load(ROOT / "results/work/W122/primary.json")["packets"]
    ]
    near_edit = load(ROOT / "results/work/W122/near_edit.json")
    assert near_edit["fresh_inputs"] == file_pin(BULK / "near-fresh.json.gz")
    fresh = load(BULK / "near-fresh.json.gz")
    parents.extend(packet for packet, _, _ in fresh)
    holds.extend(hold for _, hold, _ in fresh)
    truths.extend(truth for _, _, truth in fresh)
    indices.extend(near_edit["fresh_prefix_survivors"])
    menus = {inventory: verified_menu(inventory) for inventory in model.SEEDS}
    sealed = []
    for i, (packet, index_set) in enumerate(zip(parents, indices)):
        seed, inventory = packet["seed"], packet["inventory"]
        assert seed == index_set["seed"]
        cribs = codes(packet["cribs"]["true"], inventory)
        candidates = []
        for index in index_set["indices"]:
            schedule = menus[inventory][index]
            conflict, bindings = oracle.scan(cribs, packet["cipher"], schedule, model.SIZE)
            assert conflict is None
            candidates.append({"schedule": schedule, "bindings": bindings})
        sealed.append({
            "seed": seed, "inventory": inventory, "cohort": "primary" if i < 8 else "range_matched",
            "cribs": cribs, "prefix_cipher": packet["cipher"], "candidates": candidates,
        })
    WORK.mkdir(exist_ok=True)
    save(WORK / "prefix.sealed.json.gz", sealed)
    save(WORK / "next-cipher.json.gz", holds)
    save(WORK / "answers.json.gz", truths)
    save(WORK / "prefix.receipt.json", file_pin(WORK / "prefix.sealed.json.gz"))


def pad(rows, width):
    return [row + [None] * (width - len(row)) for row in rows]


def strategy_output(cribs, ciphertext, candidate, n):
    schedule, bindings = candidate["schedule"], candidate["bindings"]
    args = (schedule, bindings, model.SIZE, n)
    known = slots.project(cribs, ciphertext, *args)
    assert known == oracle.project(cribs, ciphertext, *args)
    independent = [force.verified([row], [wire], *args) for row, wire in zip(cribs, ciphertext)]
    joint = force.verified(cribs, ciphertext, *args)
    width = len(ciphertext[0])
    return {
        "crib_only": {"rows": known, "possible": True},
        "independent": {
            "rows": pad([p[1][0] for p in independent], width),
            "possible": all(p[0] in ("stalled", "complete") for p in independent),
            "physical_replays": independent,
        },
        "joint": {
            "rows": pad(joint[1], width), "possible": joint[0] in ("stalled", "complete"),
            "physical_replay": joint,
        },
    }


def predict():
    began = time.process_time()
    prefix = WORK / "prefix.sealed.json.gz"
    assert load(WORK / "prefix.receipt.json") == file_pin(prefix)
    records = []
    for packet, hold in zip(load(prefix), load(WORK / "next-cipher.json.gz")):
        seed = packet["seed"]
        assert seed == hold["seed"]
        n = len(model.ALPHABETS[packet["inventory"]])
        forecasts = []
        for candidate in packet["candidates"]:
            outputs = strategy_output(packet["cribs"], hold["cipher"], candidate, n)
            forecasts.append({"schedule": candidate["schedule"], "outputs": outputs})
        predictions = {
            method: consensus(
                [p["outputs"][method]["rows"] for p in forecasts if p["outputs"][method]["possible"]],
                model.HOLD, len(model.NAMES),
            )
            for method in STRATEGIES
        }
        records.append({"seed": seed, "forecasts": forecasts, "consensus": predictions})
        if time.process_time() - began >= CAP:
            raise TimeoutError("Continuation inference exhausted the CPU cap")
    save(WORK / "forecasts.sealed.json.gz", records)
    save(WORK / "forecast.receipt.json", {
        "prefix": file_pin(prefix), "next_cipher": file_pin(WORK / "next-cipher.json.gz"),
        "forecasts": file_pin(WORK / "forecasts.sealed.json.gz"),
        "cpu_seconds": time.process_time() - began,
    })


def toy_audit():
    matrix_cases = 0
    for masks in itertools.product(range(16), repeat=3):
        domains = dict(enumerate(masks))
        brute = [seq for seq in itertools.permutations(range(4), 3)
                 if all((1 << slot) & masks[g] for g, slot in enumerate(seq))]
        expected = {g: sum(1 << slot for slot in {seq[g] for seq in brute}) for g in domains} if brute else None
        assert force.hall(domains) == force.by_matching(domains) == expected
        matrix_cases += 1
    size, n = 5, 3
    decks = list(itertools.permutations(range(size)))
    menu = oracle.menu(size, n)
    counts = Counter(domain_matrices=matrix_cases)
    for seed in range(122800, 122832):
        rng = random.Random(seed)
        planted = rng.choice(menu)
        deck = rng.choice(decks)
        root = [rng.randrange(n) for _ in range(2)]
        bodies = [root + [p] + [rng.randrange(n) for _ in range(6)] for p in range(n)]
        cipher = [oracle.trace(body, deck, planted)[0] for body in bodies]
        width = 4
        cribs = [row[:width] for row in bodies]
        opening = [row[:width] for row in cipher]
        following = [row[width:] for row in cipher]
        changed = [row.copy() for row in cribs]
        changed[0][-1] = (changed[0][-1] + 1) % n
        for arm in (cribs, changed):
            for schedule in menu:
                conflict, bindings = oracle.scan(arm, opening, schedule, size)
                if conflict is not None:
                    continue
                status, forecasts, learned, _ = force.verified(arm, following, schedule, bindings, size, n)
                counts["prefix_feasible_schedules"] += 1
                exact = 0
                for key in decks:
                    if not all(key[slot] == glyph for slot, glyph, _ in bindings):
                        continue
                    counts["prefix_feasible_keys"] += 1
                    decoded = [oracle.decode_toy(row, extra, schedule, key, n) for row, extra in zip(arm, following)]
                    if not all(len(text) == len(extra) for text, extra in zip(decoded, following)):
                        continue
                    exact += 1
                    counts["extension_feasible_keys"] += 1
                    assert status in ("complete", "stalled")
                    assert all(key[slot] == glyph for glyph, slot in learned)
                    for prediction, text in zip(forecasts, decoded):
                        assert prediction == text[:len(prediction)]
                        counts["validated_tokens"] += len(prediction)
                if status == "complete":
                    assert exact
                counts[status] += 1
    return counts


def score():
    began = time.process_time()
    receipt = load(WORK / "forecast.receipt.json")
    pairs = {
        "prefix": "prefix.sealed.json.gz",
        "next_cipher": "next-cipher.json.gz",
        "forecasts": "forecasts.sealed.json.gz",
    }
    assert all(receipt[key] == file_pin(WORK / path) for key, path in pairs.items())
    parents, holds, forecasts = [load(WORK / path) for path in pairs.values()]
    primary = {row["seed"]: row for row in load(ROOT / "results/work/W122/primary.json")["packets"]}
    totals, results = {}, []
    for packet, hold, forecast, answer in zip(parents, holds, forecasts, load(WORK / "answers.json.gz")):
        seed, inventory = packet["seed"], packet["inventory"]
        assert seed == hold["seed"] == forecast["seed"] == answer["seed"]
        alphabet = model.ALPHABETS[inventory]
        withheld = [body[model.CRIB:model.CRIB + model.HOLD] for body in answer["bodies"]]
        for crib, extra, prefix_wire, tail_wire in zip(
            packet["cribs"], codes(withheld, inventory), packet["prefix_cipher"], hold["cipher"]
        ):
            assert oracle.trace(crib + extra, answer["deck"], answer["schedule"])[0] == prefix_wire + tail_wire
        plant = next(p for p in forecast["forecasts"] if p["schedule"] == answer["schedule"])
        assert plant["outputs"]["independent"]["possible"] and plant["outputs"]["joint"]["possible"]
        learned = plant["outputs"]["joint"]["physical_replay"][2]
        assert all(answer["deck"][slot] == glyph for glyph, slot in learned)
        for replay in plant["outputs"]["independent"]["physical_replays"]:
            assert all(answer["deck"][slot] == glyph for glyph, slot in replay[2])
        row = {"seed": seed, "cohort": packet["cohort"], "new_joint_bindings": len(learned), "methods": {}}
        cohort = totals.setdefault(packet["cohort"], {method: Counter() for method in STRATEGIES})
        for strategy in STRATEGIES:
            scored = projection_score(forecast["consensus"][strategy], withheld, alphabet)
            assert scored["correct"] == scored["covered"]
            if strategy == "crib_only" and seed in primary:
                assert scored == primary[seed]["arms"]["true"]["consensus"]
            scored["remaining_schedules"] = sum(p["outputs"][strategy]["possible"] for p in forecast["forecasts"])
            cohort[strategy].update(covered=scored["covered"], correct=scored["correct"], possible_cells=72)
            row["methods"][strategy] = scored
        results.append(row)
    material = {
        name: 10 * (stats["joint"]["covered"] - stats["crib_only"]["covered"]) >= stats["joint"]["possible_cells"]
        for name, stats in totals.items()
    }
    toys = toy_audit()
    save(ROOT / "results/work/W122/continuation.json", {
        "cohorts": totals, "material_gain": material, "packets": results, "toy": toys,
        "seal": receipt, "score_cpu_seconds": time.process_time() - began,
        "code": {name: file_pin(ROOT / "scripts/work/W122" / name) for name in ("continuation.py", "force.py")},
    })
    print(totals, material, toys)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "predict", "score"))
    operation = parser.parse_args()
    {"prepare": prepare, "predict": predict, "score": score}[operation.stage]()
