"""Follow-up K. Prove non-unanimity using pairs of fully shared transition tables."""

import hashlib
import itertools
import json
import random
import time

from context_forecast import LATE, learn, panel_data
from parity_replay import physical_trace
from wheel import RESULTS, TRAIN, charts, digest, read_csv, unpack_ranks


COMPLETIONS = 64


def simulation(table, windows, anchor):
    sequence = [anchor]
    for window in windows:
        sequence.append(table[window, sequence[-1]])
    return tuple(sequence)


def physical_replay(table, chart, first, distances, windows, predicted):
    position = chart.index(first)
    cells = [first]
    for distance, sign in zip(distances, predicted):
        position = (position + (-distance if sign else distance)) % len(chart)
        cells.append(chart[position])
    measured, = physical_trace([cells], chart)
    assert measured == tuple(zip(distances, predicted))
    assert all(table[window, old[1]] == new[1] for window, old, new in zip(windows, measured, measured[1:]))


def tiny():
    windows = ((1,),) * 3
    emitted = set()
    for zero, one in itertools.product((0, 1), repeat=2):
        table = {((1,), 0): zero, ((1,), 1): one}
        predicted = simulation(table, windows, 0)
        expected = [0]
        for _ in windows:
            expected.append(zero if expected[-1] == 0 else one)
        assert tuple(expected) == predicted
        physical_replay(table, tuple(range(5)), 0, (1,) * 4, windows, predicted)
        emitted.add(predicted)
    assert len(emitted) == 3 and {row[-1] for row in emitted} == {0, 1}
    unique = {((1,), 0): 1, ((1,), 1): 0}
    assert simulation(unique, windows, 0) == (0, 1, 0, 1)
    return {"whole_tables": 4, "distinct_words": len(emitted), "unique_word": [0, 1, 0, 1]}


def seed_from(label, p, f, completion):
    value = f"W165/completions/{label}/{p}/{f}/{completion}"
    return int.from_bytes(hashlib.sha256(value.encode()).digest(), "big")


def audit_case(case, traces, bodies, chart):
    label, p, f = case["chart"], case["p"], case["f"]
    windows, disclosed_signs = panel_data(traces, p, f)
    training = learn(windows[:TRAIN], disclosed_signs[:TRAIN])
    assert (training is not None) == case["training"]
    if training is None:
        return None
    holdout = windows[TRAIN:]
    anchors = case["anchors"]
    ds = [tuple(distance for distance, _ in trace) for trace in traces[TRAIN:]]
    keys = sorted({(window, sign) for panel in holdout for window in panel for sign in (0, 1)} - training.keys())
    witnesses = [[[-1, -1] for _ in range(len(row) + 1 - LATE)] for row in holdout]
    forecast = {}
    for body, jump, sign in case["forecast"]:
        forecast.setdefault(body - TRAIN, []).append((jump, sign))
    for completion in range(COMPLETIONS):
        rng = random.Random(seed_from(label, p, f, completion))
        table = {**training, **{key: rng.getrandbits(1) for key in keys}}
        assert all(table[key] == sign for key, sign in training.items())
        for b, (sequence, anchor, distances) in enumerate(zip(holdout, anchors, ds)):
            signs = simulation(table, sequence, anchor)
            assert all(signs[j] == sign for j, sign in forecast.get(b, ()))
            physical_replay(table, chart, bodies[b + TRAIN][0], distances, sequence, signs)
            for i, sign in enumerate(signs[LATE:]):
                if witnesses[b][i][sign] < 0:
                    witnesses[b][i][sign] = completion
    total = sum(len(row) for row in witnesses)
    ambiguous = sum(-1 not in pair for row in witnesses for pair in row)
    return {"chart": label, "p": p, "f": f, "unlearned_entries": len(keys), "both": ambiguous,
            "late": total, "witness_indices": witnesses}


def main():
    before = time.perf_counter()
    oracle = tiny()
    seal = RESULTS / "context_forecast_seal.json"
    frozen = json.loads(seal.read_text(encoding="utf-8"))
    bodies = read_csv()
    by_chart = {label: unpack_ranks(bodies, chart) for label, chart in charts().items()}
    output = []
    for case in frozen["cases"]:
        label = case["chart"]
        item = audit_case(case, by_chart[label], bodies, charts()[label])
        if item is not None:
            output.append(item)
    payload = {"forecast_seal": digest(seal), "tiny": oracle, "cases": output, "completions": COMPLETIONS,
               "seconds": round(time.perf_counter() - before, 6)}
    path = RESULTS / "context_completions.json"
    path.write_text(json.dumps(payload, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Completed shared-table ambiguity replay in {payload['seconds']} s")


if __name__ == "__main__":
    main()
