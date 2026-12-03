#!/usr/bin/env python3
"""Reproduce the fixed nine-token short-crib confirmation."""

import argparse
import hashlib
import time
from collections import Counter

import model
import oracle
import slots
from run import BULK, ROOT, codes, file_pin, json_bytes, load, save, verified_menu


WORK = BULK / "short"
RANGES = {"EN27": range(123000, 123256), "FI30": range(123300, 123556)}
GROUPS = ((0, 1, 2), (3,), (4, 6, 7, 8), (5,))
PARENT = (2, 5, 5, 5)
WIDTH = 9
CAP = 350
NULL_ARMS = ("natural9", "typo9")
ARMS = ("shared9", "separate9", "single24", *NULL_ARMS)


def controls(verse, cribs, seed):
    natural, typo = list(cribs), list(cribs)
    rng = model.stream(seed, "short-natural")
    for group, fork in zip(GROUPS, PARENT):
        prefix = cribs[group[0]][:fork + 1]
        tail, _ = verse.draw(prefix, WIDTH - len(prefix), rng, different=cribs[group[0]][len(prefix):])
        for body in group:
            natural[body] = prefix + tail
    rng = model.stream(seed, "short-typo")
    group = rng.choice(GROUPS)
    old = cribs[group[0]][-1]
    new = rng.choice([ch for ch in verse.alphabet if ch != old])
    for body in group:
        typo[body] = typo[body][:-1] + new
    model.check_tree(natural, clipped=True)
    model.check_tree(typo, clipped=True)
    return natural, typo, group


def prepare():
    began = time.process_time()
    parents, answers, proposals = [], [], {}
    menus = {inventory: verified_menu(inventory) for inventory in RANGES}
    for inventory, seeds in RANGES.items():
        verse = model.Verse(inventory)
        accepted = 0
        draws = []
        for seed in seeds:
            if time.process_time() - began >= CAP:
                raise TimeoutError("Short-crib preparation budget exhausted")
            packet, _, answer = model.plant_packet(verse, inventory, seed, menus[inventory])
            if not all(len(row) == n for row, n in zip(answer["cipher"], model.LENGTHS)):
                raise ValueError(f"Synthetic body length mismatch in {seed}")
            distinct = len({c for row in answer["cipher"] for c in row})
            draws.append((seed, distinct))
            if distinct != model.SIZE:
                continue
            cribs = [row[:WIDTH] for row in packet["cribs"]["true"]]
            assert len({row[:d] for row in cribs for d in range(1, WIDTH + 1)}) == model.CRIB
            natural, typo, group = controls(verse, cribs, seed)
            parents.append({
                "seed": seed, "inventory": inventory, "short_cipher": [row[:WIDTH] for row in packet["cipher"]],
                "cribs": {"shared9": cribs, "natural9": natural, "typo9": typo},
                "single24": packet["cribs"]["true"][0], "single_cipher": packet["cipher"][0],
                "natural_distinct_edits": sum(a != b for i, *_ in GROUPS for a, b in zip(cribs[i], natural[i])),
                "typo_group": group,
            })
            answers.append({"seed": seed, "schedule": answer["schedule"]})
            accepted += 1
            if accepted == 16:
                break
        assert accepted == 16, (inventory, "Did not reach 16 plants using all 83 labels")
        proposals[inventory] = draws
    WORK.mkdir(exist_ok=True)
    save(WORK / "prefix.json.gz", parents)
    save(WORK / "answers.json.gz", answers)
    save(WORK / "prepare.receipt.json", {
        "prefix": file_pin(WORK / "prefix.json.gz"),
        "range_draws": proposals, "cpu_seconds": time.process_time() - began,
    })


def confirmed_fit(cribs, cipher, schedule, n):
    main = slots.scan(cribs, cipher, schedule, model.SIZE, n)
    assert main == oracle.scan(cribs, cipher, schedule, model.SIZE)
    return main[0] is None


def scan():
    began, wall = time.process_time(), time.monotonic()
    prepared = load(WORK / "prepare.receipt.json")
    parents = load(WORK / "prefix.json.gz")
    assert prepared["prefix"] == file_pin(WORK / "prefix.json.gz")
    menus = {inventory: verified_menu(inventory) for inventory in RANGES}
    records = []
    for packet in parents:
        seed, inventory = packet["seed"], packet["inventory"]
        menu = menus[inventory]
        n = len(model.ALPHABETS[inventory])
        representatives = [group[0] for group in GROUPS]
        short_wire = [packet["short_cipher"][i] for i in representatives]
        arms = {}
        for name, rows in packet["cribs"].items():
            arms[name] = (codes([rows[i] for i in representatives], inventory), short_wire)
            for group in GROUPS:
                assert all(rows[group[0]] == rows[i] for i in group)
                assert all(packet["short_cipher"][group[0]] == packet["short_cipher"][i] for i in group)
        arms["single24"] = codes([packet["single24"]], inventory), [packet["single_cipher"]]
        surviving = {name: [] for name in ARMS}
        local_replays = 0
        true_cribs, true_cipher = arms["shared9"]
        for index, schedule in enumerate(menu):
            if index % 256 == 0 and time.process_time() - began + prepared["cpu_seconds"] >= CAP:
                raise TimeoutError("Short-crib aggregate budget exhausted")
            fitted_shared = False
            for name, (cribs, wire) in arms.items():
                if confirmed_fit(cribs, wire, schedule, n):
                    surviving[name].append(index)
                    fitted_shared |= name == "shared9"
            fitted_separate = fitted_shared
            if not fitted_shared:
                fitted_separate = True
                for crib, row in zip(true_cribs, true_cipher):
                    local_replays += 1
                    if not confirmed_fit([crib], [row], schedule, n):
                        fitted_separate = False
                        break
            if fitted_separate:
                surviving["separate9"].append(index)
        records.append({
            "seed": seed, "inventory": inventory, "menu": len(menu), "surviving": surviving,
            "local_replays": local_replays,
            "natural_distinct_edits": packet["natural_distinct_edits"], "typo_group": packet["typo_group"],
        })
        print(seed, {name: len(indices) for name, indices in surviving.items()}, flush=True)
    save(WORK / "survivors.sealed.json.gz", records)
    save(WORK / "scan.receipt.json", {
        "survivors": file_pin(WORK / "survivors.sealed.json.gz"),
        "cpu_seconds": time.process_time() - began, "wall_seconds": time.monotonic() - wall,
    })


def score():
    receipt = load(WORK / "scan.receipt.json")
    assert receipt["survivors"] == file_pin(WORK / "survivors.sealed.json.gz")
    answers = load(WORK / "answers.json.gz")
    sealed = load(WORK / "survivors.sealed.json.gz")
    menus = {inventory: verified_menu(inventory) for inventory in RANGES}
    records = []
    qualification = Counter(planted=0, narrows=0, natural9=0, typo9=0)
    contrast = Counter()
    for expected, row in zip(answers, sealed):
        assert expected["seed"] == row["seed"]
        plant = menus[row["inventory"]].index(tuple(expected["schedule"]))
        counts = {arm: len(found) for arm, found in row["surviving"].items()}
        assert set(row["surviving"]["shared9"]) <= set(row["surviving"]["separate9"])
        plant_survives = all(plant in row["surviving"][arm] for arm in ("shared9", "separate9", "single24"))
        qualification["planted"] += plant_survives
        qualification["narrows"] += counts["shared9"] * 100 <= row["menu"]
        for arm in NULL_ARMS:
            qualification[arm] += counts[arm] > 0
        diff = counts["shared9"] - counts["single24"]
        contrast["shared9_fewer" if diff < 0 else "single24_fewer" if diff > 0 else "tie"] += 1
        records.append({
            "seed": row["seed"], "inventory": row["inventory"], "counts": counts, "menu": row["menu"],
            "planted_survives": plant_survives, "plant_index": plant, "local_replays": row["local_replays"],
            "natural_distinct_edits": row["natural_distinct_edits"], "typo_group": row["typo_group"],
            "survivor_index_sha256": {a: hashlib.sha256(json_bytes(x)).hexdigest() for a, x in row["surviving"].items()},
        })
    qualifies = qualification["planted"] == 32 and qualification["narrows"] >= 28 and all(
        qualification[arm] <= 4 for arm in NULL_ARMS
    )
    save(ROOT / "results/work/W122/short_crib.json", {
        "qualifies": qualifies, "score": qualification, "contrast": contrast, "packets": records,
        "preparation": load(WORK / "prepare.receipt.json"), "scan": receipt,
        "code": file_pin(ROOT / "scripts/work/W122/short_crib.py"),
    })
    print(qualifies, qualification, contrast)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "scan", "score"))
    stage = parser.parse_args().stage
    {"prepare": prepare, "scan": scan, "score": score}[stage]()
