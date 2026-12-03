"""Audit whether training constraints can force a longer prefix after W098 stops."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import comb
from pathlib import Path
import signal
from time import perf_counter

from experiment import DOSES, FIELD, GENERATED, LENGTH, TRAIN, RESULTS, digest, read, upstream, write
from replay import AFFINE_TABLES, trace


def known_graph(training, moves):
    graph = defaultdict(list)
    for letter, u, v in training:
        if letter in moves:
            a, b = moves[letter]
            inverse = pow(a, -1, FIELD)
            graph[u].append((v, a, b))
            graph[v].append((u, inverse, -inverse * b % FIELD))
    return graph


def symbolic_component(graph, root):
    expressions = {root: (1, 0)}
    stack = [root]
    while stack:
        u = stack.pop()
        slope, offset = expressions[u]
        for v, a, b in graph[u]:
            if v not in expressions:
                expressions[v] = a * slope % FIELD, (a * offset + b) % FIELD
                stack.append(v)
    return expressions


def compatible_root_assignments(graph, root, chart, occupied):
    """Independently traverse the graph once for each literal root coordinate."""
    assignments = []
    for value in range(FIELD):
        coordinates = {root: value}
        stack = [root]
        seen = {value: root}
        valid = True
        while stack and valid:
            u = stack.pop()
            x = coordinates[u]
            if chart.get(u, x) != x or occupied.get(x, u) != u:
                valid = False
                break
            for v, a, b in graph[u]:
                y = (a * x + b) % FIELD
                if coordinates.get(v, y) != y or seen.get(y, v) != v:
                    valid = False
                    break
                if v not in coordinates:
                    coordinates[v] = y
                    seen[y] = v
                    stack.append(v)
        if valid:
            assignments.append(coordinates)
    return assignments


def infer_components(training, moves, chart):
    graph = known_graph(training, moves)
    occupied = {x: u for u, x in chart.items()}
    todo = set(graph)
    forced = {}
    counts = Counter()
    while todo:
        root = min(todo)
        expressions = symbolic_component(graph, root)
        todo.difference_update(expressions)
        viable = []
        for value in range(FIELD):
            coordinates = {g: (a * value + b) % FIELD for g, (a, b) in expressions.items()}
            if len(set(coordinates.values())) != len(coordinates):
                continue
            if any(chart.get(g, x) != x or occupied.get(x, g) != g for g, x in coordinates.items()):
                continue
            if all(coordinates[v] == (a * coordinates[u] + b) % FIELD
                   for u, x in coordinates.items() for v, a, b in graph[u]):
                viable.append(coordinates)
        assert viable == compatible_root_assignments(graph, root, chart, occupied)
        assert viable
        counts["checked_components"] += 1
        counts["root_trials"] += FIELD
        if len(viable) == 1:
            for glyph, coordinate in viable[0].items():
                if glyph not in chart:
                    forced[glyph] = coordinate
        counts["forced_coordinates"] = len(forced)
    assert len(set({**chart, **forced}.values())) == len(chart) + len(forced)
    return forced, counts


def stronger_closure(affine, training, anchors):
    extra = {}
    counts = Counter()
    while True:
        closure = affine.close_training(FIELD, training, {**anchors, **extra})
        assert closure.conflict is None
        new, stats = infer_components(training, closure.moves, closure.coordinates)
        counts.update(stats)
        if not new:
            return closure, dict(counts)
        assert not extra.keys() & new.keys()
        extra.update(new)


def glyph_prefix(closure, connector, suffix, direct):
    source = connector
    prefix = []
    direct_steps = []
    for step, letter in enumerate(suffix, 1):
        if (letter, source) in direct:
            source = direct[letter, source]
            direct_steps.append(step)
        elif letter not in closure.moves:
            return prefix, direct_steps, [step, letter, source, "unknown_move"]
        elif source not in closure.coordinates:
            return prefix, direct_steps, [step, letter, source, "unknown_source_coordinate"]
        else:
            a, b = closure.moves[letter]
            coordinate = (a * closure.coordinates[source] + b) % FIELD
            if coordinate not in closure.labels:
                return prefix, direct_steps, [step, letter, source, "unknown_destination_label"]
            source = closure.labels[coordinate]
        prefix.append(source)
    return prefix, direct_steps, None


def coordinate_prefix(closure, connector, suffix, direct):
    source, x = connector, closure.coordinates.get(connector)
    prefix = []
    for letter in suffix:
        target = direct.get((letter, source))
        if target is not None and target in closure.coordinates:
            y = closure.coordinates[target]
        elif letter in closure.moves and x is not None:
            a, b = closure.moves[letter]
            y = (a * x + b) % FIELD
        else:
            break
        prefix.append(y)
        source, x = closure.labels.get(y), y
    return prefix


def predict():
    w017 = upstream("W017/affine_quote_moves")
    packets_file = GENERATED / "packets.json"
    cases = {}
    for packet in read(packets_file):
        training = [tuple(edge) for edge in packet["training"]]
        direct = {(letter, u): v for letter, u, v in training}
        assert len(direct) == len(training)
        rows = {}
        for dose in DOSES:
            closure, counts = stronger_closure(w017, training, dict(packet["anchors"][:dose]))
            prefix, direct_steps, stop = glyph_prefix(closure, packet["connector"], packet["suffix_letters"], direct)
            coords = coordinate_prefix(closure, packet["connector"], packet["suffix_letters"], direct)
            rows[str(dose)] = {
                "prefix": prefix,
                "stop": stop,
                "direct_steps": direct_steps,
                "coordinate_prefix": coords,
                "known_moves": len(closure.moves),
                "known_coordinates": len(closure.coordinates),
                "component_checks": counts,
            }
        cases[packet["rune"]] = rows
    path = GENERATED / "frontier_predictions.json"
    write(path, {"script": digest(Path(__file__)), "packets": digest(packets_file), "cases": cases})
    return {"frontier_predictions": digest(path)}


def labelled_tables(chart, key):
    coords = {label: x for x, label in enumerate(chart)}
    return {letter: [chart[AFFINE_TABLES[tuple(move)][coords[label]]] for label in range(FIELD)]
            for letter, move in key.items()}


def alternative_trace(packet, answer, dose, chart, key, prefix):
    assert sorted(chart) == list(range(FIELD))
    assert len(set(move[0] for move in key.values())) == len(key)
    assert all(chart[x] == glyph for glyph, x in packet["anchors"][:dose])
    path = trace(answer["quote"], labelled_tables(chart, key), chart[answer["start"]])
    stop = TRAIN + 1 + len(prefix)
    assert path[:stop] == answer["path"][:stop]
    assert path[TRAIN + 1:stop] == prefix
    assert path[stop] != answer["path"][stop]
    for i, (letter, u, v) in enumerate(zip(answer["quote"], path, path[1:])):
        x, y = chart.index(u), chart.index(v)
        a, b = key[letter]
        assert y == (a * x + b) % FIELD, i
    return {
        "step": len(prefix) + 1,
        "true_glyph": answer["path"][stop],
        "alternate_glyph": path[stop],
        "alternate_path_sha256": sha256(bytes(path)).hexdigest(),
    }


def changed_map(packet, answer, dose, prefix):
    quote, chart, planted = answer["quote"], answer["chart"], answer["key"]
    path = answer["path"]
    index = TRAIN + len(prefix)
    letter = quote[index]
    occupied = {move[0] for current, move in planted.items() if current != letter}
    source = chart.index(path[index])
    target = chart.index(path[index + 1])
    fixed = [(chart.index(u), chart.index(v)) for current, u, v in packet["training"] if current == letter]
    # Prior suffix cells must stay exact too, even if a future predictor is weaker than its model.
    fixed += [(chart.index(path[i]), chart.index(path[i + 1]))
              for i in range(TRAIN, index) if quote[i] == letter]
    for (a, b), table in AFFINE_TABLES.items():
        if a not in occupied and table[source] != target and all(table[x] == y for x, y in fixed):
            witness = alternative_trace(packet, answer, dose, chart, {**planted, letter: (a, b)}, prefix)
            return {**witness, "kind": "affine_map", "letter": letter, "replacement": [a, b]}
    return None


def first_stop_witness(packet, answer, prefix, dose):
    if len(prefix) == LENGTH - TRAIN:
        return None
    blocked = answer["path"][TRAIN + len(prefix) + 1]
    pinned = set(answer["path"][:TRAIN + 1]) | {glyph for glyph, _ in packet["anchors"][:dose]} | set(prefix)
    spare = set(range(FIELD)) - pinned - {blocked}
    if blocked not in pinned and spare:
        chart = list(answer["chart"])
        other = min(spare)
        x, y = chart.index(blocked), chart.index(other)
        chart[x], chart[y] = chart[y], chart[x]
        witness = alternative_trace(packet, answer, dose, chart, answer["key"], prefix)
        return {**witness, "kind": "chart_names", "swapped_glyphs": [blocked, other], "swapped_coordinates": [x, y]}
    return changed_map(packet, answer, dose, prefix)


def oracle(packet, answer):
    chart = answer["chart"]
    fixed = {letter: {} for letter in answer["key"]}
    for letter, u, v in packet["training"]:
        fixed[letter][chart.index(u)] = chart.index(v)
    domains = {
        letter: [key for key, table in AFFINE_TABLES.items() if all(table[x] == y for x, y in pairs.items())]
        for letter, pairs in fixed.items()
    }
    forced_slopes = {domain[0][0] for domain in domains.values() if len(domain) == 1}
    underdetermined = 0
    for letter, domain in domains.items():
        if len(domain) == 1:
            assert len(fixed[letter]) >= 2
        else:
            assert len(fixed[letter]) < 2 and {a for a, _ in domain} == set(range(1, FIELD))
            domains[letter] = [(a, b) for a, b in domain if a not in forced_slopes]
            underdetermined += 1
        assert tuple(answer["key"][letter]) in domains[letter]
    assert len(forced_slopes) + underdetermined == len(domains) <= FIELD - 1
    x = chart.index(packet["connector"])
    prefix = []
    for step, letter in enumerate(packet["suffix_letters"], 1):
        targets = {AFFINE_TABLES[move][x] for move in domains[letter]}
        if len(targets) > 1:
            witness = changed_map(packet, answer, DOSES[-1], prefix)
            assert witness and witness["alternate_glyph"] in {chart[y] for y in targets}
            return {
                "prefix": prefix,
                "first_stop": {"step": step, "letter": letter, "trained_sources": len(fixed[letter]),
                               "target_count": len(targets), "possible_glyphs": sorted(chart[y] for y in targets)},
                "witness": witness,
            }
        x = targets.pop()
        prefix.append(chart[x])
    return {"prefix": prefix, "first_stop": None, "witness": None}


def swap_curve(case):
    curve = [0] * (LENGTH - TRAIN + 1)
    learned = case["predictions"]["32"]["moves"]
    for letter in learned:
        row = case["swaps"]["letters"][letter]
        m = len(row["untrained_coordinates"])
        for length in range(len(curve)):
            untouched = m - sum(first <= length for first in row["suffix_first_uses"].values())
            by_complement = comb(m, 2) - comb(untouched, 2)
            assert by_complement == sum(n for first, n in row["first_divergence_histogram"].items()
                                        if int(first) <= length)
            curve[length] += by_complement
    assert curve[-1] == case["swaps"]["doses"]["32"]["active"]
    assert curve[len(case["predictions"]["32"]["prefix"])] == case["swaps"]["doses"]["32"]["detected"]
    return curve


def grade(seal):
    forecast_file = GENERATED / "frontier_predictions.json"
    assert digest(forecast_file) == seal
    forecast = read(forecast_file)
    packet_file = GENERATED / "packets.json"
    assert forecast["packets"] == digest(packet_file)
    assert forecast["script"] == digest(Path(__file__))
    answers_file = GENERATED / "evaluator.json"
    grade_file = RESULTS / "whole_suffix.json"
    graded = read(grade_file)
    assert graded["evaluator_sha256"] == digest(answers_file)
    cases = {}
    for packet, answer, case in zip(read(packet_file), read(answers_file), graded["cases"]):
        rune = packet["rune"]
        rows = forecast["cases"][rune]
        true_suffix = answer["path"][TRAIN + 1:]
        oracle_result = oracle(packet, answer)
        assert oracle_result["prefix"] == true_suffix[:len(oracle_result["prefix"])]
        for dose, row in rows.items():
            prefix = row["prefix"]
            old = case["predictions"][dose]["prefix"]
            assert old == prefix[:len(old)] and prefix == true_suffix[:len(prefix)]
            coords = [answer["chart"].index(u) for u in true_suffix]
            assert row["coordinate_prefix"] == coords[:len(row["coordinate_prefix"])]
            assert len(prefix) <= len(oracle_result["prefix"])
            row["first_stop_witness"] = first_stop_witness(packet, answer, prefix, int(dose))
            if len(prefix) < len(true_suffix):
                row["blocked_glyph_seen_in_training"] = true_suffix[len(prefix)] in answer["path"][:TRAIN + 1]
        curve = swap_curve(case)
        cases[rune] = {
            "doses": rows,
            "full_chart_oracle": oracle_result,
            "swap_detection_curve": curve,
            "detections_by_stronger_prefix": curve[len(rows["32"]["prefix"])],
            "detections_by_oracle_prefix": curve[len(oracle_result["prefix"])],
        }
    pooled_curve = [sum(case["swap_detection_curve"][length] for case in cases.values())
                    for length in range(LENGTH - TRAIN + 1)]
    active = pooled_curve[-1]
    summaries = {
        "packet_curves_at_75_percent_common_prefix": next(k for k, n in enumerate(pooled_curve) if 4 * n >= 3 * active),
        "pooled_curve": pooled_curve,
        "oracle_at_least_eight": sum(len(case["full_chart_oracle"]["prefix"]) >= 8 for case in cases.values()),
        "detections_by_stronger_prefix": sum(case["detections_by_stronger_prefix"] for case in cases.values()),
        "detections_by_oracle_prefix": sum(case["detections_by_oracle_prefix"] for case in cases.values()),
        "witnesses_by_dose": {str(dose): sum(case["doses"][str(dose)]["first_stop_witness"] is not None
                                            for case in cases.values()) for dose in DOSES},
    }
    receipt = {"script_sha256": digest(Path(__file__)), "forecast_sha256": seal,
               "primary_sha256": digest(grade_file), "cases": cases, "summary": summaries}
    write(RESULTS / "frontier.json", receipt)
    return summaries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("predict", "grade"))
    parser.add_argument("--seal")
    args = parser.parse_args()
    if args.phase == "grade" and not args.seal:
        parser.error("grade needs the previously recorded predictions SHA-256")
    signal.alarm(300)
    start = perf_counter()
    first = predict() if args.phase == "predict" else grade(args.seal)
    print(json.dumps({**first, "seconds": round(perf_counter() - start, 3)}))


if __name__ == "__main__":
    main()
