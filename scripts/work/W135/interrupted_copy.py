"""Screen straight exact copies under shared one/two-slot gear advances."""

import json
import random
import time
from collections import defaultdict, deque
from itertools import product

import replay
from trial import ATLAS, CSV, GEAR, JSON, NOTE, RESULTS, SEED, WIDTH, atlas_rows, load_eyes, pin, utc, write_json
from wheel_cycles import numerical, symbolic

WINDOWS = (("P01",), ("P09", "P10"), ("P11", "P12", "P13", "P14"))
CAP = 50_000


def bits(mask):
    while mask:
        take = mask & -mask
        yield take.bit_length() - 1
        mask -= take


def phase_weights(gear, separation, modulus):
    size = len(gear)
    return [sum(gear[(p + i) % size] for i in range(separation)) % modulus for p in range(size)]


def relations(arrows, weights):
    size = len(weights)
    graph = defaultdict(set)
    allowed = {}
    for i, (a, b) in enumerate(arrows):
        for j in range(i + 1, len(arrows)):
            c, d = arrows[j]
            equality = (a, b) == (c, d) or (a == b and c == d)
            inequality = not equality and (a == c or b == d or (a == b) != (c == d))
            neighbors = j == i + 1
            if not (equality or inequality or neighbors):
                continue
            entries = [
                (p, q) for p, q in product(range(size), repeat=2)
                if (not neighbors or (q - p) % size in (1, 2))
                and (not equality or weights[p] == weights[q])
                and (not inequality or weights[p] != weights[q])
            ]
            allowed[i, j] = [sum(1 << q for p2, q in entries if p2 == p) for p in range(size)]
            allowed[j, i] = [sum(1 << p for p, q2 in entries if q2 == q) for q in range(size)]
            graph[i].add(j)
            graph[j].add(i)
    return graph, allowed


def propagate(domains, pending, graph, constraints):
    todo = deque(pending)
    while todo:
        a, b = todo.popleft()
        keep = domains[a]
        support = constraints[a, b]
        changed = sum(1 << phase for phase in bits(keep) if support[phase] & domains[b])
        if not changed:
            return False
        if changed != keep:
            domains[a] = changed
            todo.extend((c, a) for c in sorted(graph[a]) if c != b)
    return True


def independently_check(arrows, gear, separation, path, modulus):
    phase_a = path[0]
    phase_b = (phase_a + separation) % len(gear)
    delta = 0
    weighted = [(*arrows[0], delta)]
    for i, (current, following) in enumerate(zip(path, path[1:]), 1):
        assert phase_a == current
        advances = (following - current) % len(gear)
        assert advances in (1, 2)
        for _ in range(advances):
            delta = (delta + gear[phase_b] - gear[phase_a]) % modulus
            phase_a = (phase_a + 1) % len(gear)
            phase_b = (phase_b + 1) % len(gear)
        weighted.append((*arrows[i], delta))
    return numerical(weighted, modulus)[1] != 0


def screen(arrows, gear, separation, modulus, budget):
    weights = phase_weights(gear, separation, modulus)
    masks = {weight: sum(1 << p for p, w in enumerate(weights) if w == weight) for weight in set(weights)}
    graph, constraints = relations(arrows, weights)
    total = (1 << len(gear)) - 1
    domains = [total] * len(arrows)
    if not propagate(domains, constraints, graph, constraints):
        return "exhausted"
    pending = [domains]
    while pending:
        if budget[0] == 0:
            return "capped"
        budget[0] -= 1
        state = pending.pop()
        fixed = []
        for (a, b), domain in zip(arrows, state):
            weight = weights[(domain & -domain).bit_length() - 1]
            if not domain & ~masks[weight]:
                fixed.append((a, b, weight))
        if not symbolic(fixed, modulus)[1]:
            continue
        split = [i for i, domain in enumerate(state) if domain & (domain - 1)]
        if not split:
            witness = [domain.bit_length() - 1 for domain in state]
            assert independently_check(arrows, gear, separation, witness, modulus)
            return "admitted"
        target = min(split, key=lambda i: (bin(state[i]).count("1"), -len(graph[i]), i))
        for choice in reversed(list(bits(state[target]))):
            child = state.copy()
            child[target] = 1 << choice
            if propagate(child, [(k, target) for k in sorted(graph[target])], graph, constraints):
                pending.append(child)
    return "exhausted"


def brute(arrows, gear, separation, modulus):
    for start in range(len(gear)):
        for hops in product((1, 2), repeat=len(arrows) - 1):
            path = [start]
            for hop in hops:
                path.append((path[-1] + hop) % len(gear))
            if independently_check(arrows, gear, separation, path, modulus):
                return "admitted"
    return "exhausted"


def copied_arrows(rng, gear, modulus, length, separation):
    p = rng.randrange(len(gear))
    q = (p + separation) % len(gear)
    displacement_a, displacement_b = rng.randrange(modulus), rng.randrange(modulus)
    chart = rng.sample(range(modulus), modulus)
    out = []
    for i in range(length):
        letter = rng.randrange(modulus)
        out.append((chart[(letter + displacement_a) % modulus], chart[(letter + displacement_b) % modulus]))
        for _ in range(2 if i % 4 == 2 else 1):
            displacement_a += gear[p]
            displacement_b += gear[q]
            p, q = (p + 1) % len(gear), (q + 1) % len(gear)
    return out


def preflight():
    rng = random.Random(SEED)
    tiny_admitted = 0
    for i in range(96):
        gear = tuple(rng.choices(range(1, 6), k=5))
        length = 3 + i % 5
        d = i % len(gear)
        arrows = copied_arrows(rng, gear, 7, length, d)
        if i % 2:
            a, b = arrows[-1]
            arrows[-1] = (a, (b + 1) % 7)
        observed = screen(arrows, gear, d, 7, [CAP])
        assert observed == brute(arrows, gear, d, 7)
        if i % 2 == 0:
            assert observed == "admitted"
        tiny_admitted += observed == "admitted"
    for gear in (GEAR, GEAR[::-1]):
        for _ in range(8):
            separation = rng.randrange(17)
            arrows = copied_arrows(rng, gear, WIDTH, 34, separation)
            assert screen(arrows, gear, separation, WIDTH, [CAP]) == "admitted"
    return {"tiny_exhaustive_traces": 96, "tiny_admitted": tiny_admitted, "full_gear_copy_plants": 16}


def scan(raw, physical, book):
    by_id = {entry[0]: entry for entry in book}
    out = []
    for names in WINDOWS:
        coordinates = set()
        for name in names:
            _, a, left, b, right, length = by_id[name]
            coordinates.update((a, left + i, b, right + i) for i in range(length))
        ordered = sorted(coordinates)
        assert all((a, i + 1, b, j + 1) == second for (a, i, b, j), second in zip(ordered, ordered[1:]))
        arrows = [(raw[a][i + 1], raw[b][j + 1]) for a, i, b, j in ordered]
        assert arrows == [(physical[a][i + 1], physical[b][j + 1]) for a, i, b, j in ordered]
        for direction, gear in (("forward", GEAR), ("reverse", GEAR[::-1])):
            budget = [CAP]
            counts = dict.fromkeys(("admitted", "exhausted", "capped"), 0)
            for separation in range(len(gear)):
                outcome = screen(arrows, gear, separation, WIDTH, budget)
                counts[outcome] += 1
            out.append({"rows": names, "direction": direction, "cells": len(ordered),
                        "nodes": CAP - budget[0], **counts})
    return out


if __name__ == "__main__":
    start = utc()
    timer = time.perf_counter()
    protocol = NOTE.read_bytes().split(b"### Follow-up 9 protocol\n", 1)[1]
    protocol = protocol.split(b"\n### Follow-up 8 protocol\n", 1)[0].strip()
    controls = preflight()
    csv_bytes, json_bytes, atlas_bytes = CSV.read_bytes(), JSON.read_bytes(), ATLAS.read_bytes()
    raw, panels, _ = load_eyes(csv_bytes, json_bytes)
    physical = [replay.extract_geometry(replay.rendered_rows(panel)) for panel in panels]
    rows = scan(raw, physical, atlas_rows(atlas_bytes.decode()))
    result = {
        "command": "python3 -B scripts/work/W135/interrupted_copy.py",
        "start": start, "end": utc(), "elapsed_seconds": time.perf_counter() - timer,
        "protocol": pin(protocol), "controls": controls, "node_cap_per_direction_window": CAP,
        "results": rows,
    }
    print(json.dumps(write_json(RESULTS / "interrupted_copy.json", result), indent=2))
