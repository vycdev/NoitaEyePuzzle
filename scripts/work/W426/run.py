"""Replay W426 on tiny graphs, full-size controls, and the two Eye carriers."""

import argparse
import csv
import hashlib
import json
import random
import subprocess
import sys
from collections import Counter
from pathlib import Path
from time import perf_counter, process_time

import bank
import replay
import tiny

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import corpus
from lag4_isomorph_precision import EulerSampler

N = 83
LEADING = 66
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
RESULTS = ROOT / "results" / "work" / "W426"
PLANT_SEED = 20261203426
SHUFFLE_SEED = PLANT_SEED + 1
EULER_SEED = PLANT_SEED + 2
SIZES = (16, 26, 29, 30)


def utc():
    return subprocess.check_output(["date", "-u", "+%FT%TZ"], text=True).strip()


def save(name, value):
    (RESULTS / name).write_text(json.dumps(value, separators=(",", ":"), sort_keys=True) + "\n",
                                encoding="utf-8")


def load_eyes():
    """Rebuild the JSON values from the coordinates and decode CSV digits separately."""
    messages = corpus.load()
    assert set(messages) == set(corpus.NAMES)
    sequences = [messages[name]["values"][1:] for name in corpus.NAMES]
    csv_wires = {name: [] for name in corpus.NAMES}
    with (ROOT / "data" / "derived" / "trigrams.csv").open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            wire = csv_wires[row["message"]]
            assert int(row["index"]) == len(wire)
            digits = row["digits_base5"]
            assert len(digits) == 3 and set(digits) <= set("01234")
            value = int(digits, 5)
            assert value == int(row["value"])
            wire.append((value, int(row["row_pair"]), row["type"]))

    physical_eyes = 0
    for name in corpus.NAMES:
        message = messages[name]
        rows = [list(map(int, row)) for row in message["rendered_stream"].rstrip("5").split("5")]
        assert rows == message["rows"]
        physical_eyes += sum(map(len, rows))
        triangles = corpus.triangles(rows)
        assert [row["value"] for row in triangles] == message["values"]
        assert [(row["value"], row["row_pair"], row["type"]) for row in triangles] == csv_wires[name]
        assert triangles == message["trigrams"]
    check_wire(sequences)
    return sequences, physical_eyes


def check_wire(packet):
    assert tuple(map(len, packet)) == LENGTHS
    assert all(body[0] == LEADING for body in packet)
    assert set().union(*map(set, packet)) == set(range(N))
    assert all(a != b for body in packet for a, b in zip(body, body[1:]))


def observed_rows(packet, trim):
    rows = [set() for _ in range(N)]
    for body in packet:
        for u, v in zip(body[trim:], body[trim + 1:]):
            rows[u].add(v)
    return rows


def analyse(packet, deadline, keep_banks=False):
    results = {}
    for trim in (0, 1):
        observed = observed_rows(packet, trim)
        counts = replay.graph(packet, trim)
        assert {(u, v) for u, row in enumerate(observed) for v in row} == set(counts)
        degrees = bank.degree_vectors(observed)
        floor = max(*degrees[0], *degrees[1])
        for loopless in (False, True):
            if process_time() > deadline:
                raise TimeoutError("full-size checks exceeded their CPU cap")
            allowed = bank.allowed_rows(N, loopless)
            k, completed, failures = bank.minimum(observed, allowed)
            assert k is not None
            assert k == replay.minimum(N, loopless, counts)

            if k == floor:
                _, excluded = bank.complete(observed, allowed, k - 1)
                failures = [excluded]
            for failure in failures:
                failure.update(replay.check_exclusion(N, loopless, counts, failure))
            minimum = bank.decompose(completed)
            row_for = replay.check_bank(N, loopless, minimum, counts, k)
            observed_edges = replay.replay_occurrences(packet, trim, minimum, row_for)
            assert observed_edges == sum(counts.values())
            at_29 = None
            if k <= 29 and keep_banks:
                at_29 = bank.extend(completed, minimum, allowed, 29)
                colours = replay.check_bank(N, loopless, at_29, counts, 29)
                assert replay.replay_occurrences(packet, trim, at_29, colours) == observed_edges
            elif k > 29 and keep_banks:
                _, exclusion = bank.complete(observed, allowed, 29)
                exclusion.update(replay.check_exclusion(N, loopless, counts, exclusion))
                if 29 not in [f["k"] for f in failures]:
                    failures.append(exclusion)

            cell = ("trimmed" if trim else "retained") + ("_loopless" if loopless else "_unrestricted")
            row = {"occurrences": observed_edges, "distinct_edges": len(counts),
                   "degree_floor": floor, "minimum": k, "exclusions": failures}
            if keep_banks:
                row.update({"degrees": degrees, "minimum_bank": minimum, "bank_29": at_29,
                            "edge_counts": [[u, v, count] for (u, v), count in sorted(counts.items())]})
            results[cell] = row
    return results


def shift(step):
    return [(u + step) % N for u in range(N)]


def planted_bank(k, random_rows, rng):
    core = [shift(s) for s in (1, -1, 2, -2)]
    if not random_rows:
        return core + [shift(s) for s in rng.sample(list(range(3, N - 2)), k - len(core))]
    unused = [set(range(N)) - {u, *(move[u] for move in core)} for u in range(N)]
    moves = core.copy()
    while len(moves) < k:
        chosen = bank.perfect_matching([rng.sample(sorted(row), len(row)) for row in unused])
        moves.append(chosen)
        for u, v in enumerate(chosen):
            unused[u].remove(v)
    return moves


def return_to_hub(state):
    displacement = (-state) % N
    if displacement > N // 2:
        return [3] * ((N - displacement) // 2) + [1] * ((N - displacement) % 2)
    return [2] * (displacement // 2) + [0] * (displacement % 2)


def plant(k, random_rows, rng):
    moves = planted_bank(k, random_rows, rng)
    labelling = [LEADING, *rng.sample([u for u in range(N) if u != LEADING], N - 1)]
    inverse = {v: u for u, v in enumerate(labelling)}
    full_bank = [[labelling[move[inverse[u]]] for u in range(N)] for move in moves]
    schedules = []
    packet = []
    for panel_index, body_length in enumerate(LENGTHS):
        length = body_length - 1
        state = 0
        route = [0]
        schedule = []

        def append(actions):
            nonlocal state
            for move in actions:
                state = moves[move][state]
                route.append(state)
                schedule.append(move)

        if panel_index < len(LENGTHS) - 1:
            append((0, 1))
            for index in range(panel_index, k, len(LENGTHS) - 1):
                append((index,))
                append(return_to_hub(state))
                assert state == 0
            append(rng.choices(range(k), k=length - len(schedule)))
        else:
            append([0] * (N - 1))
            append(rng.choices(range(k), k=length - 24 - (N - 1)))
            append(return_to_hub(state))
            leftover = length - len(schedule) - 1
            assert state == 0 and leftover >= 2
            if leftover % 2:
                append((0, 0, 3))
                leftover -= 3
            append((0, 1) * (leftover // 2))
            assert state == 0
            append((0,))
        assert len(schedule) == length
        schedules.append(schedule)
        packet.append([labelling[u] for u in route])

    check_wire(packet)
    replay.check_bank(N, True, full_bank, replay.graph(packet, 0), k)
    for schedule, expected in zip(schedules, packet):
        actual = [LEADING]
        for index in schedule:
            actual.append(full_bank[index][actual[-1]])
        assert actual == expected

    target = rng.choice(sorted(set(range(N)) - {LEADING, *(row[LEADING] for row in full_bank)}))
    assert packet[-1][-2] == LEADING
    damaged = [*packet[:-1], [*packet[-1][:-1], target]]
    check_wire(damaged)
    for trim in (0, 1):
        edges = set(replay.graph(packet, trim))
        assert set(replay.graph(damaged, trim)) == edges | {(LEADING, target)}
        assert sum(u == LEADING for u, _ in edges) == k
    return packet, damaged, target


def full_controls(deadline):
    rng = random.Random(PLANT_SEED)
    rows = []
    for k in SIZES:
        for random_rows in (False, True):
            packet, damaged, target = plant(k, random_rows, rng)
            legal = analyse(packet, deadline)
            novel = analyse(damaged, deadline)
            assert all(row["minimum"] == k for row in legal.values())
            assert all(row["minimum"] == k + 1 for row in novel.values())
            rows.append({"supplied_size": k, "random_rows": random_rows,
                         "new_edge": [LEADING, target], "legal": legal, "novel": novel})
    return rows


def shuffle_packet(packet, rng, fixed_prefix=1):
    draw = []
    trials = []
    for body in packet:
        middle = body[fixed_prefix:-1]
        for attempt in range(1, 10_001):
            rng.shuffle(middle)
            shuffled = body[:fixed_prefix] + middle + body[-1:]
            if all(a != b for a, b in zip(shuffled, shuffled[1:])):
                assert Counter(body) == Counter(shuffled)
                draw.append(shuffled)
                trials.append(attempt)
                break
        else:
            raise TimeoutError("endpoint-fixed rejection sampler exceeded its cap")
    check_wire(draw)
    return draw, trials


def rank_test(packets, center_indices):
    keys = list(packets[0])
    assert all(set(packet) == set(keys) for packet in packets)
    ranks = [{key: sum(other[key]["minimum"] >= packet[key]["minimum"] for other in packets)
              for key in keys} for packet in packets]
    scores = [min(rank.values()) for rank in ranks]
    return [{"index": i, "unadjusted_numerators": ranks[i],
             "adjusted_numerator": sum(score <= scores[i] for score in scores),
             "denominator": len(scores)} for i in center_indices]


def digest(packet):
    return hashlib.sha256(b"\xff".join(map(bytes, packet))).hexdigest()


def euler_replay(eyes, eye_results, deadline):
    rng = random.Random(EULER_SEED)
    samplers = [EulerSampler(panel[1:]) for panel in eyes]
    twins = []
    for _ in range(8):
        packet = [[body[0], *sampler.draw(rng)] for body, sampler in zip(eyes, samplers)]
        check_wire(packet)
        assert all(Counter(zip(a, a[1:])) == Counter(zip(b, b[1:])) for a, b in zip(packet, eyes))
        for trim, counts in enumerate((replay.graph(eyes, 0), replay.graph(eyes, 1))):
            assert replay.graph(packet, trim) == counts
        stats = analyse(packet, deadline)
        assert all(stats[cell]["minimum"] == row["minimum"] for cell, row in eye_results.items())
        twins.append({"sha256": digest(packet),
                      "different_cells": sum(a != b for p, q in zip(packet, eyes) for a, b in zip(p, q))})
    return twins


def preflight():
    wall = perf_counter()
    start = utc()
    report = tiny.run(900)
    save("tiny.json", {**report, "utc_start": start, "utc_end": utc(), "wall_seconds": perf_counter() - wall})
    print([(r["n"], r["loopless"], r["graph_orbits"], r["labeled_graphs_covered"])
           for r in report["cases"]])


def full():
    oracle = json.loads((RESULTS / "tiny.json").read_text(encoding="utf-8"))
    assert [(r["n"], r["loopless"]) for r in oracle["cases"]] == [
        (3, False), (3, True), (5, False), (5, True)]
    wall, cpu = perf_counter(), process_time()
    start = utc()
    deadline = cpu + 600
    plants = full_controls(deadline)
    save("plants.json", {"seed": PLANT_SEED, "plants": plants})
    eyes, eyes_count = load_eyes()
    eye = analyse(eyes, deadline, keep_banks=True)
    save("eye_certificates.json", eye)

    rng = random.Random(SHUFFLE_SEED)
    controls = []
    for _ in range(39):
        packet, attempts = shuffle_packet(eyes, rng)
        controls.append({"sha256": digest(packet), "attempts": attempts,
                         "cells": analyse(packet, deadline)})
    test, = rank_test([eye, *(row["cells"] for row in controls)], [0])
    twins = euler_replay(eyes, eye, deadline)
    save("comparison.json", {"physical_eyes": eyes_count, "eye_wire_sha256": digest(eyes),
                             "seeds": {"histogram": SHUFFLE_SEED, "euler": EULER_SEED},
                             "controls": controls, "rank_test": test, "euler_twins": twins,
                             "utc_start": start, "utc_end": utc(), "wall_seconds": perf_counter() - wall,
                             "process_seconds": process_time() - cpu})
    print({cell: (row["distinct_edges"], row["degree_floor"], row["minimum"]) for cell, row in eye.items()})
    print(test)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("preflight", "full"))
    args = parser.parse_args()
    {"preflight": preflight, "full": full}[args.stage]()
