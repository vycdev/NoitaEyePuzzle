"""Measure chart supervision chosen from training graph structure before coordinates are revealed."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import random
import signal
from time import perf_counter

from cycle_preserving import planted_tables
from experiment import DOSES, FIELD, GENERATED, RESULTS, digest, read, upstream, write
from replay import trace
from training_length import detect_swaps, independent_forecast, select_swap_witnesses

SEED = 20261203498
TAIL = 32


def prepare():
    main = read(RESULTS / "whole_suffix.json")
    fresh = read(RESULTS / "training_length.json")
    original_packet, long_packet = GENERATED / "packets.json", GENERATED / "fresh_packets.json"
    assert digest(original_packet) == main["packets_sha256"]
    assert digest(long_packet) == fresh["packets_sha256"]
    rows = [{"id": f"short/{case['rune']}", "training": case["training"], "suffix": case["suffix_letters"]}
            for case in read(original_packet)]
    rows += [{"id": f"long/{case['id']}", "training": case["frames"]["384"], "suffix": case["suffix"]}
             for case in read(long_packet)["packets"]]
    out = GENERATED / "anchor_planner_inputs.json"
    write(out, rows)
    return {"planner_inputs": digest(out), "cases": len(rows)}


def graph_data(training):
    by_letter = defaultdict(list)
    for letter, u, v in training:
        by_letter[letter].append((u, v))
    edges, components, two_pair_requirements = {}, {}, {}
    for letter, pairs in sorted(by_letter.items()):
        adjacent = defaultdict(set)
        for u, v in pairs:
            adjacent[u].add(v)
            adjacent[v].add(u)
        remaining = set(adjacent)
        masks = []
        while remaining:
            g = min(remaining)
            group = {g}
            stack = [g]
            while stack:
                u = stack.pop()
                for v in adjacent[u] - group:
                    group.add(v)
                    stack.append(v)
            remaining.difference_update(group)
            masks.append(sum(1 << name for name in group))
        components[letter] = masks
        edges[letter] = [(1 << u) | (1 << v) for u, v in pairs]
        two_pair_requirements[letter] = set(
            edges[letter][i] | edges[letter][j]
            for i, j in combinations(range(len(pairs)), 2) if pairs[i][0] != pairs[j][0]
        )
        assert len({u for u, _ in pairs}) == len(pairs)
    return edges, components, two_pair_requirements


def reachability(anchored, edges, components):
    known = anchored
    learned = set()
    while True:
        old = known, len(learned)
        for letter, pair_masks in edges.items():
            if letter not in learned:
                matches = 0
                for mask in pair_masks:
                    if mask & known == mask:
                        matches += 1
                        if matches == 2:
                            learned.add(letter)
                            break
            if letter in learned:
                for mask in components[letter]:
                    if mask & known:
                        known |= mask
        if old == (known, len(learned)):
            return known, learned


def popcount(mask):
    return bin(mask).count("1")


def plan_one(training, suffix, order):
    edges, components, requirements = graph_data(training)
    weights = Counter(suffix)
    vertices = {g for _, u, v in training for g in (u, v)}
    plan = []
    anchored = 0
    cache = {}

    def infer(mask):
        if mask not in cache:
            cache[mask] = reachability(mask, edges, components)
        return cache[mask]

    def random_choice(known):
        return next((1 << g for g in order if not (known >> g & 1)),
                    next(1 << g for g in order if not (anchored >> g & 1)))

    def append(bundle):
        nonlocal anchored
        assert not anchored & bundle
        for g in range(FIELD):
            if bundle >> g & 1:
                plan.append(g)
        anchored |= bundle

    for dose in DOSES:
        for _ in range(4):
            known, _ = infer(anchored)
            append(random_choice(known))
        while len(plan) < dose:
            available = dose - len(plan)
            known, learned = infer(anchored)
            candidates = {1 << g for g in vertices if not (known >> g & 1)}
            for letter, bundles in requirements.items():
                if letter in learned or not bundles:
                    continue
                new = min((mask & ~known for mask in bundles), key=lambda mask: (popcount(mask), mask))
                if 0 < popcount(new) <= available:
                    candidates.add(new)
            if not candidates:
                append(random_choice(known))
                continue

            def rank(bundle):
                after, maps = infer(anchored | bundle)
                cost = popcount(bundle)
                return (12 * sum(weights[letter] for letter in maps - learned) // cost,
                        12 * (popcount(after) - popcount(known)) // cost, -cost, -bundle)

            append(max(candidates, key=rank))
    known_by_dose = {}
    for dose in DOSES:
        mask = sum(1 << glyph for glyph in plan[:dose])
        known, maps = infer(mask)
        known_by_dose[dose] = {"glyphs": [g for g in range(FIELD) if known >> g & 1], "maps": sorted(maps)}
    return {"names": plan, "reachable": known_by_dose}


def plan():
    rng = random.Random(SEED)
    input_file = GENERATED / "anchor_planner_inputs.json"
    plans = {}
    for case in read(input_file):
        order = list(range(FIELD))
        rng.shuffle(order)
        plans[case["id"]] = plan_one(case["training"], case["suffix"], order)
    out = GENERATED / "anchor_plans.json"
    write(out, {"runner": digest(Path(__file__)), "planner_inputs": digest(input_file), "plans": plans})
    return {"request_seal": digest(out)}


def get_inputs():
    seen = read(RESULTS / "whole_suffix.json")
    fresh = read(RESULTS / "training_length.json")
    main_evaluator, fresh_evaluator = GENERATED / "evaluator.json", GENERATED / "fresh_evaluator.json"
    assert digest(main_evaluator) == seen["evaluator_sha256"] and digest(fresh_evaluator) == fresh["evaluator_sha256"]
    main = {f"short/{case['rune']}": case for case in read(main_evaluator)}
    long = {f"long/{case['id']}": case for case in read(fresh_evaluator)}
    return {**main, **long}


def reveal(seal):
    requests_file = GENERATED / "anchor_plans.json"
    assert digest(requests_file) == seal
    selected = read(requests_file)
    assert selected["runner"] == digest(Path(__file__))
    input_file = GENERATED / "anchor_planner_inputs.json"
    assert selected["planner_inputs"] == digest(input_file)
    answers = get_inputs()
    inputs = []
    for case in read(input_file):
        answer = answers[case["id"]]
        names = selected["plans"][case["id"]]["names"]
        assert len(names) == len(set(names)) == DOSES[-1]
        anchors = [(g, answer["chart"].index(g)) for g in names]
        inputs.append({**case, "anchors": anchors, "connector": answer["path"][-TAIL - 1]})
    out = GENERATED / "anchor_request_packets.json"
    write(out, {"request_seal": seal, "cases": inputs})
    return {"revealed_packets": digest(out)}


def predict():
    w017 = upstream("W017/affine_quote_moves")
    input_file = GENERATED / "anchor_request_packets.json"
    selected = {}
    for case in read(input_file)["cases"]:
        rows = {}
        edges = [tuple(edge) for edge in case["training"]]
        for dose in DOSES:
            closure = w017.close_training(FIELD, edges, dict(case["anchors"][:dose]))
            assert closure.conflict is None
            source = case["connector"]
            prefix = []
            reason = None
            for letter in case["suffix"]:
                target, _, reason = w017.predict(FIELD, closure, letter, source)
                if reason is not None:
                    break
                prefix.append(target)
                source = target
            rows[dose] = {"prefix": prefix, "reason": reason, "coordinates": len(closure.coordinates),
                          "moves": closure.moves, "charted_glyphs": sorted(closure.coordinates)}
        selected[case["id"]] = rows
    out = GENERATED / "anchor_request_predictions.json"
    write(out, {"runner": digest(Path(__file__)), "packets": digest(input_file), "cases": selected})
    return {"predictions": digest(out)}


def baseline_forecasts():
    main_file, fresh_file = GENERATED / "predictions.json", GENERATED / "fresh_predictions.json"
    assert digest(main_file) == read(RESULTS / "whole_suffix.json")["sealed_predictions_sha256"]
    assert digest(fresh_file) == read(RESULTS / "training_length.json")["predictions_sha256"]
    short = {f"short/{case['rune']}": case["predictions"] for case in read(main_file)["cases"]}
    long = {f"long/{case_id}": score["384"] for case_id, score in read(fresh_file)["cases"].items()}
    return {**short, **long}


def grade(seal):
    prior = upstream("W032/affine_counterkeys")
    input_file = GENERATED / "anchor_request_packets.json"
    request_file = GENERATED / "anchor_plans.json"
    forecast_file = GENERATED / "anchor_request_predictions.json"
    assert digest(forecast_file) == seal
    revealed, forecasts = read(input_file), read(forecast_file)
    assert digest(request_file) == revealed["request_seal"]
    assert digest(input_file) == forecasts["packets"] and forecasts["runner"] == digest(Path(__file__))
    plans = read(request_file)["plans"]
    answers, baseline = get_inputs(), baseline_forecasts()
    cases = {}
    audited_swaps = 0
    for case in revealed["cases"]:
        case_id = case["id"]
        answer = answers[case_id]
        quote, chart, path = answer["quote"], answer["chart"], answer["path"]
        split = len(quote) - TAIL
        assert case["connector"] == path[split] and case["suffix"] == quote[split:]
        tables = planted_tables(chart, answer["key"])
        assert trace(quote, tables, path[0]) == path
        training = [tuple(edge) for edge in case["training"]]
        assert training == sorted(set(zip(quote[:split], path[:split], path[1:split + 1])))
        fixed = {letter: {} for letter in tables}
        for letter, u, v in training:
            fixed[letter][u] = v
        census = detect_swaps(case["suffix"], path[split:], fixed)
        totals = sum(row[0] for row in census.values())
        active = sum(row[1][-1] for row in census.values())
        seed = answer["seeds"]["shuffle"] if case_id.startswith("short/") else answer["seeds"][-1]
        coords = {g: x for x, g in enumerate(chart)}
        control, _, accidental = prior.complete_counterkey(sorted(tables), training, coords, seed)
        shuffled = {letter: [chart[table[coords[g]]] for g in range(FIELD)] for letter, table in control.items()}
        shuffled_path = trace(quote, shuffled, path[0])
        assert shuffled_path[:split + 1] == path[:split + 1]
        assert [g for g, _ in case["anchors"]] == plans[case_id]["names"]
        forecast = forecasts["cases"][case_id]
        rows = {}
        witnesses = set()
        for dose in map(str, DOSES):
            altered = forecast[dose]
            original = baseline[case_id][dose]
            independent = independent_forecast(case, training, int(dose))
            assert independent == {name: altered[name] for name in ("prefix", "reason", "coordinates")} | {
                "moves": {letter: tuple(move) for letter, move in altered["moves"].items()}
            }
            symbolic = plans[case_id]["reachable"][dose]
            assert symbolic["glyphs"] == altered["charted_glyphs"] and symbolic["maps"] == sorted(altered["moves"])
            rows[dose] = {}
            for name, result in (("chosen", altered), ("random", original)):
                prefix = result["prefix"]
                length = len(prefix)
                assert prefix == path[split + 1:split + 1 + length]
                detected = sum(row[1][length] for row in census.values())
                rows[dose][name] = {
                    "length": length, "reason": result.get("reason", (result.get("stop") or {}).get("reason")),
                    "chart_coordinates": result.get("coordinates_known", result.get("coordinates")),
                    "learned_maps": len(result["moves"]), "detected": detected,
                    "shuffle_matches": prefix == shuffled_path[split + 1:split + 1 + length],
                }
                witnesses.update(select_swap_witnesses(census, census, length))
        for first, (letter, u, v) in witnesses:
            table = list(tables[letter])
            table[u], table[v] = table[v], table[u]
            alt = trace(quote, {**tables, letter: table}, path[0])
            assert alt[:split + 1] == path[:split + 1]
            actual = next((i for i in range(1, TAIL + 1) if alt[split + i] != path[split + i]), TAIL + 1)
            assert actual == first
            audited_swaps += 1
        cases[case_id] = {"active": active, "all_swaps": totals, "doses": rows, "accidental_affine_shuffle_maps": len(accidental)}

    summaries = {}
    for cohort in ("short", "long"):
        cohort_rows = [case for key, case in cases.items() if key.startswith(cohort + "/")]
        doses = {}
        for dose in map(str, DOSES):
            comparisons = {}
            for arm in ("chosen", "random"):
                rows = [case["doses"][dose][arm] for case in cohort_rows]
                comparisons[arm] = {"eight": sum(row["length"] >= 8 for row in rows),
                                    "nonempty": sum(row["length"] > 0 for row in rows),
                                    "full": sum(row["length"] == TAIL for row in rows),
                                    "detected": sum(row["detected"] for row in rows),
                                    "shuffle_matches": sum(row["shuffle_matches"] for row in rows),
                                    "length_sum": sum(row["length"] for row in rows),
                                    "chart_coordinates": sum(row["chart_coordinates"] for row in rows)}
            doses[dose] = comparisons
        summaries[cohort] = {"n": len(cohort_rows), "doses": doses,
                             "active": sum(case["active"] for case in cohort_rows),
                             "all_swaps": sum(case["all_swaps"] for case in cohort_rows)}
    long = summaries["long"]
    chosen, baseline = (long["doses"]["32"][mark] for mark in ("chosen", "random"))
    passed = long["n"] == 64 and chosen["eight"] >= 48 and 20 * (chosen["detected"] - baseline["detected"]) >= long["active"]
    receipt = {"script_sha256": digest(Path(__file__)), "seed": SEED, "request_seal": revealed["request_seal"],
               "revealed_packets_sha256": digest(input_file), "forecast_sha256": seal,
               "cases": cases, "summary": summaries, "audited_swaps": audited_swaps, "passes": passed}
    write(RESULTS / "anchor_requests.json", receipt)
    return {"summary": summaries, "audited_swaps": audited_swaps, "passes": passed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("prepare", "plan", "reveal", "predict", "grade"))
    parser.add_argument("--seal")
    args = parser.parse_args()
    if args.phase in ("reveal", "grade") and not args.seal:
        parser.error("this stage needs the previously recorded SHA-256")
    signal.alarm(300)
    start = perf_counter()
    if args.phase in ("reveal", "grade"):
        summary = {"reveal": reveal, "grade": grade}[args.phase](args.seal)
    else:
        summary = {"prepare": prepare, "plan": plan, "predict": predict}[args.phase]()
    print(json.dumps({**summary, "seconds": round(perf_counter() - start, 3)}))


if __name__ == "__main__":
    main()
