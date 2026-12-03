"""Check whether the straight W175 copy obstructions survive synchronized skips."""

from collections import defaultdict, deque
from itertools import product
import json
import random
import time

import screen
from interrupted_copy import brute, copied_arrows, independently_check, phase_weights, propagate, relations
from wheel_cycles import symbolic

WINDOWS = (("P01",), ("P09", "P10"), ("P11", "P12", "P13", "P14"))
CAP = 20_000
CPU_CAP = 420
SEED = screen.SEED + 500


def chronological_search(arrows, schedule, separation, modulus, deadline, cap=CAP):
    size = len(schedule)
    all_phases = (1 << size) - 1
    total = len(arrows)
    weights = [sum(schedule[(p + i) % size] for i in range(separation)) % modulus
               for p in range(size)]
    followers = [tuple((p + hop) % size for hop in (1, 2)) for p in range(size)]
    # For each separation in cells, list phases reachable by a sequence of one/two advances.
    reach = [[sum(1 << q for q in {(p + step) % size for step in range(delta, 2 * delta + 1)})
              for delta in range(total)] for p in range(size)]
    agree = [sum(1 << q for q, other in enumerate(weights) if w == other) for w in weights]
    graph = defaultdict(list)
    support = {}
    for i, (a, b) in enumerate(arrows):
        for j in range(i + 1, total):
            c, d = arrows[j]
            equal = (a, b) == (c, d) or (a == b and c == d)
            unequal = not equal and (a == c or b == d or (a == b) != (c == d))
            if not (equal or unequal or j == i + 1):
                continue
            forward, backward = [], [0] * size
            for p in range(size):
                allowed = reach[p][1] if j == i + 1 else all_phases
                if equal:
                    allowed &= agree[p]
                if unequal:
                    allowed &= all_phases ^ agree[p]
                forward.append(allowed)
                for q in range(size):
                    if (1 << q) & allowed:
                        backward[q] |= 1 << p
            support[i, j], support[j, i] = forward, backward
            graph[i].append(j)
            graph[j].append(i)
    path, edges = [], []
    nodes = 0

    def propagate(domains, pending):
        while pending:
            p, q = pending.popleft()
            keep = domains[p]
            row = support[p, q]
            output = 0
            while keep:
                bit = keep & -keep
                keep ^= bit
                if row[bit.bit_length() - 1] & domains[q]:
                    output |= bit
            if not output:
                return False
            if output != domains[p]:
                domains[p] = output
                pending.extend((neighbor, p) for neighbor in graph[p] if neighbor != q)
        return True

    def visit(phase, suffix_domains):
        nonlocal nodes
        nodes += 1
        if nodes > cap or time.process_time() >= deadline:
            raise TimeoutError
        depth = len(path)
        # Propagate the next chronological choice before considering the next position.
        future = suffix_domains.copy()
        future[depth] = 1 << phase
        pending = deque((q, depth) for q in graph[depth])
        for j in range(depth + 1, total):
            reached = future[j] & reach[phase][j - depth]
            if not reached:
                return False
            if reached != future[j]:
                future[j] = reached
                pending.extend((p, j) for p in graph[j])
        if not propagate(future, pending):
            return False
        path.append(phase)
        edges.append((*arrows[depth], weights[phase]))
        forced = edges.copy()
        for arrow, domain in zip(arrows[depth + 1:], future[depth + 1:]):
            first = (domain & -domain).bit_length() - 1
            if domain & ~agree[first] == 0:
                forced.append((*arrow, weights[first]))
        if symbolic(forced, modulus)[1]:
            if len(path) == total:
                assert independently_check(arrows, schedule, separation, path, modulus)
                return True
            for q in followers[phase]:
                if (1 << q) & future[depth + 1] and visit(q, future):
                    return True
        edges.pop()
        path.pop()
        return False

    try:
        domains = [all_phases] * total
        feasible = propagate(domains, deque(support)) and any(
            visit(p, domains) for p in range(size) if domains[0] & (1 << p)
        )
    except TimeoutError:
        return "capped", min(nodes, cap), None
    return ("admitted" if feasible else "exhausted"), nodes, tuple(path) if feasible else None


def remaining_phases(domain):
    while domain:
        bit = domain & -domain
        domain ^= bit
        yield bit.bit_length() - 1


def domain_search(arrows, schedule, separation, modulus, deadline, witness=None):
    weights = phase_weights(schedule, separation, modulus)
    graph, constraints = relations(arrows, weights)
    size = len(schedule)
    if witness is not None:
        proof = [1 << p for p in witness]
        assert propagate(proof, constraints, graph, constraints)
        assert independently_check(arrows, schedule, separation, witness, modulus)
        return "admitted", 0, witness
    domains = [(1 << size) - 1] * len(arrows)
    if not propagate(domains, constraints, graph, constraints):
        return "exhausted", 0, None
    todo = [domains]
    nodes = 0
    while todo:
        if nodes >= CAP or time.process_time() >= deadline:
            return "capped", nodes, None
        nodes += 1
        domains = todo.pop()
        possible = [tuple(remaining_phases(domain)) for domain in domains]
        partial = []
        for arrow, phases in zip(arrows, possible):
            unique = {weights[p] for p in phases}
            if len(unique) == 1:
                partial.append((*arrow, unique.pop()))
        if not symbolic(partial, modulus)[1]:
            continue
        options = [i for i, phases in enumerate(possible) if len(phases) > 1]
        if not options:
            path = tuple(phases[0] for phases in possible)
            assert independently_check(arrows, schedule, separation, path, modulus)
            return "admitted", nodes, path
        i = min(options, key=lambda x: (len(possible[x]), -len(graph[x]), x))
        for phase in reversed(possible[i]):
            child = domains.copy()
            child[i] = 1 << phase
            if propagate(child, [(k, i) for k in sorted(graph[i])], graph, constraints):
                todo.append(child)
    return "exhausted", nodes, None


def chronological_replay(arrows, schedule, separation, modulus, witness):
    phase_a, phase_b = witness[0], (witness[0] + separation) % len(schedule)
    shift = 0
    edges = [(*arrows[0], shift)]
    for (a, b), following in zip(arrows[1:], witness[1:]):
        advances = (following - phase_a) % len(schedule)
        assert advances in (1, 2)
        for _ in range(advances):
            shift += schedule[phase_b] - schedule[phase_a]
            phase_a = (phase_a + 1) % len(schedule)
            phase_b = (phase_b + 1) % len(schedule)
        edges.append((a, b, shift))
    assert symbolic(edges, modulus)[1] != 0


def compare(arrows, schedule, separation, modulus, deadline):
    second, chronological_nodes, chrono_path = chronological_search(
        arrows, schedule, separation, modulus, deadline)
    first, domain_nodes, domain_path = domain_search(
        arrows, schedule, separation, modulus, deadline, chrono_path)
    if second == "capped" and first == "admitted":
        chronological_replay(arrows, schedule, separation, modulus, domain_path)
        second = "admitted"
    status = first if first == second and first != "capped" else "UNKNOWN"
    return {"separation": separation, "phase_domains": first, "chronological": second,
            "nodes": [domain_nodes, chronological_nodes], "status": status,
            "positive_witness_replayed": status == "admitted"}


def controls(notches, teeth, deadline):
    rng = random.Random(SEED)
    admitted = 0
    for i in range(96):
        schedule = tuple(rng.choices(range(1, 6), k=5))
        separation = rng.randrange(len(schedule))
        arrows = copied_arrows(rng, schedule, 7, 3 + i % 5, separation)
        if i % 2:
            index = rng.randrange(len(arrows))
            a, b = arrows[index]
            arrows[index] = (a, (b + 1) % 7)
        expected = brute(arrows, schedule, separation, 7)
        evidence = compare(arrows, schedule, separation, 7, deadline)
        assert evidence["status"] == expected
        if i % 2 == 0:
            assert expected == "admitted"
        admitted += expected == "admitted"
    plants = []
    for kind, schedule in (("notches", notches), ("teeth", teeth)):
        for i in range(16):
            separation = rng.randrange(len(schedule))
            oracle = random.Random()
            oracle.setstate(rng.getstate())
            phase = oracle.randrange(len(schedule))
            arrows = copied_arrows(rng, schedule, screen.WIDTH, 34, separation)
            path = [phase]
            for position in range(len(arrows) - 1):
                path.append((path[-1] + (2 if position % 4 == 2 else 1)) % len(schedule))
            assert domain_search(arrows, schedule, separation, screen.WIDTH, deadline, path)[0] == "admitted"
            chronological_replay(arrows, schedule, separation, screen.WIDTH, path)
            evidence = compare(arrows, schedule, separation, screen.WIDTH, deadline)
            assert evidence["status"] in ("admitted", "UNKNOWN"), (schedule, i, evidence)
            plants.append({"schedule": kind, "draw_index": i + 1, **evidence})
    return {"exhaustive_tiny_cases": 96, "tiny_admitted": admitted, "full_plants": len(plants),
            "known_path_replays": len(plants),
            "unseeded_plant_admissions": sum(x["status"] == "admitted" for x in plants),
            "unseeded_plant_unknown": [x for x in plants if x["status"] == "UNKNOWN"],
            "max_plant_nodes": list(map(max, zip(*(x["nodes"] for x in plants))))}


def run():
    start, tick = screen.START(), screen.STOP()
    deadline = time.process_time() + CPU_CAP
    note = screen.NOTE.read_bytes().split(b"### Follow-up 7 protocol", 1)[1]
    protocol = note.split(b"\n### ", 1)[0].split(b"\n## ", 1)[0].strip()
    qualified = json.loads((screen.RESULTS / "historical_closure.json").read_bytes())
    assert qualified["qualifies"]
    notches, teeth = screen.gaps(screen.SCREWS), qualified["candidates"][0]["schedule"]
    calibration = controls(notches, teeth, deadline)
    raw, panels, _, book, inputs = screen.read_inputs()
    physical = [screen.extract_geometry(screen.precedent.replay.rendered_rows(panel)) for panel in panels]
    by_id = {entry[0]: entry for entry in book}
    results = []
    for group in WINDOWS:
        pairs = set()
        for row in group:
            _, a, left, b, right, length = by_id[row]
            pairs.update((a, left + i, b, right + i) for i in range(length))
        pairs = sorted(pairs)
        assert all((a, i + 1, b, j + 1) == right for (a, i, b, j), right in zip(pairs, pairs[1:]))
        arrows = [(raw[a][i + 1], raw[b][j + 1]) for a, i, b, j in pairs]
        assert arrows == [(physical[a][i + 1], physical[b][j + 1]) for a, i, b, j in pairs]
        for name, schedule in (("notches", notches), ("teeth", teeth)):
            table = []
            for separation in range(len(schedule)):
                if time.process_time() >= deadline:
                    table.append({"separation": separation, "status": "UNKNOWN"})
                else:
                    table.append(compare(arrows, schedule, separation, screen.WIDTH, deadline))
            results.append({"registrations": group, "cells": len(arrows), "schedule": name, "phase_classes": table})
    result = {
        "command": "python3 -B scripts/work/W175/interrupted.py",
        "start": start, "end": screen.START(), "elapsed_seconds": screen.STOP() - tick,
        "protocol": screen.precedent.pin(protocol), "inputs": inputs,
        "cap_per_search": CAP, "cpu_cap": CPU_CAP, "controls": calibration, "results": results,
    }
    print(json.dumps(screen.precedent.write_json(screen.RESULTS / "interrupted.json", result)))


if __name__ == "__main__":
    run()
