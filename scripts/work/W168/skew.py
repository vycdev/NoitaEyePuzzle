"""Hold marker density fixed while changing how often each silent label appears."""

import argparse
import itertools
import math
import random
import time
from collections import Counter
from fractions import Fraction

from common import GENERATED, NOTE, RESULTS, classify, digest, dump, load, utc
from dense import continuity_stage, fit_stage
from grade import replay_body

WEIGHTS = (1, 3, 9)


def selected_label(quantile, common, rare, weight):
    slot = int(quantile * (10 * weight + 9))
    return common[slot // weight] if slot < 10 * weight else rare[slot - 10 * weight]


def prepare():
    start = utc()
    began = time.process_time()
    truth = load(GENERATED / "dense_answers.json")
    original_training = load(GENERATED / "dense_training.json")
    by_id = {row["id"]: row["cribs"] for row in original_training["packets"]}
    pairs = {packet["pair"]: packet for packet in truth["pairs"]}
    chosen_cases = {pair: ident for ident, (pair, arm) in truth["ids"].items() if arm == "insertion"}
    group_rng = random.Random(168701)
    quantile_rng = random.Random(168702)
    ordering = random.Random(168703)
    keys = {}
    for pair in sorted(chosen_cases):
        packet = pairs[pair]
        common = sorted(group_rng.sample(packet["reserve"], 10))
        rare = sorted(set(packet["reserve"]) - set(common))
        quantiles = [[quantile_rng.random() for _ in body["gaps"]] for body in packet["bodies"]]
        keys[pair] = {"common": common, "rare": rare, "quantiles": quantiles}
    order = [(pair, weight) for pair in chosen_cases for weight in WEIGHTS]
    ordering.shuffle(order)
    training, holdout = [], []
    answers = {}
    for index, (pair, weight) in enumerate(order):
        ident = f"skew-{index:03d}"
        packet, keys_for_pair = pairs[pair], keys[pair]
        originals = by_id[chosen_cases[pair]]
        streams = []
        for body, quantiles in zip(packet["bodies"], keys_for_pair["quantiles"]):
            stream = body["glyphs"]["insertion"].copy()
            positions = body["positions"]["insertion"]
            for gap, quantile in zip(body["gaps"], quantiles):
                stream[positions[gap] + 1] = selected_label(quantile, keys_for_pair["common"],
                                                           keys_for_pair["rare"], weight)
            streams.append(stream)
        training.append({"id": ident, "cribs": [
            {**crib, "glyphs": streams[crib["body"]][crib["start"]:crib["stop"]]} for crib in originals
        ]})
        holdout.append({"id": ident, "bodies": streams[4:]})
        answers[ident] = [pair, weight, chosen_cases[pair]]
    meta = {"start": start, "end": utc(), "seed": 168701, "book": original_training["book"],
            "protocol": digest(NOTE), "cpu_seconds": time.process_time() - began}
    dump(GENERATED / "skew_training.json", {"packets": training, "contexts": original_training["contexts"], **meta})
    dump(GENERATED / "skew_holdout.json", {"packets": holdout, **meta})
    dump(GENERATED / "skew_answers.json", {"ids": answers, "keys": keys, **meta})


def seal():
    start = utc()
    began = time.process_time()
    paths = {part: GENERATED / f"skew_{part}.json" for part in
             ("training", "holdout", "fit_forward", "fit_reverse", "chart_forward", "chart_reverse")}
    artifacts = {name: load(path) for name, path in paths.items()}
    for method in ("forward", "reverse"):
        assert artifacts[f"fit_{method}"]["training"] == digest(paths["training"])
        assert artifacts[f"chart_{method}"]["fits"] == digest(paths[f"fit_{method}"])
        assert artifacts[f"chart_{method}"]["holdout"] == digest(paths["holdout"])
    cribs = {packet["id"]: packet["cribs"] for packet in artifacts["training"]["packets"]}
    rows = {}
    for record in artifacts["holdout"]["packets"]:
        ident, bodies = record["id"], record["bodies"]
        fits = [artifacts[f"fit_{method}"]["fits"][ident] for method in ("forward", "reverse")]
        charts = [artifacts[f"chart_{method}"]["charts"][ident] for method in ("forward", "reverse")]
        statuses = [stage["status"] for stage in fits + charts]
        if any(status != "complete" for status in statuses):
            rows[ident] = {"status": "UNKNOWN", "stages": statuses}
            continue
        a, b = fits
        assert a["forced"] == b["forced"] and a["min_errors"] == b["min_errors"]
        assert charts[0]["possible"] == charts[1]["possible"]
        base = classify(a, bodies)
        markers = sum(len(crib["glyphs"]) - len(crib["text"]) for crib in cribs[ident])
        rows[ident] = {
            "status": "complete", "forced": a["forced"], "possible": a["possible"],
            "stable_chart": charts[0]["possible"], "min_context_errors": a["min_errors"],
            "density": base["density"], "density_pass": base["density_pass"],
            "qualified": base["without_context_veto"] and charts[0]["possible"] and a["min_errors"] * 20 > 3 * markers,
        }
    dump(GENERATED / "skew_sealed.json", {
        "start": start, "end": utc(), "inputs": {name: digest(path) for name, path in paths.items()},
        "rows": rows, "cpu_seconds": time.process_time() - began,
    })


def propagate(current, blank, common, rare):
    updated = [[0] * 10 for _ in range(11)]
    for c, row in enumerate(current):
        for r, mass in enumerate(row):
            updated[c][r] += mass * (blank + c * common + r * rare)
            if c < 10:
                updated[c + 1][r] += mass * (10 - c) * common
            if r < 9:
                updated[c][r + 1] += mass * (9 - r) * rare
    return updated


def verify_outcomes(current, positions, blank, common, rare):
    for c in range(11):
        for r in range(10):
            terms = (
                (-1) ** (c + r - i - j) * math.comb(c, i) * math.comb(r, j)
                * (blank + i * common + j * rare) ** positions
                for i in range(c + 1) for j in range(r + 1)
            )
            assert current[c][r] == math.comb(10, c) * math.comb(9, r) * sum(terms)


def exact_curve(weight, slots, conditioned):
    total_weight = 10 * weight + 9
    blank, common, rare = (0, weight, 1) if conditioned else (22 * total_weight, 3 * weight, 3)
    denom_per_step = blank + 10 * common + 9 * rare
    current = [[0] * 10 for _ in range(11)]
    current[0][0] = 1
    answer = {}
    crossing = None
    denominator = 1
    step = 0
    while step < max(slots) or (not conditioned and crossing is None):
        step += 1
        current = propagate(current, blank, common, rare)
        denominator *= denom_per_step
        fraction = Fraction(sum(row[r] for c, row in enumerate(current) for r in range(10) if r + c >= 16), denominator)
        passes = fraction >= Fraction(3, 4)
        verify = step in slots or (not conditioned and passes and crossing is None)
        if verify:
            assert sum(map(sum, current)) == denominator
            verify_outcomes(current, step, blank, common, rare)
            answer[step] = float(fraction)
        if passes and crossing is None:
            crossing = step
    return answer, crossing


def independent_label(quantile, common, rare, weight):
    denominator = 10 * weight + 9
    support = [label for label in common for _ in range(weight)] + rare
    # Compare against a literal interval table rather than common/rare index arithmetic.
    return next(label for i, label in enumerate(support) if quantile < (i + 1) / denominator)


def grade():
    start = utc()
    began = time.process_time()
    sealed_path = GENERATED / "skew_sealed.json"
    frozen = load(sealed_path)
    for name, value in frozen["inputs"].items():
        assert value == digest(GENERATED / f"skew_{name}.json")
    reveal = utc()
    assert reveal >= frozen["end"]
    answers_path = GENERATED / "skew_answers.json"
    answers = load(answers_path)
    dense_answers = load(GENERATED / "dense_answers.json")
    packets = {packet["pair"]: packet for packet in dense_answers["pairs"]}
    original_training = {row["id"]: row["cribs"] for row in load(GENERATED / "dense_training.json")["packets"]}
    training = {row["id"]: row["cribs"] for row in load(GENERATED / "skew_training.json")["packets"]}
    holds = {row["id"]: row["bodies"] for row in load(GENERATED / "skew_holdout.json")["packets"]}
    rows = {weight: [] for weight in WEIGHTS}
    total = Counter()
    for ident, (pair, weight, original_id) in answers["ids"].items():
        packet = packets[pair]
        key = answers["keys"][str(pair)]
        reserve = set(packet["reserve"])
        assert set(key["common"]).isdisjoint(key["rare"])
        assert set(key["common"] + key["rare"]) == reserve
        record = dict(frozen["rows"][ident])
        record["id"], record["pair"] = ident, pair
        proposed = set(record.get("forced", []))
        visible = set()
        held_hits = held_total = 0
        for i, (body, quantiles) in enumerate(zip(packet["bodies"], key["quantiles"])):
            inserts = dict(zip(body["gaps"], [independent_label(q, key["common"], key["rare"], weight) for q in quantiles]))
            position = body["positions"]["insertion"]
            # The original chart and new marks generate this alternative by a literal walk.
            rings = {char: itertools.cycle(bank) for char, bank in packet["chart"].items()}
            sequence = []
            for j, char in enumerate(body["text"]):
                sequence.append(next(rings[char]))
                if j in inserts:
                    sequence.append(inserts[j])
            replay = {**body, "glyphs": {"insertion": sequence},
                      "markers": {"insertion": sorted(inserts.items())}}
            marks = replay_body(replay, "insertion", packet["chart"], reserve, packet["context_tags"], packet["swaps"], i >= 4)
            assert marks == {position[j] + 1 for j in inserts}
            if i >= 4:
                assert holds[ident][i - 4] == sequence
                held_total += len(marks)
                held_hits += sum(sequence[j] in proposed for j in marks)
            else:
                for crib, old in zip(training[ident], original_training[original_id]):
                    if crib["body"] != i:
                        continue
                    assert (crib["text"], crib["start"], crib["stop"]) == (old["text"], old["start"], old["stop"])
                    assert sequence[crib["start"]:crib["stop"]] == crib["glyphs"]
                    visible.update(crib["glyphs"])
                    total["training_spans"] += 1
            total["body_replays"] += 1
            total["ciphertext_tokens"] += len(sequence)
        record["seen_reserve"] = len(visible & reserve)
        record["seen_ordinary"] = len(visible - reserve)
        record["training_markers"] = sum(len(crib["glyphs"]) - len(crib["text"]) for crib in training[ident])
        record["heldout_token_coverage"] = held_hits / held_total
        if record["status"] == "complete":
            assert proposed <= reserve <= set(record["possible"])
            assert record["stable_chart"]
            if record["seen_ordinary"] < 64:
                assert len(proposed) <= record["seen_reserve"]
            record["recall"] = len(proposed) / 19
            record["correct_call"] = record["qualified"] and len(proposed) >= 16
        rows[weight].append(record)
    by_weight = {}
    for weight, panel in rows.items():
        marker_counts = {row["training_markers"] for row in panel}
        gap_counts = {sum(len(crib["text"]) - 1 for crib in training[row["id"]]) for row in panel}
        unconditional, minimum = exact_curve(weight, gap_counts | {300, 400, 500, 750, 1000}, False)
        conditional, _ = exact_curve(weight, marker_counts, True)
        for row in panel:
            row["visibility_probability"] = conditional[row["training_markers"]]
        by_weight[weight] = {
            "complete": sum(row["status"] == "complete" for row in panel),
            "correct_calls": sum(row.get("correct_call", False) for row in panel),
            "seen_16": sum(row["seen_reserve"] >= 16 for row in panel),
            "all_ordinary_seen": sum(row["seen_ordinary"] == 64 for row in panel),
            "conditional_expected_seen_16": sum(row["visibility_probability"] for row in panel),
            "minimum_gaps_for_75pct": minimum, "unconditional_dose": unconditional, "conditional": conditional,
        }
    runtime = {name: load(GENERATED / f"skew_{name}.json")["cpu_seconds"]
               for name in ("fit_forward", "fit_reverse", "chart_forward", "chart_reverse")}
    runtime.update(generate=answers["cpu_seconds"], seal=frozen["cpu_seconds"], grade=time.process_time() - began)
    dump(RESULTS / "skew.json", {
        "start": start, "end": utc(), "answer_reveal": reveal, "seal_time": frozen["end"],
        "seal": digest(sealed_path), "answer": digest(answers_path), "protocol": answers["protocol"],
        "rows": rows, "summary": by_weight, "checks": dict(total), "cpu_seconds": runtime,
    })
    for weight, result in by_weight.items():
        print(weight, {key: value for key, value in result.items() if not isinstance(value, dict)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "train", "chart", "seal", "grade"))
    parser.add_argument("--strategy", choices=("forward", "reverse"), default="forward")
    args = parser.parse_args()
    if args.stage in ("prepare", "seal", "grade"):
        globals()[args.stage]()
    elif args.stage == "train":
        fit_stage(args.strategy, "skew", 45)
    else:
        continuity_stage(args.strategy, "skew", 35)


if __name__ == "__main__":
    main()
