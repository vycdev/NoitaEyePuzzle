"""Refute impossible chart-independent copy equations without fitting a chart."""

from collections import Counter, defaultdict, deque
import json
from random import Random
from time import perf_counter, process_time

import physical
from run import (
    ALPHABET, DRIVERS, RANKS, RESULT, load_corpus, load_passages, now, settings, json_bytes,
)


def union_obstruction(arrows):
    """Check difference constraints by weighted union-find modulo 41."""
    stop = {}
    moves = []
    for index, (left, right, delta) in enumerate(arrows):
        if left == right:
            if delta:
                stop.setdefault(left, index)
        elif not delta:
            return "zero_delta_move"
        else:
            moves.append((left, right, delta))
    if len(stop) > 1:
        return "multiple_forced_stops"
    if any(left in stop or right in stop for left, right, _ in moves):
        return "forced_stop_moved"

    parent = list(RANKS)
    weight = [0] * len(parent)

    def root(node):
        previous = parent[node]
        if previous != node:
            parent[node], extra = root(previous)
            weight[node] = (weight[node] + extra) % 41
        return parent[node], weight[node]

    moved = set()
    for left, right, delta in moves:
        u, a = root(left)
        v, b = root(right)
        correction = (delta + a - b) % 41
        if u == v and correction:
            return "inconsistent_differences"
        if u != v:
            parent[v] = u
            weight[v] = correction
        moved.update((left, right))

    positions = [root(rank) for rank in moved]
    if len(set(positions)) != len(positions):
        return "coordinate_collision"
    return "unresolved"


def graph_obstruction(arrows):
    """Traverse signed adjacency lists, emitting an independently checkable proof."""
    moving = [(i, u, v, d) for i, (u, v, d) in enumerate(arrows) if u != v]
    for i, _, _, delta in moving:
        if delta == 0:
            return "zero_delta_move", [i]
    stop = {}
    for i, (left, right, delta) in enumerate(arrows):
        if left == right and delta:
            stop.setdefault(left, i)
    if len(stop) > 1:
        return "multiple_forced_stops", list(stop.values())[:2]
    graph = defaultdict(list)
    for i, left, right, delta in moving:
        for rank in (left, right):
            if rank in stop:
                return "forced_stop_moved", [stop[rank], i]
        graph[left].append((right, delta, i))
        graph[right].append((left, -delta, i))

    reached = set()
    collision = None
    for start in graph:
        if start in reached:
            continue
        queue = deque([start])
        potentials = {start: 0}
        paths = {start: ()}
        occupant = {0: start}
        while queue:
            node = queue.popleft()
            for other, delta, index in graph[node]:
                value = (potentials[node] + delta) % 41
                if other in potentials:
                    if value != potentials[other]:
                        return "inconsistent_differences", sorted(set(
                            paths[node] + paths[other] + (index,)
                        ))
                    continue
                potentials[other] = value
                paths[other] = paths[node] + (index,)
                queue.append(other)
                if value in occupant and collision is None:
                    collision = sorted(set(paths[other] + paths[occupant[value]]))
                occupant[value] = other
        reached.update(potentials)
    if collision is not None:
        return "coordinate_collision", collision
    return "unresolved", []


def evaluate(arrows):
    code, indices = graph_obstruction(arrows)
    assert union_obstruction(arrows) == code
    if indices:
        assert union_obstruction([arrows[i] for i in indices]) == code
    return code, indices


def signed_arrows(a, b, sa, sb, driver, phase_a=0, phase_b=0):
    width = len(driver)
    return [
        (u, v, (driver[(sa + j + phase_a) % width] - driver[(sb + j + phase_b) % width]) % 41)
        for j, (u, v) in enumerate(zip(a, b))
    ]


def cases_for_driver(cipher, passages, setting):
    control = {}
    fixed_clock = []
    joint_arrows = []
    joint_origin = []
    for key, left, a, right, b, width, _, _ in passages:
        left_slice, right_slice = cipher[left][a:a + width], cipher[right][b:b + width]
        matrices = []
        first_proof = {}
        for phase_a in range(len(setting.shifts)):
            row = []
            for phase_b in range(len(setting.shifts)):
                arrows = signed_arrows(left_slice, right_slice, a, b, setting.shifts,
                                       phase_a, phase_b)
                code, proof = evaluate(arrows)
                row.append(code)
                if code not in first_proof:
                    first_proof[code] = {
                        "phases": [phase_a, phase_b],
                        "cells": [[j, *arrows[j]] for j in proof],
                    }
                if phase_a == phase_b == 0:
                    fixed_clock.append(code)
                    joint_arrows.extend(arrows)
                    joint_origin.extend((key, j) for j in range(len(arrows)))
            matrices.append(row)
        counts = Counter(code for row in matrices for code in row)
        control[key] = {
            "fixed_clock": fixed_clock[-1], "reasons": counts, "reason_examples": first_proof,
            "phase_matrix": matrices,
        }
    joint_code, indices = evaluate(joint_arrows)
    return {
        "fixed_clock_passages_unresolved": [
            key for key, row in control.items() if row["fixed_clock"] == "unresolved"
        ],
        "joint_fixed_clock": {
            "result": joint_code,
            "witness": [[*joint_origin[i], *joint_arrows[i]] for i in indices],
        },
        "all_phases_unresolved_counts": {
            key: row["reasons"].get("unresolved", 0) for key, row in control.items()
        },
        "passages": control,
    }


def relabel_nulls(cipher, passages, menu):
    coordinates = sorted({
        (left, a + offset, right, b + offset)
        for _, left, a, right, b, length, _, _ in passages for offset in range(length)
    })

    def score(packet):
        return [
            sum(rows[shifts[bt % len(shifts)]][rows[shifts[at % len(shifts)]][packet[left][at]]]
                == packet[right][bt] for left, at, right, bt in coordinates)
            for rows, shifts in wiring
        ]

    wiring = [(physical.swapped_rows(setting.chart), setting.shifts) for setting in menu]
    observed = score(cipher)
    draws = []
    for index in range(199):
        names = list(RANKS)
        seed = 126300 + index
        Random(seed).shuffle(names)
        renamed = tuple(bytes(names[c] for c in body) for body in cipher)
        scores = score(renamed)
        draws.append({"seed": seed, "matches_by_setting": scores})
    at_least = sum(max(draw["matches_by_setting"]) >= max(observed) for draw in draws)
    return {
        "unique_position_pairs": len(coordinates),
        "eye_by_setting": observed,
        "max_ties_or_higher_nulls": at_least, "inclusive_tail": (1 + at_least) / 200,
        "nulls": draws,
    }


def control_packets(passages):
    packets = []
    for index in range(8):
        seed = 126400 + index
        rng = Random(seed)
        driver = DRIVERS[index % len(DRIVERS)]
        shifts = tuple(ALPHABET.index(letter) % 41 for letter in driver)
        chart = list(RANKS)
        rng.shuffle(chart)
        rows = physical.swapped_rows(tuple(chart))
        planted_count = Counter()
        null_count = Counter()
        for _, _, a, _, b, length, _, _ in passages:
            plain = [rng.randrange(83) for _ in range(length)]
            left = [rows[shifts[(a + j) % len(shifts)]][rank] for j, rank in enumerate(plain)]
            right = [rows[shifts[(b + j) % len(shifts)]][rank] for j, rank in enumerate(plain)]
            null_labels = list(RANKS)
            rng.shuffle(null_labels)
            null_right = [null_labels[label] for label in right]
            for i, x in enumerate(right):
                assert [other == x for other in right] == [
                    other == null_right[i] for other in null_right
                ]
            code, _ = evaluate(signed_arrows(left, right, a, b, shifts))
            planted_count[code] += 1
            code, _ = evaluate(signed_arrows(left, null_right, a, b, shifts))
            null_count[code] += 1
        assert planted_count == {"unresolved": len(passages)}
        packets.append({
            "seed": seed, "driver": driver, "copy": planted_count, "renamed_right": null_count,
        })
    return packets


def main():
    start, wall, cpu = now(), perf_counter(), process_time()
    menu = tuple(settings())
    passages = load_passages()
    controls = control_packets(passages)
    _, cipher = load_corpus()
    result = {
        "start_utc": start, "packet_controls": controls,
        "literal_chart_relabelling_control": relabel_nulls(cipher, passages, menu),
        "unknown_chart": {
            setting.driver: cases_for_driver(cipher, passages, setting) for setting in menu[::2]
        },
    }
    primary = json.loads((RESULT / "primary.json").read_text())
    assert result["literal_chart_relabelling_control"]["eye_by_setting"] == [
        item["arrows"]["unique_position_matches"] for item in primary["eye"]
    ]
    result["end_utc"] = now()
    result["wall_seconds"] = perf_counter() - wall
    result["cpu_seconds"] = process_time() - cpu
    (RESULT / "copy_checks.json").write_bytes(json_bytes(result))


if __name__ == "__main__":
    main()
