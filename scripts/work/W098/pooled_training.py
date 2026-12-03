"""Check whether short independently reset training bodies replace one long crib."""

import argparse
from collections import Counter
from itertools import combinations
import json
from math import comb
from pathlib import Path
import random
import signal
from time import perf_counter

from cycle_preserving import planted_tables
from experiment import FIELD, GENERATED, RESULTS, digest, read, upstream, write
from paired_runs import AXES, DOSES, TAIL, TRAIN, fractions
from replay import trace
from training_length import independent_forecast

SEED = 20261203398
FRAGMENT = 96
ARMS = ("pooled", "last_only")


def training_triples(text, path):
    return set(zip(text, path, path[1:]))


def generate():
    prior = read(RESULTS / "paired_runs.json")
    old_answers = GENERATED / "paired_evaluator.json"
    old_packets = GENERATED / "paired_packets.json"
    assert digest(old_answers) == prior["evaluator_sha256"]
    assert digest(old_packets) == prior["packets_sha256"]
    rng = random.Random(SEED)
    packets = []
    evaluator = []
    for packet, answer in zip(read(old_packets)["packets"], read(old_answers)):
        assert packet["id"] == answer["id"]
        branch = random.Random(rng.getrandbits(64))
        roots = [answer["start"]] + [branch.randrange(FIELD) for _ in range(3)]
        shuffle_seeds = [branch.getrandbits(64) for _ in ARMS]
        chart = answer["chart"]
        moves = planted_tables(chart, answer["key"])
        quote = answer["quote"]
        fragments = [quote[first:first + FRAGMENT] for first in range(0, TRAIN, FRAGMENT)]
        paths = [trace(fragment, moves, chart[root]) for fragment, root in zip(fragments, roots)]
        suffixes = packet["suffixes"]
        a_path = trace(suffixes[0], moves, paths[-1][-1])
        b_path = answer["paths"][1]
        assert trace(suffixes[1], moves, b_path[0]) == b_path
        training = [training_triples(frag, path) for frag, path in zip(fragments, paths)]
        packets.append({"id": packet["id"], "anchors": packet["anchors"], "connectors": [a_path[0], b_path[0]],
                        "suffixes": suffixes, "training": {"pooled": sorted(set().union(*training)),
                                                           "last_only": sorted(training[-1])}})
        evaluator.append({
            "id": packet["id"], "roots": roots, "shuffle_seeds": shuffle_seeds,
            "fragments": fragments, "training_paths": paths, "suffix_paths": [a_path, b_path],
        })
    public_file = GENERATED / "pooled_packets.json"
    private_file = GENERATED / "pooled_evaluator.json"
    write(public_file, packets)
    write(private_file, evaluator)
    return {"packets": digest(public_file), "evaluator": digest(private_file), "cases": len(packets)}


def predict():
    w017 = upstream("W017/affine_quote_moves")
    inputs = GENERATED / "pooled_packets.json"
    selection = {}
    for packet in read(inputs):
        arms = {}
        for arm, training in packet["training"].items():
            edges = [tuple(edge) for edge in training]
            doses = {}
            for dose in DOSES:
                closure = w017.close_training(FIELD, edges, dict(packet["anchors"][:dose]))
                assert closure.conflict is None
                forecast = []
                for source, suffix in zip(packet["connectors"], packet["suffixes"]):
                    prefix = []
                    reason = None
                    for letter in suffix:
                        target, _, reason = w017.predict(FIELD, closure, letter, source)
                        if reason is not None:
                            break
                        prefix.append(target)
                        source = target
                    forecast.append({"prefix": prefix, "reason": reason})
                doses[dose] = {"runs": forecast, "coordinates": len(closure.coordinates), "moves": closure.moves}
            arms[arm] = doses
        selection[packet["id"]] = arms
    output = GENERATED / "pooled_predictions.json"
    write(output, {"runner": digest(Path(__file__)), "packets": digest(inputs), "cases": selection})
    return {"predictions": digest(output)}


def swap_counts(tables, fixed, edges, selected, suffixes, targets, fragments, paths, indices):
    """Enumerate unused-input transpositions in both forecasts and verify by complements."""
    menus = {dose: {name: [0] * 64 for name in ("learned", "all_letters")} for dose in DOSES}
    lengths = {dose: [len(run["prefix"]) for run in selected[str(dose)]["runs"]] for dose in DOSES}
    representatives = {}
    for letter, table in sorted(tables.items()):
        unused = sorted(set(range(FIELD)) - fixed[letter])
        flags = [0] * FIELD
        for run in (0, 1):
            for source, first in edges[run].get(letter, {}).items():
                flags[source] |= 1 << run
                for slot, dose in enumerate(DOSES, 1):
                    if first <= lengths[dose][run]:
                        flags[source] |= 1 << (2 * slot + run)
        hist = [0] * 64
        examples = {}
        for u, v in combinations(unused, 2):
            flag = flags[u] | flags[v]
            hist[flag] += 1
            examples.setdefault(flag, (letter, u, v))
        all_swaps = comb(len(unused), 2)
        for dose, outputs in menus.items():
            base = 2 if dose == DOSES[0] else 4
            score = fractions(hist, dose)
            active_masks = (1, 2, 3)
            hit_masks = (1 << base, 1 << (base + 1), 3 << base)
            for axis, active, hit in zip(AXES, active_masks, hit_masks):
                assert score[axis] == [all_swaps, all_swaps - comb(sum(not (flags[g] & active) for g in unused), 2),
                                      all_swaps - comb(sum(not (flags[g] & hit) for g in unused), 2)]
            study = ("all_letters", "learned") if letter in selected[str(dose)]["moves"] else ("all_letters",)
            for group in study:
                for flag, n in enumerate(hist):
                    outputs[group][flag] += n
                for flag, example in examples.items():
                    for axis, active, hit in zip(AXES, active_masks, hit_masks):
                        kind = "detected" if flag & hit else "active_miss" if flag & active else "dormant"
                        representatives.setdefault((dose, group, axis, kind), example)

    replays = {}
    for (dose, _, axis, expected), choice in representatives.items():
        if choice not in replays:
            letter, u, v = choice
            changed = list(tables[letter])
            changed[u], changed[v] = changed[v], changed[u]
            alternate = {**tables, letter: changed}
            for i in indices:
                assert trace(fragments[i], alternate, paths[i][0]) == paths[i]
            differences = []
            for suffix, target in zip(suffixes, targets):
                result = trace(suffix, alternate, target[0])
                differences.append(next((i for i in range(1, TAIL + 1) if result[i] != target[i]), TAIL + 1))
            replays[choice] = differences
        differences = replays[choice]
        runs = (0,) if axis == "A" else (1,) if axis == "B" else (0, 1)
        detected = any(differences[i] <= lengths[dose][i] for i in runs)
        active = any(differences[i] <= TAIL for i in runs)
        assert expected == ("detected" if detected else "active_miss" if active else "dormant")
    return {dose: {name: fractions(hist, dose) for name, hist in cohorts.items()}
            for dose, cohorts in menus.items()}, len(replays)


def grade(seal):
    prior = upstream("W032/affine_counterkeys")
    packets_file, answers_file = GENERATED / "pooled_packets.json", GENERATED / "pooled_evaluator.json"
    old_answers = GENERATED / "paired_evaluator.json"
    assert digest(old_answers) == read(RESULTS / "paired_runs.json")["evaluator_sha256"]
    selection_file = GENERATED / "pooled_predictions.json"
    assert digest(selection_file) == seal
    selection = read(selection_file)
    assert selection["packets"] == digest(packets_file) and selection["runner"] == digest(Path(__file__))
    packets, evaluator, paired = read(packets_file), read(answers_file), read(old_answers)
    assert len(packets) == len(evaluator) == len(paired) == len(selection["cases"]) == 64
    rng = random.Random(SEED)
    cases = {}
    audited_swaps = 0
    audited_shuffles = 0
    for packet, answer, parent in zip(packets, evaluator, paired):
        case_id = packet["id"]
        assert case_id == answer["id"] == parent["id"]
        branch = random.Random(rng.getrandbits(64))
        assert answer["roots"] == [parent["start"]] + [branch.randrange(FIELD) for _ in range(3)]
        assert answer["shuffle_seeds"] == [branch.getrandbits(64) for _ in ARMS]
        assert "".join(answer["fragments"] + packet["suffixes"]) == parent["quote"]
        assert packet["connectors"] == [path[0] for path in answer["suffix_paths"]]
        chart = parent["chart"]
        coords = {g: x for x, g in enumerate(chart)}
        moves = planted_tables(chart, parent["key"])
        training = [trace(frag, moves, chart[start]) for frag, start in zip(answer["fragments"], answer["roots"])]
        assert training == answer["training_paths"]
        assert training[-1][-1] == packet["connectors"][0]
        suffix_paths = [trace(q, moves, source) for q, source in zip(packet["suffixes"], packet["connectors"])]
        assert suffix_paths == answer["suffix_paths"] and suffix_paths[1] == parent["paths"][1]
        events = [{letter: {} for letter in moves} for _ in packet["suffixes"]]
        for q, path, by_letter in zip(packet["suffixes"], suffix_paths, events):
            for i, (letter, u) in enumerate(zip(q, path), 1):
                by_letter[letter].setdefault(u, i)

        checked = {}
        for arm, seed in zip(ARMS, answer["shuffle_seeds"]):
            indices = tuple(range(4)) if arm == "pooled" else (3,)
            triples = [tuple(edge) for edge in packet["training"][arm]]
            assert triples == sorted(set().union(*(training_triples(answer["fragments"][i], training[i]) for i in indices)))
            selected = selection["cases"][case_id][arm]
            fixed = {letter: set() for letter in moves}
            for letter, u, _ in triples:
                fixed[letter].add(u)
            control, _, accidental = prior.complete_counterkey(sorted(moves), triples, coords, seed)
            shuffled = {letter: [chart[table[coords[g]]] for g in range(FIELD)] for letter, table in control.items()}
            for i in indices:
                assert trace(answer["fragments"][i], shuffled, training[i][0]) == training[i]
                audited_shuffles += FRAGMENT
            control_paths = [trace(q, shuffled, path[0]) for q, path in zip(packet["suffixes"], suffix_paths)]
            audited_shuffles += 2 * TAIL
            scores = {}
            for dose in DOSES:
                row = selected[str(dose)]
                rows = []
                for suffix, path, control_path, forecast in zip(packet["suffixes"], suffix_paths, control_paths, row["runs"]):
                    verify = independent_forecast({"anchors": packet["anchors"], "connector": path[0], "suffix": suffix}, triples, dose)
                    assert verify["coordinates"] == row["coordinates"]
                    assert verify["moves"] == {letter: tuple(move) for letter, move in row["moves"].items()}
                    assert all(verify[k] == forecast[k] for k in forecast)
                    prefix = forecast["prefix"]
                    assert prefix == path[1:len(prefix) + 1]
                    rows.append({"length": len(prefix), "reason": forecast["reason"],
                                 "shuffle_matches": prefix == control_path[1:len(prefix) + 1]})
                scores[dose] = rows
            counts, checked_swaps = swap_counts(moves, fixed, events, selected, packet["suffixes"], suffix_paths,
                                                 answer["fragments"], training, indices)
            audited_swaps += checked_swaps
            checked[arm] = {"forecasts": scores, "swaps": counts, "distinct_training": len(triples),
                            "accidental_affine_shuffle_maps": len(accidental)}
        cases[case_id] = checked
    totals = {}
    for arm in ARMS:
        totals[arm] = {}
        for dose in DOSES:
            rows = [case[arm]["forecasts"][dose] for case in cases.values()]
            totals[arm][dose] = {
                "eight_A": sum(pair[0]["length"] >= 8 for pair in rows),
                "eight_B": sum(pair[1]["length"] >= 8 for pair in rows),
                "eight_both": sum(min(pair[0]["length"], pair[1]["length"]) >= 8 for pair in rows),
                "full_A": sum(pair[0]["length"] == TAIL for pair in rows),
                "full_B": sum(pair[1]["length"] == TAIL for pair in rows),
                "shuffles_matching_both": sum(all(run["shuffle_matches"] for run in pair) for pair in rows),
                "swaps": {menu: {axis: [sum(case[arm]["swaps"][dose][menu][axis][i] for case in cases.values()) for i in range(3)]
                                 for axis in AXES}
                          for menu in ("learned", "all_letters")},
            }
    main = totals["pooled"][48]
    passes = {}
    for axis, coverage in (("A", "eight_A"), ("either", "eight_both")):
        _, active, hits = main["swaps"]["learned"][axis]
        passes[axis] = main[coverage] >= 48 and active > 0 and 4 * hits >= 3 * active
    receipt = {"script_sha256": digest(Path(__file__)), "master_seed": SEED, "primary_training_length": TRAIN,
               "packets_sha256": digest(packets_file), "evaluator_sha256": digest(answers_file), "predictions_sha256": seal,
               "cases": cases, "totals": totals, "passes": passes, "plant_errors": 0, "audited_swap_witnesses": audited_swaps,
               "audited_shuffled_transitions": audited_shuffles, "swap_counts_order": ["all", "active", "detected"]}
    write(RESULTS / "pooled_training.json", receipt)
    return {"totals": totals, "passes": passes, "audited_swap_witnesses": audited_swaps,
            "audited_shuffled_transitions": audited_shuffles}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("generate", "predict", "grade"))
    parser.add_argument("--seal")
    args = parser.parse_args()
    if args.phase == "grade" and not args.seal:
        parser.error("grade needs the previously recorded predictions SHA-256")
    signal.alarm(300)
    start = perf_counter()
    if args.phase == "grade":
        summary = grade(args.seal)
    else:
        summary = {"generate": generate, "predict": predict}[args.phase]()
    print(json.dumps({**summary, "seconds": round(perf_counter() - start, 3)}))


if __name__ == "__main__":
    main()
