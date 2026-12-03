"""Verify top-count and context-trained inventories on paired fresh packets."""

import argparse
import random
import time
from pathlib import Path

import audit
import dose
import fresh
import inventory_train
import placement
import prepare
import predict
from ceiling import section_hash
from prepare import GENERATED, RESULTS, ROOT, digest, read_json, utc, write_json


ARMS = ("top83", "context83")
PACKETS = 24
SEEDS = {"source": 124042, "chart": 124043, "wrong_chart": 124044}
INPUTS = GENERATED / "inventory_validation_inputs.json"
ANSWERS = GENERATED / "inventory_validation_answers.json"
PREPARATION = GENERATED / "inventory_validation_preparation.json"
PREDICTIONS = GENERATED / "inventory_validation_predictions.json"
SEAL = GENERATED / "inventory_validation_seal.json"
RESULT = RESULTS / "inventory_validation.json"


def occupied():
    reserved = fresh.reserved_inputs()
    extra = read_json(fresh.ANSWERS)
    anchor = read_json(fresh.RESULT)
    assert digest(fresh.ANSWERS) == anchor["preparation"]["answers_sha256"]
    return {
        language: [loc for packet in old + extra[language] for loc in packet["locations"]]
        for language, old in reserved["packets"].items()
    }


def reveal(plan, streams, encoded):
    observed = [
        [[cipher[j], plaintext[j]] if cipher[j] is not None else None for j in positions]
        for positions, plaintext, cipher in zip(plan["positions"], streams, encoded)
    ]
    return {"labelled": observed, "holdouts": encoded[prepare.TRAIN_BODIES:]}


def prepare_validation():
    started, tick = utc(), time.monotonic()
    model = read_json(inventory_train.MODEL)
    assert model["protocol_sha256"] == section_hash(inventory_train.HEADING)
    assert model["script_sha256"] == digest(Path(inventory_train.__file__))
    assert model["finished_utc"] <= started
    source, charts, rivals = [random.Random(seed) for seed in SEEDS.values()]
    previously_used = occupied()
    w072 = prepare.load_w072()
    source_files, inputs, answers = {}, {}, {}
    for language, path in w072.W012.CORPORA.items():
        runes = prepare.verse_lines(w072, language, path, source_files)
        candidates = list(prepare.passages(runes))
        reserved = {
            line for _, first, last in previously_used[language] for line in range(first, last + 1)
        }
        inputs[language], answers[language] = [], []
        for _ in range(PACKETS):
            bodies = [prepare.choose_passage(source, candidates, reserved) for _ in range(9)]
            arms, charts_for_bodies = {}, {}
            for arm in ARMS:
                pairs = model["books"][language]["inventories"][arm]
                chart = prepare.chart(charts, pairs)
                wrong = [list(prepare.chart(rivals, pairs).values()) for _ in range(3)]
                body_text = [body.pairs for body in bodies]
                encoded = [[chart.get(pair) for pair in stream] for stream in body_text]
                training = encoded[:prepare.TRAIN_BODIES]
                plan = placement.plan_assignment(training)
                arms[arm] = reveal(plan, body_text, encoded)
                charts_for_bodies[arm] = {
                    "chart": list(chart.values()), "wrong_charts": wrong,
                    "encoded": encoded, "placement": plan,
                }
            inputs[language].append(arms)
            answers[language].append({
                "locations": [body.location for body in bodies],
                "pairs": [body.pairs for body in bodies], "charts": charts_for_bodies,
            })
    write_json(INPUTS, inputs)
    write_json(ANSWERS, answers)
    write_json(PREPARATION, {
        **dose.timing(started, tick), "sources": source_files, "seeds": SEEDS,
        "packets_per_edition": PACKETS, "inventories_sha256": digest(inventory_train.MODEL),
        "inputs_sha256": digest(INPUTS), "answers_sha256": digest(ANSWERS),
    })
    print("Prepared two independently charted versions of each fresh source packet")


def predict_validation():
    started, tick = utc(), time.monotonic()
    given = read_json(INPUTS)
    sealed = {
        language: [{arm: predict.predict_packet(packet[arm]) for arm in ARMS} for packet in cohort]
        for language, cohort in given.items()
    }
    write_json(PREDICTIONS, sealed)
    write_json(SEAL, {
        **dose.timing(started, tick), "inputs_sha256": digest(INPUTS),
        "predictions_sha256": digest(PREDICTIONS),
    })
    print("Sealed fresh predictions for both inventories")


def replay_validation(model, prep, given, answers):
    source, chart, wrong = [random.Random(SEEDS[k]) for k in ("source", "chart", "wrong_chart")]
    previous = occupied()
    replayed = {}
    for language, path in zip(("EN", "FI"), prep["sources"]):
        runes = audit.verse_lines(ROOT / path, language)
        eligible = audit.candidate_passages(runes)
        pool = [(loc, row) for loc, row in eligible if not any(dose.overlap(loc, r) for r in previous[language])]
        replayed[language] = 0
        for packet, expected in zip(given[language], answers[language]):
            for location, truth in zip(expected["locations"], expected["pairs"]):
                loc, line = pool[source.randrange(len(pool))]
                assert location == list(loc) and truth == line
                pool = [(o, p) for o, p in pool if not dose.overlap(loc, o)]
            for arm in ARMS:
                known = model["books"][language]["inventories"][arm]
                actual = expected["charts"][arm]
                marks, inverse = audit.inverse_chart(chart, known)
                assert marks == actual["chart"]
                assert [audit.inverse_chart(wrong, known)[0] for _ in range(3)] == actual["wrong_charts"]
                independently_encoded = [
                    [next((g for g, meaning in inverse.items() if meaning == p), None) for p in row]
                    for row in expected["pairs"]
                ]
                assert independently_encoded == actual["encoded"]
                placement.independent_check(independently_encoded[:6], actual["placement"])
                assert reveal(actual["placement"], expected["pairs"], independently_encoded) == packet[arm]
                replayed[language] += sum(map(len, independently_encoded))
    return replayed


def score_validation():
    started, tick = utc(), time.monotonic()
    prep, seal = map(read_json, (PREPARATION, SEAL))
    model = read_json(inventory_train.MODEL)
    assert prep["inventories_sha256"] == digest(inventory_train.MODEL)
    assert prep["inputs_sha256"] == seal["inputs_sha256"] == digest(INPUTS)
    assert prep["answers_sha256"] == digest(ANSWERS)
    assert seal["predictions_sha256"] == digest(PREDICTIONS)
    assert model["finished_utc"] <= prep["started_utc"] <= prep["finished_utc"] <= seal["started_utc"]
    assert seal["finished_utc"] <= started
    given, answers, sealed = map(read_json, (INPUTS, ANSWERS, PREDICTIONS))
    verified = replay_validation(model, prep, given, answers)
    books = {}
    for language, cohort in given.items():
        metrics = {arm: [] for arm in ARMS}
        erasures = {arm: {"tokens": 0, "erasures": 0, "holds": 0, "hold_erasures": 0} for arm in ARMS}
        for i, packet in enumerate(cohort):
            truth = answers[language][i]
            for arm in ARMS:
                chart = truth["charts"][arm]
                payload = packet[arm]
                row = dose.score_at(
                    payload, {**chart, "pairs": truth["pairs"]}, sealed[language][i][arm],
                    model["books"][language]["inventories"][arm], dose.minimum_doses(payload), 32, 2,
                )
                row["placement_dropped"] = len(chart["placement"]["dropped"])
                metrics[arm].append(row)
                totals = erasures[arm]
                totals["tokens"] += sum(map(len, chart["encoded"]))
                totals["erasures"] += sum(g is None for stream in chart["encoded"] for g in stream)
                totals["holds"] += sum(map(len, payload["holdouts"]))
                totals["hold_erasures"] += sum(g is None for stream in payload["holdouts"] for g in stream)
        paired = []
        for base, new in zip(metrics["top83"], metrics["context83"]):
            a, b = base["metrics"], new["metrics"]
            assert a["starts"] == b["starts"]
            paired.append({
                "starts": a["starts"], "context83_minus_top83_covered": b["covered"] - a["covered"],
                "met_coverage_top83": base["coverage_qualifies"],
                "met_coverage_context83": new["coverage_qualifies"],
            })
        books[language] = {
            "arms": {arm: dose.combine(rows, 18) for arm, rows in metrics.items()},
            "pair_tokens_and_erasures": erasures,
            "paired": paired,
        }
    receipt = {
        "books": books, "protocol_sha256": section_hash(inventory_train.HEADING),
        "qualified": {arm: all(row["arms"][arm]["qualified"] for row in books.values()) for arm in ARMS},
        "inventory_training_sha256": digest(inventory_train.MODEL),
        "preparation": prep, "prediction_seal": seal,
        "evaluation": {**dose.timing(started, tick), "replayed_units_across_both_arms": verified},
        "script_sha256": digest(Path(__file__)),
        "command": " && ".join(
            f"python3 -B scripts/work/W124/inventory_test.py {phase}" for phase in ("prepare", "predict", "score")
        ),
    }
    write_json(RESULT, receipt)
    print({"qualified": receipt["qualified"], "packets_at_20_percent": {
        language: {arm: row["packets_at_20_percent"] for arm, row in book["arms"].items()}
        for language, book in books.items()
    }})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    phases = {"prepare": prepare_validation, "predict": predict_validation, "score": score_validation}
    parser.add_argument("phase", choices=phases)
    phases[parser.parse_args().phase]()


if __name__ == "__main__":
    main()
