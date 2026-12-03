#!/usr/bin/env python3
"""Separate affine insertion schedules with chosen repeating-letter probes."""

import itertools
import time
from collections import Counter

import model
import near_edit
import oracle
from run import BULK, ROOT, codes, file_pin, load, save, verified_menu


CAP = 120


def expected_period(p, schedule, size):
    a, b, depth = schedule
    return abs((a * p + b) % size - depth) + 1


def probe(p, deck, schedule):
    size = len(deck)
    observed, _ = oracle.trace([p] * size, deck, schedule)
    period = observed.index(observed[0], 1) if observed[0] in observed[1:] else size
    assert len(set(observed)) == period == expected_period(p, schedule, size)
    assert all(g == observed[i % period] for i, g in enumerate(observed))
    return period, set(observed)


def anchors(first, second, equal_side, size, n):
    """Reconstruct a, offset residues, and every span-compatible pivot cut."""
    s0, s1 = first - 1, (second - 1) * (1 if equal_side else -1)
    a = (s1 - s0) % size
    assert a
    if a > (size - 1) // 2:
        a = size - a
        s0, s1 = -s0, -s1
    candidates = []
    for k in range(size):
        b = (s0 + k) % size
        if (b - k, (a + b) % size - k) != (s0, s1):
            continue
        palette = {(a * p + b) % size for p in range(n)}
        if k not in palette and {0, size - 1} <= palette | {k}:
            candidates.append((a, b, k))
    return candidates


def balanced_letter(cuts, size, n):
    options = []
    for p in range(n):
        counts = Counter(expected_period(p, schedule, size) for schedule in cuts)
        options.append((max(counts.values()), p))
    largest, p = min(options)
    assert largest <= (len(cuts) + 1) // 2
    return p


def reconstruct(deck, original, n, by_signature):
    size = len(deck)
    q0, support0 = probe(0, deck, original)
    q1, support1 = probe(1, deck, original)
    overlap = support0 & support1
    assert overlap
    signature = q0, q1, len(overlap) > 1
    candidates = anchors(*signature, size, n)
    assert set(candidates) == by_signature[signature]
    assert original in candidates
    probes = 2
    for_split = []
    anchor_count = len(candidates)
    while len(candidates) > 1:
        p = balanced_letter(candidates, size, n)
        observed, _ = probe(p, deck, original)
        for_split.append(p)
        candidates = [s for s in candidates if expected_period(p, s, size) == observed]
        probes += 1
    assert candidates == [original]
    return probes, anchor_count, for_split


def signature_buckets(menu, size):
    roots = {}
    for schedule in menu:
        a, b, k = schedule
        same = (b - k) * ((a + b) % size - k) > 0
        signature = expected_period(0, schedule, size), expected_period(1, schedule, size), same
        roots.setdefault(signature, set()).add(schedule)
    return roots


def survivor_check(primary, answers, menus):
    cases = []
    for record, answer in zip(primary["packets"], answers):
        seed, inventory = record["seed"], record["inventory"]
        assert seed == answer["seed"]
        indices = record["arms"]["true"]["survivor_indices"]
        menu = menus[inventory]
        if len(indices) <= 1:
            continue
        full = codes(answer["bodies"], inventory)
        for index in indices:
            schedule = menu[index]
            virtual = [near_edit.full_track(row, schedule)[0] for row in full]
            holds = []
            for h in (24, 25, 32, 40, 64, "full"):
                cut = max(model.LENGTHS) if h == "full" else h
                wire = [row[:cut] for row in answer["cipher"]]
                found = oracle.scan([row[:cut] for row in full], wire, schedule, model.SIZE)
                assert found == near_edit.trace_certificate([row[:cut] for row in virtual], wire)
                holds.append((h, found[0] is None))
            root = signature_buckets(menu, model.SIZE)
            probes, _, choices = reconstruct(answer["deck"], schedule, len(model.ALPHABETS[inventory]), root)
            cases.append({
                "seed": seed, "schedule": schedule, "planted": schedule == tuple(answer["schedule"]),
                "natural_prefixes": holds, "chosen_probe_count": probes, "adaptive_letters": choices,
            })
    return cases


def main():
    began, wall = time.process_time(), time.monotonic()
    menus = {inventory: verified_menu(inventory) for inventory in model.SEEDS}
    out = {}
    for inventory, menu in menus.items():
        size = model.SIZE
        n = len(model.ALPHABETS[inventory])
        roots = signature_buckets(menu, size)
        probe_counts, cut_counts = Counter(), Counter()
        for i, original in enumerate(menu):
            if i % 256 == 0 and time.process_time() - began >= CAP:
                raise TimeoutError("Probe reconstruction exhausted its CPU cap")
            measured, cuts, _ = reconstruct(list(range(size)), original, n, roots)
            probe_counts[measured] += 1
            cut_counts[cuts] += 1
        out[inventory] = {"reconstructed": len(menu), "probe_counts": probe_counts, "anchor_cuts": cut_counts}
        print(inventory, out[inventory], flush=True)
    toy_menu = oracle.menu(5, 3)
    roots = signature_buckets(toy_menu, 5)
    toys = 0
    for deck in itertools.permutations(range(5)):
        for schedule in toy_menu:
            reconstruct(deck, schedule, 3, roots)
            toys += 1
    primary = load(ROOT / "results/work/W122/primary.json")
    checks = survivor_check(primary, load(BULK / "answers.json.gz"), menus)
    save(ROOT / "results/work/W122/probes.json", {
        "menus": out, "complete_toy_keys": toys, "multiple_survivor_replay": checks,
        "cpu_seconds": time.process_time() - began, "wall_seconds": time.monotonic() - wall,
        "code": file_pin(ROOT / "scripts/work/W122/probes.py"),
    })


if __name__ == "__main__":
    main()
