"""Score the sealed W124 primary predictions and record the independent replay."""

import platform
import time
from collections import Counter
from pathlib import Path

import audit
from prepare import (
    GENERATED, HOMOPHONE, NOTE, RESULTS, ROOT, REVEALED, TRAIN_BODIES,
    digest, protocol_hash, read_json, utc, write_json,
)


METRICS = (
    "starts", "codebook_complete", "covered", "learned_exact", "position_exact",
    "wrong_chart_exact", "oracle_exact",
)


def score_body(cipher, truth, guesses, rival, invert):
    result = dict.fromkeys(METRICS, 0)
    result["starts"] = len(cipher) - 2
    result["codebook_complete"] = sum(None not in triple for triple in zip(cipher, cipher[1:], cipher[2:]))
    result["covered"] = len(guesses)
    for i, prediction, position in guesses:
        labels = cipher[i:i + 3]
        reference = "".join(truth[i:i + 3])
        result["learned_exact"] += prediction == reference
        result["position_exact"] += position == reference
        result["wrong_chart_exact"] += "".join(rival[g] for g in labels) == reference
        result["oracle_exact"] += "".join(invert[g] for g in labels) == reference
    return result


def sum_metrics(bodies):
    return {key: sum(body[key] for body in bodies) for key in METRICS}


def qualify(n):
    return 5 * n["covered"] >= n["starts"] > 0


def score_packet(given, secret, sealed, pairs):
    invert = dict(zip(secret["chart"], pairs))
    rivals = [dict(zip(order, pairs)) for order in secret["wrong_charts"]]
    rows = [
        score_body(cipher, truth, guesses, rival, invert)
        for cipher, truth, guesses, rival in zip(
            given["holdouts"], secret["pairs"][TRAIN_BODIES:], sealed["holdouts"], rivals,
        )
    ]
    erasures = []
    for body, (location, truth) in enumerate(zip(secret["locations"], secret["pairs"]), 1):
        erasures.append({
            "body": body, "location": location, "units": len(truth),
            "erasures": sum(pair not in pairs for pair in truth),
            "labelled_units": REVEALED if body <= TRAIN_BODIES else 0,
            "labelled_erasures": (
                sum(pair is None for pair in given["labelled"][body - 1])
                if body <= TRAIN_BODIES else 0
            ),
        })
    metrics = sum_metrics(rows)
    spans = Counter()
    for observed in given["labelled"]:
        spans.update({cell[0] for cell in observed if cell is not None})
    return {
        "coverage_qualifies": qualify(metrics),
        "metrics": metrics,
        "scores": rows,
        "bodies": erasures,
        "binding_count": len(sealed["bindings"]),
        "support_histogram": dict(Counter(spans.values())),
        "trailing_mode": sealed["trailing_mode"],
    }


def main():
    started, tick = utc(), time.monotonic()
    prep = read_json(GENERATED / "primary_preparation.json")
    seal = read_json(GENERATED / "primary_prediction_seal.json")
    assert prep["protocol_sha256"] == protocol_hash()
    assert prep["inputs_sha256"] == seal["inputs_sha256"] == digest(GENERATED / "primary_inputs.json")
    assert seal["predictions_sha256"] == digest(GENERATED / "primary_predictions.json")
    assert prep["answers_sha256"] == digest(GENERATED / "primary_answers.json")
    assert prep["finished_utc"] <= seal["started_utc"] <= seal["finished_utc"] <= started
    inputs = read_json(GENERATED / "primary_inputs.json")
    predictions = read_json(GENERATED / "primary_predictions.json")
    answers = read_json(GENERATED / "primary_answers.json")
    audited = audit.replay(ROOT, inputs, prep, answers, predictions)

    books = {}
    for language, book in answers["books"].items():
        pairs = [pair for pair, _ in book["inventory"]]
        packets = [
            score_packet(given, secret, sealed, pairs)
            for given, secret, sealed in zip(inputs[language], answers["packets"][language], predictions[language])
        ]
        assert [row["scores"] for row in packets] == audited[language].pop("bodies")
        n = sum_metrics([row["metrics"] for row in packets])
        qualified = sum(row["coverage_qualifies"] for row in packets)
        books[language] = {
            **book,
            "metrics": n,
            "packets": packets,
            "packets_at_20_percent": qualified,
            "packets_zero_coverage": sum(row["metrics"]["covered"] == 0 for row in packets),
            "packets_pass_coverage": qualified >= 6,
            "exact_learned_and_oracle": n["learned_exact"] == n["oracle_exact"] == n["covered"],
            "at_most_5_percent_in_each_control": 20 * max(n["position_exact"], n["wrong_chart_exact"]) <= n["covered"],
        }
    result = {
        "work_item": "W124",
        "primary_qualified": all(
            row["packets_pass_coverage"]
            and row["exact_learned_and_oracle"]
            and row["at_most_5_percent_in_each_control"]
            for row in books.values()
        ),
        "books": books,
        "preparation": prep,
        "prediction_seal": seal,
        "evaluation": {
            "started_utc": started,
            "finished_utc": utc(),
            "elapsed_seconds": round(time.monotonic() - tick, 6),
            "independent_replay": audited,
        },
        "python": platform.python_version(),
        "code_sha256": {
            str(path.relative_to(ROOT)): digest(path)
            for path in [
                Path(__file__), Path(audit.__file__),
                Path(__file__).with_name("prepare.py"), Path(__file__).with_name("predict.py"),
                HOMOPHONE / "screen.py", HOMOPHONE / "replay.py",
                HOMOPHONE.parent / "W012/screen.py",
            ]
        },
        "command": "python3 -B scripts/work/W124/prepare.py && python3 -B scripts/work/W124/predict.py && python3 -B scripts/work/W124/score.py",
        "note": str(NOTE.relative_to(ROOT)),
    }
    write_json(RESULTS / "primary.json", result)
    print({"qualified": result["primary_qualified"], "books": {
        key: (value["packets_at_20_percent"], value["metrics"])
        for key, value in books.items()
    }})


if __name__ == "__main__":
    main()
