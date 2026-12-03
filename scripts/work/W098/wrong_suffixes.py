"""Measure how much a whole-run affine test distinguishes nearby wrong quotations."""

import argparse
from collections import Counter
from itertools import combinations
import json
from math import prod
from pathlib import Path
import signal
from time import perf_counter

from cycle_preserving import planted_tables
from experiment import FIELD, GENERATED, RESULTS, digest, read, upstream, write
from paired_runs import TAIL, TRAIN
from replay import trace

DOSE = 48


def variants(suffix, alphabet):
    for i, original in enumerate(suffix):
        for letter in alphabet:
            if letter != original:
                yield "substitution", (i,), suffix[:i] + letter + suffix[i + 1:]
    for i, j in combinations(range(len(suffix)), 2):
        if suffix[i] != suffix[j]:
            yield "transposition", (i, j), suffix[:i] + suffix[j] + suffix[i + 1:j] + suffix[i] + suffix[j + 1:]


def predict():
    w017 = upstream("W017/affine_quote_moves")
    packet_file = GENERATED / "paired_packets.json"
    assert digest(packet_file) == read(RESULTS / "paired_runs.json")["packets_sha256"]
    packets = read(packet_file)["packets"]
    outputs = GENERATED / "wrong_suffix_predictions.bin"
    count = 0
    with outputs.open("xb") as stream:
        for packet in packets:
            edges = [tuple(edge) for edge in packet["training"]]
            alphabet = sorted({letter for letter, _, _ in edges} | set("".join(packet["suffixes"])))
            closure = w017.close_training(FIELD, edges, dict(packet["anchors"][:DOSE]))
            assert closure.conflict is None
            for source, suffix in zip(packet["connectors"], packet["suffixes"]):
                for _, _, rival in variants(suffix, alphabet):
                    prefix = []
                    glyph = source
                    for letter in rival:
                        target, _, reason = w017.predict(FIELD, closure, letter, glyph)
                        if reason:
                            break
                        prefix.append(target)
                        glyph = target
                    stream.write(bytes([len(prefix), *prefix]))
                    count += 1
    seal = digest(outputs)
    write(GENERATED / "wrong_suffix_manifest.json", {
        "runner": digest(Path(__file__)), "packets": digest(packet_file), "outputs": seal, "variant_count": count,
    })
    return {"seal": seal, "variants": count, "size": outputs.stat().st_size}


def same_destination(key, a, b, x):
    if a == b:
        return True
    sa, oa = key[a]
    sb, ob = key[b]
    assert sa != sb
    return (ob - oa) * pow((sa - sb) % FIELD, -1, FIELD) % FIELD == x


def grade(seal):
    packet_file, answers_file = GENERATED / "paired_packets.json", GENERATED / "paired_evaluator.json"
    baseline_file = GENERATED / "paired_predictions.json"
    paired_report = RESULTS / "paired_runs.json"
    baseline = read(paired_report)
    assert baseline["evaluator_sha256"] == digest(answers_file)
    assert baseline["predictions_sha256"] == digest(baseline_file)
    manifest = read(GENERATED / "wrong_suffix_manifest.json")
    assert manifest["runner"] == digest(Path(__file__)) and manifest["packets"] == digest(packet_file)
    binary = GENERATED / "wrong_suffix_predictions.bin"
    assert manifest["outputs"] == digest(binary) == seal
    source = binary.read_bytes()
    packets, answers = read(packet_file)["packets"], read(answers_file)
    forecasts = read(baseline_file)["cases"]
    assert len(packets) == len(answers) == len(forecasts) == 64
    at = 0
    total_runs_with_collision = 0
    total_collision_positions = 0
    max_equivalent_suffixes = 1
    output = {}
    totals = {"substitution": Counter(), "transposition": Counter()}

    for packet, answer in zip(packets, answers):
        case_id = packet["id"]
        assert case_id == answer["id"]
        chart, key = answer["chart"], answer["key"]
        tables = planted_tables(chart, key)
        alphabet = sorted(tables)
        paths = [answer["paths"][0][-TAIL - 1:], answer["paths"][1]]
        counts_by_run = []
        for connector, suffix, true_path, selected in zip(
            packet["connectors"], packet["suffixes"], paths, forecasts[case_id][str(DOSE)]["forecasts"]
        ):
            assert connector == true_path[0] and trace(suffix, tables, connector) == true_path
            baseline_length = len(selected["prefix"])
            assert selected["prefix"] == true_path[1:baseline_length + 1]
            coordinates = [chart.index(g) for g in true_path[:-1]]
            same = []
            for x, letter, u, v in zip(coordinates, suffix, true_path, true_path[1:]):
                choices = [other for other in alphabet if same_destination(key, letter, other, x)]
                assert choices == [other for other in alphabet if tables[other][u] == v]
                same.append(choices)
            choices_product = prod(map(len, same))
            max_equivalent_suffixes = max(max_equivalent_suffixes, choices_product)
            total_runs_with_collision += choices_product > 1
            total_collision_positions += sum(len(choices) > 1 for choices in same)
            counts = {kind: Counter() for kind in totals}
            witnesses = {}
            for kind, edits, rival in variants(suffix, alphabet):
                length = source[at]
                prefix = list(source[at + 1:at + length + 1])
                at += length + 1
                path = trace(rival, tables, connector)
                assert prefix == path[1:length + 1]
                reencrypts = path == true_path
                predicted_equivalence = all(rival[i] in same[i] for i in edits)
                assert reencrypts == predicted_equivalence
                active = edits[0] < baseline_length
                covered = edits[-1] < length
                passes = length >= 8 and prefix == true_path[1:length + 1]
                row = counts[kind]
                row.update({
                    "variants": 1, "prefix_pass": int(passes), "active": int(active),
                    "active_pass": int(active and passes),
                    "active_pass_all_edits_forecast": int(active and passes and covered),
                    "active_pass_not_equivalent": int(active and passes and not reencrypts),
                    "active_pass_all_edits_forecast_not_equivalent": int(active and passes and covered and not reencrypts),
                    "equivalent": int(reencrypts), "equivalent_active": int(reencrypts and active),
                })
                if reencrypts:
                    witnesses.setdefault(kind, {
                        "indices": [i + 1 for i in edits], "original": [suffix[i] for i in edits],
                        "replacement": [rival[i] for i in edits], "coordinates": [coordinates[i] for i in edits],
                        "active": active, "variant_prefix": length,
                    })
            assert counts["substitution"]["equivalent"] == sum(len(choices) - 1 for choices in same)
            for kind, count in counts.items():
                totals[kind].update(count)
            counts_by_run.append({
                "baseline_length": baseline_length, "equivalent_suffix_strings": choices_product,
                "collision_sites": {i + 1: letters for i, letters in enumerate(same) if len(letters) > 1},
                "witnesses": witnesses, "counts": {kind: dict(row) for kind, row in counts.items()},
            })
        output[case_id] = counts_by_run
    counts_total = sum(row["variants"] for row in totals.values())
    assert at == len(source) and counts_total == manifest["variant_count"]
    summary = {
        "n_runs": 2 * len(output), "runs_with_collision": total_runs_with_collision,
        "collision_positions": total_collision_positions, "maximum_equivalent_suffix_count": max_equivalent_suffixes,
        "variants": counts_total, "full_replayed_transitions": TAIL * counts_total,
        "menus": {kind: dict(row) for kind, row in totals.items()},
    }
    write(RESULTS / "wrong_suffixes.json", {
        "script_sha256": digest(Path(__file__)), "paired_receipt_sha256": digest(paired_report),
        "forecast_sha256": seal, "anchor_dose": DOSE, "training_length": TRAIN,
        "summary": summary, "cases": output,
    })
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("predict", "grade"))
    parser.add_argument("--seal")
    args = parser.parse_args()
    if args.phase == "grade" and not args.seal:
        parser.error("grade needs the previously recorded predictions SHA-256")
    signal.alarm(300)
    start = perf_counter()
    summary = predict() if args.phase == "predict" else grade(args.seal)
    print(json.dumps({**summary, "seconds": round(perf_counter() - start, 3)}))


if __name__ == "__main__":
    main()
