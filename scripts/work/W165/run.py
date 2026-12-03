"""Calibrate, seal held-out predictions, then evaluate the fixed W165 menu."""

import argparse
import itertools
import json
import random
import time
from collections import Counter
from pathlib import Path

from parity_replay import (
    ParityGraph, certificate, from_physical_rows, physical_trace,
)
from wheel import (
    CSV, LENGTHS, MESSAGES, NAMES, RESULTS, SIZE, TRAIN, charts, digest,
    distances, evaluate_phase, forecast, observed, read_csv, replay_bits,
    unpack_ranks, write_json,
)


SEED = 20261203165
HALF = SIZE // 2
PHASES = ("training", "anchored", "all")
MODES = ("free", "common")


def validate(system, graph):
    assert (system.rank, system.solutions) == (graph.rank, graph.solutions)


def run_phase(traces, training, phase, half, common):
    ds = distances(traces)
    known = observed(traces, training, phase)
    system, eqs = evaluate_phase(ds, known, half, common)
    graph = ParityGraph(ds, known, half, common)
    validate(system, graph)
    forecasts = forecast(eqs, known, system, training)
    assert forecasts == graph.forecast(known, training)
    if phase == "all" and system.feasible:
        replay_bits(traces, half, common, system.witness())
        graph.replay(traces)
    return system, forecasts


def outcomes(traces, common):
    result = {}
    for phase in PHASES:
        system, forecasts = run_phase(traces, TRAIN, phase, HALF, common)
        result[phase] = {
            "rank": system.rank, "solutions": system.solutions,
            "proof_terms": len(system.contradiction or []),
            "forecast": len(forecasts),
            "matching": sum(traces[b][j][1] == bit for b, j, bit in forecasts),
        }
    return result


def census(size):
    half = size // 2
    chart = tuple(range(size))
    jumps = tuple(itertools.product(range(1, half + 1), (0, 1)))
    bodies = tuple(itertools.product(jumps, repeat=2))
    for body in bodies:
        cells = [0]
        for distance, sign in body:
            cells.append((cells[-1] + (-1 if sign else 1) * distance) % size)
        assert physical_trace([cells], chart) == (body,)
        assert unpack_ranks([cells], chart) == (body,)
    totals = {"wheel": size, "ordered_trace_pairs": len(bodies) ** 2}
    for mode in MODES:
        common = mode == "common"
        possible_signs = {}
        for ds in itertools.product(range(1, half + 1), repeat=4):
            counts = Counter()
            for bits in itertools.product((0, 1), repeat=2 * half + (1 if common else 2)):
                word = []
                for b in range(2):
                    state = bits[2 * half + (0 if common else b)]
                    for d in ds[2 * b:2 * b + 2]:
                        word.append(bits[d - 1] ^ state)
                        state ^= bits[half + d - 1]
                counts[tuple(word)] += 1
            possible_signs[ds] = counts
        totals[mode] = Counter()
        for first, second in itertools.product(bodies, repeat=2):
            traces = first, second
            ds, signs = zip(*first, *second)
            literal = possible_signs[ds]
            all_rows, _ = run_phase(traces, 1, "all", half, common)
            conditioned, predictions = run_phase(traces, 1, "anchored", half, common)
            training, _ = run_phase(traces, 1, "training", half, common)
            matching_keys = sum(count for word, count in literal.items() if word[:2] == signs[:2])
            assert training.solutions == matching_keys
            alternatives = {
                sign: literal[(*signs[:3], sign)] for sign in (0, 1)
            }
            options = [sign for sign, count in alternatives.items() if count]
            expected = [[1, 1, options[0]]] if len(options) == 1 else []
            assert predictions == expected
            assert conditioned.solutions == sum(alternatives.values())
            assert all_rows.solutions == literal[signs]
            totals[mode]["feasible_global"] += all_rows.feasible
            totals[mode]["infeasible_training"] += not training.feasible
            totals[mode]["infeasible_after_disclosure"] += training.feasible and not conditioned.feasible
            totals[mode]["forced"] += len(options) == 1
            totals[mode]["unforced"] += len(options) == 2
    return totals


def plant(chart, seed, make_common):
    rng = random.Random(seed)
    orientation = [rng.randrange(2) for _ in range(HALF)]
    toggles = [rng.randrange(2) for _ in range(HALF)]
    if make_common:
        starts = [rng.randrange(2)] * len(NAMES)
    else:
        starts = [rng.randrange(2) for _ in NAMES]
        if len(set(starts)) == 1:
            starts[-1] ^= 1
    traces, bodies = [], []
    for length, state in zip(LENGTHS, starts):
        position = chart.index(66)
        cells, trace = [66], []
        for _ in range(length - 1):
            d = rng.randint(1, HALF)
            sign = orientation[d - 1] ^ state
            trace.append((d, sign))
            position = (position + (-d if sign else d)) % SIZE
            cells.append(chart[position])
            state ^= toggles[d - 1]
        traces.append(tuple(trace))
        bodies.append(tuple(cells))
    assert unpack_ranks(bodies, chart) == tuple(traces)
    assert physical_trace(bodies, chart) == tuple(traces)
    return tuple(bodies), tuple(traces)


def relabel(chart, bodies, seed):
    roster = [rank for rank in range(SIZE) if rank != 66]
    image = roster.copy()
    random.Random(seed).shuffle(image)
    permutation = dict(zip(roster, image))
    permutation[66] = 66
    return (
        tuple(tuple(permutation[glyph] for glyph in body) for body in bodies),
        tuple(permutation[glyph] for glyph in chart),
    )


def flip_one(traces, seed, flip_training):
    choices = [
        (b, j) for b, trace in enumerate(traces) for j in range(len(trace))
        if (b < TRAIN if flip_training else b >= TRAIN and j > 0)
    ]
    b, j = random.Random(seed).choice(choices)
    mutated = [list(trace) for trace in traces]
    d, sign = mutated[b][j]
    mutated[b][j] = d, sign ^ 1
    return tuple(tuple(trace) for trace in mutated), (b, j)


def menu(bodies):
    return {
        label: {mode: outcomes(unpack_ranks(bodies, chart), mode == "common") for mode in MODES}
        for label, chart in charts().items()
    }


def calibrate():
    rng = random.Random(SEED)
    literal = [census(size) for size in (3, 5, 7)]
    controls = []
    for case in range(16):
        label, chart = list(charts().items())[case % len(charts())]
        seeds = [rng.getrandbits(64) for _ in range(3)]
        make_common = case % 2 == 0
        bodies, traces = plant(chart, seeds[0], make_common)
        planted = menu(bodies)
        relabeled, new_chart = relabel(chart, bodies, seeds[1])
        direct = outcomes(unpack_ranks(relabeled, new_chart), make_common)
        assert physical_trace(relabeled, new_chart) == traces
        assert direct["all"]["solutions"]
        flipped, changed = flip_one(traces, seeds[2], case < 8)
        flips = {mode: outcomes(flipped, mode == "common") for mode in MODES}
        assert planted[label]["free"]["all"]["solutions"]
        if make_common:
            assert planted[label]["common"]["all"]["solutions"]
        for result in planted[label].values():
            if result["all"]["solutions"]:
                assert result["anchored"]["forecast"] == result["anchored"]["matching"]
        assert not flips["free"]["all"]["solutions"]
        controls.append({
            "case": case + 1, "seeds": seeds, "true_chart": label, "common_start_plant": make_common,
            "planted_menu": planted, "relabeled_menu": menu(relabeled),
            "true_relabeled_chart": direct, "sign_flip_location": changed, "flipped": flips,
        })
    return {"seed": SEED, "literal_census": literal, "controls": controls}


def source_pins():
    paths = sorted(Path(__file__).parent.glob("*.py"))
    return {path.name: digest(path) for path in paths if path.name in {
        "run.py", "wheel.py", "parity_replay.py",
    }}


def seal():
    calibration = RESULTS / "calibration.json"
    assert json.loads(calibration.read_text(encoding="utf-8"))["sources"] == source_pins()
    bodies = read_csv()
    result = {
        "csv_sha256": digest(CSV), "calibration_sha256": digest(calibration),
        "sources": source_pins(), "messages": NAMES, "cases": [],
    }
    for label, chart in charts().items():
        traces = unpack_ranks(bodies, chart)
        magnitudes = distances(traces)
        for mode in MODES:
            data = {"chart": label, "order": chart, "mode": mode}
            for phase in PHASES[:2]:
                known = observed(traces, TRAIN, phase)
                common = mode == "common"
                system, eqs = evaluate_phase(magnitudes, known, HALF, common)
                data[phase] = system.record()
                if phase == "anchored":
                    data["forecasts"] = forecast(eqs, known, system, TRAIN)
                    data["anchors"] = [known[b, 0] for b in range(TRAIN, len(NAMES))]
                    data["holdout_candidates"] = sum(len(ds) - 1 for ds in magnitudes[TRAIN:])
            result["cases"].append(data)
    return result


def reveal(seal_hash):
    path = RESULTS / "forecast_seal.json"
    assert digest(path) == seal_hash
    sealed = json.loads(path.read_text(encoding="utf-8"))
    assert sealed["sources"] == source_pins()
    assert sealed["csv_sha256"] == digest(CSV)
    assert sealed["calibration_sha256"] == digest(RESULTS / "calibration.json")
    bodies = from_physical_rows()
    assert bodies == read_csv()
    result = {"forecast_sha256": seal_hash, "json_sha256": digest(MESSAGES), "cases": []}
    for entry in sealed["cases"]:
        chart = tuple(entry["order"])
        assert chart == charts()[entry["chart"]]
        traces = physical_trace(bodies, chart)
        assert traces == unpack_ranks(bodies, chart)
        common = entry["mode"] == "common"
        detail = {key: entry[key] for key in ("chart", "mode", "holdout_candidates", "anchors")}
        for phase in PHASES:
            system, predictions = run_phase(traces, TRAIN, phase, HALF, common)
            if phase != "all":
                assert json.dumps(entry[phase]) == json.dumps(system.record())
            detail[phase] = system.record()
            if system.contradiction:
                detail[phase]["certificate_cells"] = certificate(
                    system.contradiction, bodies, chart, common,
                )
            if phase == "anchored":
                assert predictions == entry["forecasts"]
        sealed_forecasts = entry["forecasts"]
        detail["forecast_count"] = len(sealed_forecasts)
        detail["correct"] = sum(traces[b][j][1] == sign for b, j, sign in sealed_forecasts)
        detail["unforced"] = entry["holdout_candidates"] - len(sealed_forecasts) if (
            detail["anchored"]["solutions"] > 0
        ) else None
        detail["sign_replayed"] = bool(detail["all"]["solutions"])
        result["cases"].append(detail)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("calibrate", "seal", "reveal"))
    parser.add_argument("--seal-sha256")
    args = parser.parse_args()
    start = time.perf_counter()
    if args.stage == "calibrate":
        result = calibrate()
        result["sources"] = source_pins()
        filename = "calibration.json"
    elif args.stage == "seal":
        result = seal()
        filename = "forecast_seal.json"
    else:
        if not args.seal_sha256:
            parser.error("--seal-sha256 is required for reveal")
        result = reveal(args.seal_sha256)
        filename = "receipt.json"
    result["seconds"] = round(time.perf_counter() - start, 6)
    path = RESULTS / filename
    write_json(path, result)
    print(f"{filename}: {path.stat().st_size} bytes, {result['seconds']} s, sha256 {digest(path)}")


if __name__ == "__main__":
    main()
