"""Follow-up J. Seal local sign forecasts and calibrate the joint menu."""

import argparse
import hashlib
import itertools
import json
import random
import time
from pathlib import Path

from context_update import SUPPLIED, WINDOWS, context, plant
from parity_replay import from_physical_rows, physical_trace
from run import relabel
from wheel import CSV, LENGTHS, RESULTS, TRAIN, charts, digest, read_csv, unpack_ranks, write_json


LATE = 30
NULLS = 199


def seed_from(name):
    return int.from_bytes(hashlib.sha256(f"W165/context-forecast/{name}".encode()).digest(), "big")


def panel_data(traces, p, f):
    windows, signs = [], []
    for trace in traces:
        distances, orientation = zip(*trace)
        extended = (0,) * p + distances + (0,) * f
        windows.append(tuple(extended[i:i + p + f + 1] for i in range(len(trace) - 1)))
        signs.append(orientation)
    return windows, signs


def learn(windows, signs):
    table = {}
    for inputs, outputs in zip(windows, signs):
        for window, first, second in zip(inputs, outputs, outputs[1:]):
            if table.setdefault((window, first), second) != second:
                return None
    return table


def project(table, windows, anchors):
    result = []
    for index, (body, initial) in enumerate(zip(windows, anchors), TRAIN):
        reachable = 1 << initial
        for jump, window in enumerate(body, 1):
            combined = 0
            for sign in (0, 1):
                if reachable & (1 << sign):
                    fixed = table.get((window, sign))
                    combined |= 3 if fixed is None else 1 << fixed
            reachable = combined
            if reachable in (1, 2):
                result.append([index, jump, reachable - 1])
    return result


def independent_projection(table, windows, anchors):
    result = []
    for index, (body, initial) in enumerate(zip(windows, anchors), TRAIN):
        layer = {initial}
        for jump, window in enumerate(body, 1):
            edges = {
                (source, destination)
                for source, destination in itertools.product((0, 1), repeat=2)
                if (window, source) not in table or table[window, source] == destination
            }
            layer = {destination for source, destination in edges if source in layer}
            if len(layer) == 1:
                result.append([index, jump, min(layer)])
    return result


def metrics(forecast, windows, signs, globally_possible):
    matching = sum(signs[b][j] == sign for b, j, sign in forecast)
    assert not globally_possible or matching == len(forecast)
    late = [(b, j) for b, j, _ in forecast if j >= LATE]
    distinct_contexts = {windows[b][j - 1] for b, j in late}
    bodies = len({b for b, _ in late})
    score = len(distinct_contexts) if globally_possible and bodies >= 2 else 0
    return {
        "global": globally_possible, "forecast": len(forecast), "correct": matching,
        "late": len(late), "late_bodies": bodies, "distinct_late_windows": len(distinct_contexts),
        "score": score,
    }


def procedure(traces, p, f, independent=False):
    windows, signs = panel_data(traces, p, f)
    table = learn(windows[:TRAIN], signs[:TRAIN])
    anchors = [body[0] for body in signs[TRAIN:]]
    forecasts = project(table, windows[TRAIN:], anchors) if table is not None else []
    if independent and table is not None:
        assert forecasts == independent_projection(table, windows[TRAIN:], anchors)
    result = metrics(forecasts, windows, signs, learn(windows, signs) is not None)
    return result, forecasts


def short_oracle():
    queries = []
    for options in itertools.product((None, 0, 1), repeat=4):
        transition = {
            key: bit for key, bit in zip(itertools.product(((1, 2), (2, 1)), (0, 1)), options)
            if bit is not None
        }
        for word in itertools.product(((1, 2), (2, 1)), repeat=4):
            for anchor in (0, 1):
                valid = []
                for path in itertools.product((0, 1), repeat=len(word)):
                    previous = anchor
                    for window, actual in zip(word, path):
                        if transition.get((window, previous), actual) != actual:
                            break
                        previous = actual
                    else:
                        valid.append(path)
                expected = []
                for j, alternatives in enumerate(zip(*valid), 1):
                    if len(set(alternatives)) == 1:
                        expected.append([TRAIN, j, alternatives[0]])
                assert project(transition, [word], [anchor]) == expected
                assert independent_projection(transition, [word], [anchor]) == expected
                queries.append(len(expected))
    restored = {((2, 1), 0): 1, ((2, 1), 1): 1}
    word = ((1, 2), (2, 1))
    assert project(restored, [word], [0]) == [[TRAIN, 2, 1]]
    return {"paths": len(queries), "some_forecast": sum(bool(n) for n in queries), "regained": True}


def repeat_plant(chart, seed):
    rng = random.Random(seed)
    update = {}
    start = rng.randrange(2)
    bodies = []
    for length in LENGTHS:
        word = [i % 8 + 1 for i in range(length - 1)]
        state = start
        position = chart.index(66)
        cells = [66]
        for j, d in enumerate(word):
            position = (position + (-d if state else d)) % len(chart)
            cells.append(chart[position])
            key = context(word, j, 1, 1), state
            if key not in update:
                update[key] = rng.randrange(2)
            state = update[key]
        bodies.append(cells)
    return bodies


def calibrate():
    oracle = short_oracle()
    cases = []
    for case in range(16):
        label, chart = list(charts().items())[case % len(charts())]
        seed = seed_from(f"plant/{case}")
        if case < 12:
            p, f = SUPPLIED[case // 4]
            bodies, _ = plant(chart, seed, p, f, case % 2 == 0)
        else:
            p, f = 1, 1
            bodies = repeat_plant(chart, seed)
        traces = unpack_ranks(bodies, chart)
        assert traces == physical_trace(bodies, chart)
        result, _ = procedure(traces, p, f, True)
        assert result["global"] and result["forecast"] == result["correct"]
        if case >= 12:
            assert result["score"] >= 5 and result["late_bodies"] == 3
        cases.append({"case": case, "seed": seed, "chart": label, "p": p, "f": f, **result})
    return {"tiny": oracle, "cases": cases}


def seal():
    calibration_path = RESULTS / "context_forecast_controls.json"
    assert json.loads(calibration_path.read_text(encoding="utf-8"))["source"] == digest(Path(__file__))
    bodies = read_csv()
    output = {"cases": [], "csv_sha256": digest(CSV), "calibration_sha256": digest(calibration_path)}
    for label, chart in charts().items():
        traces = unpack_ranks(bodies, chart)
        for p, f in WINDOWS:
            windows, signs = panel_data(traces, p, f)
            training = learn(windows[:TRAIN], signs[:TRAIN])
            anchors = [trace[0] for trace in signs[TRAIN:]]
            forecasts = project(training, windows[TRAIN:], anchors) if training is not None else []
            output["cases"].append({"chart": label, "p": p, "f": f, "anchors": anchors,
                                    "training": training is not None, "forecast": forecasts})
    return output


def reveal(seal_hash):
    path = RESULTS / "context_forecast_seal.json"
    assert digest(path) == seal_hash
    fixed = json.loads(path.read_text(encoding="utf-8"))
    assert fixed["csv_sha256"] == digest(CSV)
    assert fixed["source"] == digest(Path(__file__))
    assert fixed["calibration_sha256"] == digest(RESULTS / "context_forecast_controls.json")
    bodies = from_physical_rows()
    assert bodies == read_csv()
    by_chart = {label: physical_trace(bodies, chart) for label, chart in charts().items()}
    output = []
    for case in fixed["cases"]:
        key = case["chart"], case["p"], case["f"]
        chart, p, f = key
        grades, checked = procedure(by_chart[chart], p, f, True)
        assert checked == case["forecast"]
        output.append({"chart": chart, "p": p, "f": f, **grades})
    observed = max(report["score"] for report in output)
    rng = random.Random(seed_from("null"))
    alternatives = []
    original = charts()["ascending"]
    for i in range(NULLS):
        seed = rng.getrandbits(64)
        packet, _ = relabel(original, bodies, seed)
        max_score = globally_possible = 0
        for chart in charts().values():
            traces = unpack_ranks(packet, chart)
            for p, f in WINDOWS:
                report, _ = procedure(traces, p, f)
                globally_possible += report["global"]
                max_score = max(max_score, report["score"])
        alternatives.append({"case": i + 1, "seed": seed, "score": max_score, "global_settings": globally_possible})
    tail = 1 + sum(row["score"] >= observed for row in alternatives)
    return {
        "seal_sha256": seal_hash, "eye": output, "best": observed, "menu": len(output),
        "null": alternatives, "tail_numerator": tail, "tail_denominator": NULLS + 1,
        "signal": observed >= 5 and tail / (NULLS + 1) <= 0.05,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("calibrate", "seal", "reveal"))
    parser.add_argument("--seal-sha256")
    args = parser.parse_args()
    start = time.perf_counter()
    if args.stage == "calibrate":
        result = calibrate()
        path = RESULTS / "context_forecast_controls.json"
    elif args.stage == "seal":
        result = seal()
        path = RESULTS / "context_forecast_seal.json"
    else:
        if not args.seal_sha256:
            parser.error("--seal-sha256 is required for reveal")
        result = reveal(args.seal_sha256)
        path = RESULTS / "context_forecast_receipt.json"
    result["seconds"] = round(time.perf_counter() - start, 6)
    result["source"] = digest(Path(__file__))
    if args.stage == "seal":
        path.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    else:
        write_json(path, result)
    print(f"{path.name}: {path.stat().st_size} bytes, {result['seconds']} s, sha256 {digest(path)}")


if __name__ == "__main__":
    main()
