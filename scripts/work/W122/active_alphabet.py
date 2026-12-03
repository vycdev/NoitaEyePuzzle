#!/usr/bin/env python3
"""Certify rank-translation aliases limited to the used source alphabet."""

import itertools
import time

import model
import oracle
from run import BULK, ROOT, codes, file_pin, load, save, verified_menu


CAP = 60


def offsets(schedule, active, size):
    a, b, depth = schedule
    return tuple((a * p + b) % size - depth for p in active)


def sign_if_equivalent(left, right):
    if left == right:
        return 1
    if all(x == -y for x, y in zip(left, right)):
        return -1
    return 0


def interval_deck(original, planted, candidate, active_offsets, sign):
    original_depth, new_depth = planted[2], candidate[2]
    visible = [None] * len(original)
    start, stop = min(0, *active_offsets), max(0, *active_offsets)
    for offset in range(start, stop + 1):
        visible[new_depth + sign * offset] = original[original_depth + offset]
    return visible, stop - start + 1


def canonical_probe(schedules, active, size):
    signatures = {}
    for action in schedules:
        names, pattern = {}, []
        for letter in active:
            row, _ = oracle.trace([letter] * size, range(size), action)
            for value in row:
                pattern.append(names.setdefault(value, len(names)))
        signatures[action] = pattern
    return signatures


def toy_audit():
    menu = oracle.menu(5, 3, representatives=False)
    checks = 0
    for width in range(1, 4):
        for active in itertools.combinations(range(3), width):
            signatures = canonical_probe(menu, active, 5)
            for left, right in itertools.combinations_with_replacement(menu, 2):
                sign = sign_if_equivalent(offsets(left, active, 5), offsets(right, active, 5))
                assert bool(sign) == (signatures[left] == signatures[right])
                checks += 1
    return checks


def main():
    began, wall = time.process_time(), time.monotonic()
    parents = load(BULK / "forcing/prefix.sealed.json.gz")
    truths = load(BULK / "forcing/answers.json.gz")
    menus = {inventory: verified_menu(inventory) for inventory in model.SEEDS}
    probes = load(ROOT / "results/work/W122/probes.json")["multiple_survivor_replay"]
    fully_witnessed = {
        (row["seed"], tuple(row["schedule"]))
        for row in probes if row["natural_prefixes"][-1] == ["full", True]
    }
    results = []
    for packet, expected in zip(parents, truths):
        seed, inventory = packet["seed"], packet["inventory"]
        assert seed == expected["seed"]
        alphabet = model.ALPHABETS[inventory]
        bodies = codes(expected["bodies"], inventory)
        active = sorted({p for body in bodies for p in body})
        used_labels = {g for row in expected["cipher"] for g in row}
        assert len(active) >= 2
        planted = tuple(expected["schedule"])
        baseline = offsets(planted, active, model.SIZE)
        allowed = []
        for index, candidate in enumerate(menus[inventory]):
            if index % 256 == 0 and time.process_time() - began >= CAP:
                raise TimeoutError("Active-alphabet menu exceeded the CPU cap")
            equiv = sign_if_equivalent(baseline, offsets(candidate, active, model.SIZE))
            if equiv:
                allowed.append((candidate, equiv))
        assert (planted, 1) in allowed
        prefix_survivors = {tuple(record["schedule"]) for record in packet["candidates"]}
        assert {candidate for candidate, _ in allowed} <= prefix_survivors
        if len(used_labels) == model.SIZE:
            assert allowed == [(planted, 1)]
        if any(s == seed for s, _ in fully_witnessed):
            assert {candidate for candidate, _ in allowed} == {action for s, action in fully_witnessed if s == seed}
        rng = model.stream(seed, "alias-mixed")
        words = [[rng.choice(active) for _ in range(96)] for _ in range(32)]
        aliases = []
        for candidate, sign in allowed:
            equivalent, interval = interval_deck(expected["deck"], planted, candidate, baseline, sign)
            for text, cipher in zip(bodies, expected["cipher"]):
                assert oracle.trace(text, equivalent, candidate)[0] == cipher
            for word in words:
                assert oracle.trace(word, expected["deck"], planted)[0] == oracle.trace(word, equivalent, candidate)[0]
            remaining = set(range(len(alphabet))) - set(active)
            breakers = [
                alphabet[p] for p in sorted(remaining)
                if offsets(planted, [p], model.SIZE)[0] != sign * offsets(candidate, [p], model.SIZE)[0]
            ]
            aliases.append({"schedule": candidate, "sign": sign, "interval": interval, "breaking_letters": breakers})
        results.append({
            "seed": seed, "inventory": inventory, "cohort": packet["cohort"], "observed_labels": len(used_labels),
            "used_letters": "".join(alphabet[p] for p in active), "equivalent": aliases,
        })
    toys = toy_audit()
    save(ROOT / "results/work/W122/active_alphabet.json", {
        "packets": results, "toy_schedule_pairs": toys, "cpu_seconds": time.process_time() - began,
        "wall_seconds": time.monotonic() - wall, "code": file_pin(ROOT / "scripts/work/W122/active_alphabet.py"),
    })
    print([(p["seed"], len(p["equivalent"])) for p in results])


if __name__ == "__main__":
    main()
