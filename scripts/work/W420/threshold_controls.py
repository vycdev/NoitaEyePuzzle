"""Check the exact transfer threshold when held-out panels copy a wire."""

import json
import random
from itertools import accumulate, combinations
from time import perf_counter

import wheel
from replay import OUT, P, PANELS, STARTS, physical_bodies


def different(target, rng):
    value = rng.randrange(1, P - 1)
    return value + (value >= target)


def encrypt(offsets):
    return [v % P for v in accumulate([66, *offsets])]


def validate_wire(wire, start, increments, observed):
    # Check absolute states by prefix sums and local hits by subtraction.
    expected_body = [(wire[start - 1] + unpaid) % P for unpaid in accumulate(observed)]
    assert wire[start:start + len(observed)] == expected_body
    return {(wire[start + k - 1], wire[start + k]) for k, target in enumerate(increments)
            if (wire[start + k] - wire[start + k - 1]) % P == target}


def independent_capacity(left, right):
    return min(len(left), len(right), len(left | right) // 2)


def run_controls():
    sources, by_source, groups = wheel.source_menu()
    index = wheel.case_menu(groups)
    rng = random.Random(4201205)
    rows = []
    for known, trial, _, _ in wheel.control_packets(sources, by_source):
        start = known["start"]
        length = len(trial.ranks)
        a = rng.randrange(1, P)
        forbidden = {(-a * p) % P for p in trial.ranks}
        b = rng.choice([v for v in range(P) if v not in forbidden])
        true_steps = [(a * p + b) % P for p in trial.ranks]
        positions = rng.sample(range(5, length), 7)
        false_steps = [different(v, rng) for v in true_steps]
        matching = {0, 1, 2, 3, 4, *positions}
        positive = [v if i in matching else false_steps[i] for i, v in enumerate(true_steps)]
        decoy = positive.copy()
        decoy[positions[-1]] = false_steps[positions[-1]]
        assert sum(u == v for u, v in zip(positive, true_steps)) == 12
        assert sum(u == v for u, v in zip(decoy, true_steps)) == 11

        unaffected = {panel: [rng.randrange(1, P) for _ in range(size - 1)] for panel, size in wheel.LENGTHS.items()}
        phase = slice(start - 1, start + length - 1)
        e1_offsets = unaffected["east1"]
        e1_offsets[phase] = true_steps
        base = {panel: encrypt(values) for panel, values in unaffected.items()}
        shared = [rng.randrange(1, P) for _ in range(start - 1)]
        packets = []
        capacities = []
        calibration = {(base["east1"][start + k - 1], base["east1"][start + k]) for k in trial.pair}
        for steps in (positive, decoy):
            packet = base.copy()
            for panel in PANELS[1:]:
                offsets = shared + steps + unaffected[panel][phase.stop:]
                packet[panel] = encrypt(offsets)
                assert len(packet[panel]) == wheel.LENGTHS[panel]
            verified_edges = [validate_wire(packet[panel], start, true_steps, steps) - calibration for panel in PANELS[1:]]
            capacities.append(max(independent_capacity(u, v) for u, v in combinations(verified_edges, 2)))
            packets.append(wheel.scan(packet, groups))
        key = [index[trial.crib, trial.alphabet], start]
        assert key in packets[0]["calls"] and key not in packets[1]["calls"]
        rows.append({**known, "key": [a, b], "positive_calls": packets[0]["calls"],
                     "decoy_calls": packets[1]["calls"], "disjoint_capacities": capacities})
    return {"cases": rows, "positives_called": sum(bool(r["positive_calls"]) for r in rows),
            "decoys_called": sum(bool(r["decoy_calls"]) for r in rows),
            "disjoint_positive_calls": sum(r["disjoint_capacities"][0] >= 12 for r in rows)}


def geometry():
    bodies, _ = physical_bodies()
    rows = []
    for start in STARTS:
        for length in (13, 17, 19):
            edges = {panel: {(bodies[panel][t - 1], bodies[panel][t]) for t in range(start, start + length)} for panel in PANELS}
            # Every literal in the fixed menu has unequal ranks in its first two cells.
            calibration = {(bodies["east1"][start + k - 1], bodies["east1"][start + k]) for k in (0, 1)}
            pair_caps = [independent_capacity(edges[u] - calibration, edges[v] - calibration)
                         for u, v in combinations(PANELS[1:], 2)]
            rows.append({"start": start, "length": length, "pair_capacities": pair_caps})
    return rows


def main():
    start = perf_counter()
    assert all(t.pair == (0, 1) for group in wheel.source_menu()[2] for t in group)
    control = run_controls()
    eye = geometry()
    deliverable = {"controls": control, "geometry_capacity": eye, "seconds": perf_counter() - start}
    wheel.save_json(OUT / "threshold_controls.json", deliverable)
    print(json.dumps({key: value for key, value in control.items() if key != "cases"}))


if __name__ == "__main__":
    main()
