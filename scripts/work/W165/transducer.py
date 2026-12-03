"""Follow-up C. Exact necessary equations for arbitrary two-state updates."""

import hashlib
import itertools
import random
import time
from collections import defaultdict, deque

from parity_replay import directed_jump, from_physical_rows
from run import relabel
from wheel import BinarySystem, LENGTHS, NAMES, RESULTS, TRAIN, charts, read_csv, unpack_ranks, write_json


def signed_groups(traces, common):
    observed = defaultdict(set)
    for trace in traces:
        for magnitude, sign in trace:
            observed[magnitude].add(sign)
    bijective = {magnitude for magnitude, signs in observed.items() if len(signs) == 2}
    groups = {}
    for body, trace in enumerate(traces):
        first, sign = trace[0]
        if first in bijective:
            start = ("start", 0 if common else body)
            groups.setdefault(start, []).append((body, 0, first, sign))
        for jump in range(1, len(trace)):
            previous, previous_sign = trace[jump - 1]
            current, sign = trace[jump]
            if previous in bijective and current in bijective:
                transition = ("step", previous, previous_sign)
                groups.setdefault(transition, []).append((body, jump, current, sign))
    return groups, bijective, set(observed)


def direct_graph(groups, magnitudes):
    """Solve latent orientation and target state as a bipartite graph."""
    connections = {("orientation", d): [] for d in magnitudes}
    for control, observations in groups.items():
        connections[control] = []
        for _, _, d, polarity in observations:
            node = ("orientation", d)
            connections[control].append((node, polarity))
            connections[node].append((control, polarity))
    components = 0
    values = {}
    feasible = True
    for root in connections:
        if root in values:
            continue
        components += 1
        values[root] = 0
        queue = deque([root])
        while queue:
            node = queue.popleft()
            for neighbor, parity in connections[node]:
                value = values[node] ^ parity
                if neighbor in values:
                    feasible &= values[neighbor] == value
                else:
                    values[neighbor] = value
                    queue.append(neighbor)
    return feasible, len(connections) - components, values


def replay_full(traces, orientation, targets, common):
    for b, trace in enumerate(traces):
        direction = targets.get(("start", 0 if common else b), 0)
        for j, (d, expected) in enumerate(trace):
            sign = orientation[d] ^ direction
            assert sign == expected
            if j < len(trace) - 1:
                direction = targets["step", d, sign]


def independent_observation(row, jump, chart):
    return directed_jump(chart, row[jump], row[jump + 1])


def verify(proof, physical, chart, eligible, used, common):
    traces = tuple(tuple(independent_observation(row, j, chart) for j in range(len(row) - 1))
                   for row in physical)
    groups, known_bijections, all_seen = signed_groups(traces, common)
    assert (eligible, used) == (known_bijections, all_seen)
    coefficients = set()
    sign_xor = 0
    checked = []
    for group, left, right in proof:
        checks = []
        for b, j, expected_d, expected_s in (left, right):
            body = physical[b]
            d, sign = independent_observation(body, j, chart)
            assert d == expected_d and sign == expected_s and d in eligible
            if j:
                prior, prior_sign = independent_observation(body, j - 1, chart)
                assert group == ("step", prior, prior_sign) and prior in eligible
                exact_cells = list(body[j - 1:j + 2])
            else:
                assert group == ("start", 0 if common else b)
                exact_cells = list(body[:2])
            assert (b, j, d, sign) in groups[group]
            coefficients.symmetric_difference_update({("orientation", d), group})
            sign_xor ^= sign
            checks.append({"body": b, "jump": j, "raw_cells": ([j, j + 1, j + 2] if j else [1, 2]),
                           "glyphs": exact_cells, "d": d, "sign": sign})
        checked.append({"target": group, "uses": checks})
    assert not coefficients and sign_xor == 1
    return checked


def assess(traces, common, physical=None, chart=None):
    groups, bijective, seen = signed_groups(traces, common)
    position = {d: i for i, d in enumerate(sorted(bijective))}
    equations, known, sources = {}, {}, {}
    for control, observations in groups.items():
        first = observations[0]
        for other in observations[1:]:
            index = len(sources)
            equations[index] = (1 << position[first[2]]) ^ (1 << position[other[2]])
            known[index] = first[3] ^ other[3]
            sources[index] = control, first, other
    reduced = BinarySystem(equations, known, len(position))
    feasible, direct_rank, witness = direct_graph(groups, bijective)
    assert feasible == reduced.feasible and direct_rank == reduced.rank + len(groups)
    proof = None
    if not feasible:
        source_rows = [sources[i] for i in reduced.contradiction]
        if physical is not None:
            proof = verify(source_rows, physical, chart, bijective, seen, common)
        else:
            assert sum(known[i] for i in reduced.contradiction) % 2 == 1
            lhs = 0
            for i in reduced.contradiction:
                lhs ^= equations[i]
            assert lhs == 0
    replayed = False
    if feasible and bijective == seen:
        directions = {d: witness["orientation", d] for d in seen}
        replay_full(traces, directions, witness, common)
        vector = reduced.witness()
        orientations = {d: (vector >> col) & 1 for d, col in position.items()}
        targets = {ctrl: rows[0][3] ^ orientations[rows[0][2]] for ctrl, rows in groups.items()}
        replay_full(traces, orientations, targets, common)
        replayed = True
    return {
        "seen": len(seen), "bijective": len(bijective), "orient_rank": reduced.rank,
        "direct_rank": direct_rank, "groups": len(groups),
        "reduced_constraints": len(known), "possible": feasible, "replayed": replayed,
        "certificate": proof, "proof_pairs": len(reduced.contradiction or []),
    }


def tiny():
    counts = {}
    for size in (3, 5):
        h = size // 2
        alternatives = tuple(itertools.product(range(1, h + 1), (0, 1)))
        packet_words = tuple(itertools.product(alternatives, repeat=4))
        for common in (False, True):
            literal = defaultdict(set)
            for magnitudes in itertools.product(range(1, h + 1), repeat=4):
                for functions in itertools.product((0, 1), repeat=4 * h):
                    for starts in itertools.product((0, 1), repeat=1 if common else 2):
                        outputs = []
                        for b in range(2):
                            state = starts[0 if common else b]
                            for d in magnitudes[2 * b:2 * b + 2]:
                                base = 4 * (d - 1)
                                outputs.append(functions[base + state])
                                state = functions[base + 2 + state]
                        literal[magnitudes].add(tuple(outputs))
            summary = defaultdict(int)
            for packet in packet_words:
                ds, signs = zip(*packet)
                possible = signs in literal[ds]
                report = assess((packet[:2], packet[2:]), common)
                assert report["possible"] or not possible
                if report["seen"] == report["bijective"]:
                    assert report["possible"] == possible
                summary["tested"] += 1
                summary["literal_feasible"] += possible
                summary["certified_impossible"] += not report["possible"]
                summary["full_replays"] += report["replayed"]
                summary["relaxed_only"] += report["possible"] and not possible
            counts[f"{size}/{'common' if common else 'free'}"] = dict(summary)
    return counts


def patched_plants():
    controls = []
    for case in range(16):
        label, chart = list(charts().items())[case % len(charts())]
        half = len(chart) // 2
        seed = int.from_bytes(hashlib.sha256(f"W165/transducer/{case}".encode()).digest(), "big")
        rng = random.Random(seed)
        common = case % 2 == 0
        force_bijective = case < 8
        orient, nxt = {}, {}
        for d in range(1, half + 1):
            o = rng.randrange(2)
            orient[d] = (o, o) if (not force_bijective and d % 4 == 0) else (o, o ^ 1)
            nxt[d] = (rng.randrange(2), rng.randrange(2))
        start = rng.randrange(2)
        bodies = []
        for length in LENGTHS:
            where, state = chart.index(66), start if common else rng.randrange(2)
            body = [66]
            for _ in range(length - 1):
                d = rng.randint(1, half)
                sign = orient[d][state]
                where = (where + (-d if sign else d)) % len(chart)
                body.append(chart[where])
                state = nxt[d][state]
            bodies.append(tuple(body))
        traces = unpack_ranks(bodies, chart)
        positive = assess(traces, common, bodies, chart)
        assert positive["possible"]
        if force_bijective:
            assert positive["replayed"]
        alternative_seed = rng.getrandbits(64)
        alternative, _ = relabel(chart, bodies, alternative_seed)
        contrast = {}
        for other_label, other_chart in charts().items():
            contrast[other_label] = {
                mode: assess(unpack_ranks(alternative, other_chart), mode == "common")
                for mode in ("free", "common")
            }
        controls.append({"case": case, "seed": seed, "relabel_seed": alternative_seed, "chart": label,
                         "common": common, "bijective_plant": force_bijective,
                         "true_chart": positive, "relabeled": contrast})
    return controls


def main():
    start = time.perf_counter()
    oracle = tiny()
    controls = patched_plants()
    bodies = from_physical_rows()
    assert bodies == read_csv()
    output = []
    for label, chart in charts().items():
        traces = unpack_ranks(bodies, chart)
        for mode, common in (("free", False), ("common", True)):
            output.append({
                "chart": label, "mode": mode,
                "training": assess(traces[:TRAIN], common, bodies[:TRAIN], chart),
                "all": assess(traces, common, bodies, chart),
            })
    receipt = {"tiny": oracle, "controls": controls, "eye": output,
               "seconds": round(time.perf_counter() - start, 6)}
    write_json(RESULTS / "transducer.json", receipt)
    print(f"Two-state transducer checks completed in {receipt['seconds']} s")


if __name__ == "__main__":
    main()
