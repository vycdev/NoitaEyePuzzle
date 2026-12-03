"""Calibrate distinct-span support and validate one selected prefix on fresh verse."""

import argparse
import random
import time
from collections import Counter, defaultdict
from pathlib import Path

import audit
import prepare
import predict
import score
from ceiling import section_hash
from prepare import GENERATED, RESULTS, ROOT, digest, read_json, utc, write_json


DOSES = (16, 32, 48, 64, 80, 96)
REPEATS = (1, 2, 3)
REFERENCE = (32, 2)
MAX_PREFIX = max(DOSES)
FRESH_PACKETS = 16
FRESH_SEEDS = {"source": 124011, "chart": 124012, "wrong_chart": 124013}
HEADING = "### Follow-up 2 — More disclosed pairs, same chart"
PRIMARY = RESULTS / "primary.json"
PRIMARY_ANSWERS = GENERATED / "primary_answers.json"
DISCOVERY = RESULTS / "dose_discovery.json"
FRESH_INPUTS = GENERATED / "dose_inputs.json"
FRESH_ANSWERS = GENERATED / "dose_answers.json"
FRESH_PREPARATION = GENERATED / "dose_preparation.json"
FRESH_PREDICTIONS = GENERATED / "dose_predictions.json"
FRESH_SEAL = GENERATED / "dose_prediction_seal.json"
FRESH_RESULT = RESULTS / "dose_fresh.json"


def key(dose, repeats):
    return f"{dose}/{repeats}"


def timing(started, tick):
    return {"started_utc": started, "finished_utc": utc(),
            "elapsed_seconds": round(time.monotonic() - tick, 6)}


def extended_packet(secret, pairs):
    chart = dict(zip(pairs, secret["chart"]))
    truth = secret["pairs"]
    return {
        "labelled": [
            [[chart[pair], pair] if pair in chart else None for pair in stream[:MAX_PREFIX]]
            for stream in truth[:prepare.TRAIN_BODIES]
        ],
        "holdouts": [[chart.get(pair) for pair in stream] for stream in truth[prepare.TRAIN_BODIES:]],
    }


def predict_at(given, dose, repeats):
    labelled = [span[:dose] for span in given["labelled"]]
    return predict.predict_packet({"labelled": labelled, "holdouts": given["holdouts"]}, repeats)


def minimum_doses(given):
    first_hits = defaultdict(list)
    for span in given["labelled"]:
        seen = {}
        for i, cell in enumerate(span, 1):
            if cell is not None:
                seen.setdefault(cell[0], i)
        for g, i in seen.items():
            first_hits[g].append(i)
    return {g: sorted(hits) for g, hits in first_hits.items()}


def score_at(given, secret, sealed, pairs, minimums, dose, repeats):
    inv = dict(zip(secret["chart"], pairs))
    rivals = [dict(zip(order, pairs)) for order in secret["wrong_charts"]]
    selected = {
        g for g, hits in minimums.items() if len(hits) >= repeats and hits[repeats - 1] <= dose
    }
    assert sealed["bindings"] == [[g, inv[g]] for g in sorted(selected)]
    trailing = Counter(
        cell[1][-1] for span in given["labelled"] for cell in span[:dose] if cell is not None
    )
    mode = max(trailing, key=lambda a: (trailing[a], -ord(a)))
    assert sealed["trailing_mode"] == mode

    scores = []
    for cipher, truth, guesses, rival in zip(
        given["holdouts"], secret["pairs"][prepare.TRAIN_BODIES:], sealed["holdouts"], rivals,
    ):
        measured = score.score_body(cipher, truth, guesses, rival, inv)
        rows, first_only = {}, {}
        for j in range(len(cipher) - 2):
            triple = cipher[j:j + 3]
            if selected.issuperset(triple):
                mapped = [inv[g] for g in triple]
                rows[j] = ("".join(mapped),)
                first_only[j] = "".join(pair[0] + mode for pair in mapped)
        assert guesses == [[j, text[0], first_only[j]] for j, text in rows.items()]
        assert measured == audit.count_by_position(cipher, truth, rows, first_only, rival, inv)
        scores.append(measured)

    result = score.sum_metrics(scores)
    heldout_glyphs = set(g for cipher in given["holdouts"] for g in cipher if g is not None)
    return {
        "metrics": result,
        "scores": scores,
        "bindings": len(selected),
        "covered_glyphs_present_anywhere_in_holdouts": len(selected.intersection(heldout_glyphs)),
        "coverage_qualifies": score.qualify(result),
    }


def combine(rows, needed):
    packets_at_20 = sum(row["coverage_qualifies"] for row in rows)
    n = score.sum_metrics([row["metrics"] for row in rows])
    qualifies = (
        packets_at_20 >= needed
        and n["covered"] == n["learned_exact"] == n["oracle_exact"]
        and 20 * max(n["position_exact"], n["wrong_chart_exact"]) <= n["covered"]
    )
    return {
        "packets": rows, "metrics": n, "packets_at_20_percent": packets_at_20,
        "zero_coverage_packets": sum(row["metrics"]["covered"] == 0 for row in rows),
        "qualified": qualifies,
    }


def discover():
    started, tick = utc(), time.monotonic()
    truth = read_json(PRIMARY_ANSWERS)
    primary = read_json(PRIMARY)
    assert digest(PRIMARY_ANSWERS) == primary["preparation"]["answers_sha256"]
    grid = [(dose, repeat) for dose in DOSES for repeat in REPEATS]
    books = {}
    for language, book in truth["books"].items():
        pairs = [pair for pair, _ in book["inventory"]]
        output = defaultdict(list)
        for secret in truth["packets"][language]:
            extended = extended_packet(secret, pairs)
            minimums = minimum_doses(extended)
            for dose, repeats in grid:
                sealed = predict_at(extended, dose, repeats)
                row = score_at(extended, secret, sealed, pairs, minimums, dose, repeats)
                output[key(dose, repeats)].append(row)
        books[language] = {setting: combine(rows, 6) for setting, rows in output.items()}
        assert books[language][key(*REFERENCE)]["metrics"] == primary["books"][language]["metrics"]

    selected = next((
        (dose, 2) for dose in DOSES if all(row[key(dose, 2)]["qualified"] for row in books.values())
    ), None)
    receipt = {
        **timing(started, tick),
        "settings": grid,
        "books": books,
        "selected": selected,
        "fresh_setting": selected or (96, 2),
        "primary_answers_sha256": digest(PRIMARY_ANSWERS),
        "primary_receipt_sha256": digest(PRIMARY),
        "script_sha256": digest(Path(__file__)),
        "protocol_sha256": section_hash(HEADING),
        "command": "python3 -B scripts/work/W124/dose.py discover",
    }
    write_json(DISCOVERY, receipt)
    print({"selected": selected, "qualifying_coverage_packets": {
        lang: [row[key(dose, 2)]["packets_at_20_percent"] for dose in DOSES]
        for lang, row in books.items()
    }})


def prepare_fresh():
    started, tick = utc(), time.monotonic()
    discovery = read_json(DISCOVERY)
    assert discovery["protocol_sha256"] == section_hash(HEADING)
    assert discovery["primary_answers_sha256"] == digest(PRIMARY_ANSWERS)
    assert discovery["script_sha256"] == digest(Path(__file__))
    primary_answers = read_json(PRIMARY_ANSWERS)
    fresh_inputs, fresh_answers, input_files, starts = {}, {}, {}, {}
    rngs = [random.Random(seed) for seed in FRESH_SEEDS.values()]
    w072 = prepare.load_w072()
    for language, path in w072.W012.CORPORA.items():
        runes = prepare.verse_lines(w072, language, path, input_files)
        candidates = list(prepare.passages(runes))
        starts[language] = len(candidates)
        pairs, counts = prepare.inventory(runes)
        assert primary_answers["books"][language]["inventory"] == [[pair, counts[pair]] for pair in pairs]
        used = {
            line for secret in primary_answers["packets"][language]
            for _, first, last in secret["locations"] for line in range(first, last + 1)
        }
        inputs, answers = [], []
        for _ in range(FRESH_PACKETS):
            _, secret = prepare.prepare_packet(*rngs, candidates, pairs, used)
            inputs.append(extended_packet(secret, pairs))
            answers.append(secret)
        fresh_inputs[language], fresh_answers[language] = inputs, answers
    write_json(FRESH_INPUTS, fresh_inputs)
    write_json(FRESH_ANSWERS, fresh_answers)
    selected = tuple(discovery["fresh_setting"])
    write_json(FRESH_PREPARATION, {
        **timing(started, tick),
        "menu": sorted({selected, REFERENCE}),
        "discovery_sha256": digest(DISCOVERY),
        "inputs_sha256": digest(FRESH_INPUTS),
        "answers_sha256": digest(FRESH_ANSWERS),
        "source_bytes": input_files,
        "candidate_starts": starts,
        "seeds": FRESH_SEEDS,
        "packet_count_per_edition": FRESH_PACKETS,
    })
    print(f"Prepared {2 * FRESH_PACKETS} fresh source-disjoint packets")


def predict_fresh():
    started, tick = utc(), time.monotonic()
    prep = read_json(FRESH_PREPARATION)
    assert digest(FRESH_INPUTS) == prep["inputs_sha256"]
    given = read_json(FRESH_INPUTS)
    forecasts = {
        language: {
            key(dose, repeats): [predict_at(packet, dose, repeats) for packet in cohort]
            for dose, repeats in prep["menu"]
        }
        for language, cohort in given.items()
    }
    write_json(FRESH_PREDICTIONS, forecasts)
    write_json(FRESH_SEAL, {
        **timing(started, tick), "preparation_sha256": digest(FRESH_PREPARATION),
        "predictions_sha256": digest(FRESH_PREDICTIONS),
    })
    print("Saved fresh held-out predictions before evaluation")


def overlap(a, b):
    return max(a[1], b[1]) <= min(a[2], b[2])


def verify_fresh(primary, cohorts, given, prep):
    seeds = [random.Random(FRESH_SEEDS[k]) for k in ("source", "chart", "wrong_chart")]
    source_rng, chart_rng, rival_rng = seeds
    encoded_units = Counter()
    for language, path in zip(("EN", "FI"), prep["source_bytes"]):
        runes = audit.verse_lines(ROOT / path, language)
        pairs, counts = audit.book_inventory(runes)
        assert primary["books"][language]["inventory"] == [[p, counts[p]] for p in pairs]
        reserved = [loc for packet in primary["packets"][language] for loc in packet["locations"]]
        initial = audit.candidate_passages(runes)
        assert len(initial) == prep["candidate_starts"][language]
        pool = [(loc, pairs_) for loc, pairs_ in initial if not any(overlap(loc, r) for r in reserved)]
        for secret, inputs in zip(cohorts[language], given[language]):
            chart_labels, inv = audit.inverse_chart(chart_rng, pairs)
            assert chart_labels == secret["chart"]
            assert [audit.inverse_chart(rival_rng, pairs)[0] for _ in range(3)] == secret["wrong_charts"]
            for i, (location, plaintext) in enumerate(zip(secret["locations"], secret["pairs"])):
                loc, physical = pool[source_rng.randrange(len(pool))]
                assert list(loc) == location and plaintext == physical
                pool = [(other, text) for other, text in pool if not overlap(loc, other)]
                # Construct labels by inverting the independently built chart.
                symbols = [next((g for g in inv if inv[g] == p), None) for p in physical]
                if i < prepare.TRAIN_BODIES:
                    check = [None if g is None else [g, inv[g]] for g in symbols[:MAX_PREFIX]]
                    assert check == inputs["labelled"][i]
                else:
                    assert symbols == inputs["holdouts"][i - prepare.TRAIN_BODIES]
                encoded_units[language] += len(symbols)
    return dict(encoded_units)


def grade_fresh():
    started, tick = utc(), time.monotonic()
    discovery, prep, seal = map(read_json, (DISCOVERY, FRESH_PREPARATION, FRESH_SEAL))
    assert discovery["protocol_sha256"] == section_hash(HEADING)
    assert discovery["script_sha256"] == digest(Path(__file__))
    assert prep["discovery_sha256"] == digest(DISCOVERY)
    assert prep["inputs_sha256"] == digest(FRESH_INPUTS)
    assert prep["answers_sha256"] == digest(FRESH_ANSWERS)
    assert seal["preparation_sha256"] == digest(FRESH_PREPARATION)
    assert seal["predictions_sha256"] == digest(FRESH_PREDICTIONS)
    assert discovery["finished_utc"] <= prep["started_utc"] <= prep["finished_utc"] <= seal["started_utc"]
    assert seal["started_utc"] <= seal["finished_utc"] <= started
    primary, given, secrets, sealed = map(read_json, (PRIMARY_ANSWERS, FRESH_INPUTS, FRESH_ANSWERS, FRESH_PREDICTIONS))
    audited = verify_fresh(primary, secrets, given, prep)
    books = {}
    for language, book in primary["books"].items():
        pairs = [pair for pair, _ in book["inventory"]]
        rows = defaultdict(list)
        for i, (packet, secret) in enumerate(zip(given[language], secrets[language])):
            minimums = minimum_doses(packet)
            for dose, repeats in prep["menu"]:
                setting = key(dose, repeats)
                rows[setting].append(score_at(
                    packet, secret, sealed[language][setting][i], pairs, minimums, dose, repeats,
                ))
        books[language] = {setting: combine(packets, 12) for setting, packets in rows.items()}
    setting = key(*discovery["fresh_setting"])
    receipt = {
        "selected": discovery["selected"], "validated_setting": discovery["fresh_setting"],
        "extended_dose_qualified": discovery["selected"] is not None and all(
            row[setting]["qualified"] for row in books.values()
        ),
        "books": books, "preparation": prep, "prediction_seal": seal,
        "settings_sha256": {
            "primary_answers": digest(PRIMARY_ANSWERS), "discovery": digest(DISCOVERY),
            "script": digest(Path(__file__)), "protocol": section_hash(HEADING),
        },
        "evaluation": {**timing(started, tick), "independently_replayed_pair_units": audited},
        "command": "python3 -B scripts/work/W124/dose.py prepare && python3 -B scripts/work/W124/dose.py predict && python3 -B scripts/work/W124/dose.py score",
    }
    write_json(FRESH_RESULT, receipt)
    print({"validated_setting": setting, "qualified": receipt["extended_dose_qualified"], "books": {
        language: {s: [v["packets_at_20_percent"], v["metrics"]] for s, v in rows.items()}
        for language, rows in books.items()
    }})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    phases = {"discover": discover, "prepare": prepare_fresh, "predict": predict_fresh, "score": grade_fresh}
    parser.add_argument("phase", choices=phases)
    phases[parser.parse_args().phase]()


if __name__ == "__main__":
    main()
