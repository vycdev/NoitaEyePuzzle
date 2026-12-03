"""Generate, predict and grade the frozen F83 whole-suffix quotation test."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random
import re
import signal
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
BOOK = ROOT / "data/reference_texts/kalevala_english_pg5186.txt"
BOOK_HASH = "e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017"
UPSTREAM = {
    "W017/affine_quote_moves": "1b5fae747dcc6a90534ef93903bb4b5ac5e012e03041522aad77c1ac53016be5",
    "W032/affine_counterkeys": "e1fecdb7bc4b3b5a30c941b9f1af4ab84cdc6f48e31dc0d70a3ef1fdc1b2a09e",
}
GENERATED = ROOT / "generated/work_W098"
RESULTS = ROOT / "results/work/W098"
RUNES = ("III", "IV", "V", "VI", "VII", "VIII", "IX", "X")
SEED = 20261203098
FIELD = 83
TRAIN = 96
LENGTH = 128
DOSES = (16, 32)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        json.dump(data, stream, indent=2, sort_keys=True)
        stream.write("\n")


def upstream(name):
    path = ROOT / "scripts/work" / (name + ".py")
    assert digest(path) == UPSTREAM[name]
    sys.path.insert(0, str(path.parent))
    return __import__(path.stem)


def window(lines, rune, next_rune, rng):
    heading = lines.index(f"RUNE {rune}.")
    end = lines.index(f"RUNE {next_rune}.", heading + 1)
    subtitle = next(i for i in range(heading + 1, end) if lines[i].strip())
    verse = [(i + 1, re.sub("[^A-Z]", "", lines[i].upper())) for i in range(subtitle + 1, end)]
    text = ""
    starts = []
    for line, letters in verse:
        if letters:
            starts.append((line, len(text)))
            text += letters
    eligible = [(line, start) for line, start in starts if start + LENGTH <= len(text)]
    start_line, start = eligible[rng.randrange(len(eligible))]
    end_line = max(line for line, index in starts if index < start + LENGTH)
    return text[start:start + LENGTH], start_line, end_line, len(eligible)


def generate():
    prior = upstream("W032/affine_counterkeys")
    raw = BOOK.read_bytes()
    assert sha256(raw).hexdigest() == BOOK_HASH
    lines = raw.decode("utf-8").splitlines()
    queue = random.Random(SEED)
    public = []
    answers = []
    for rune, next_rune in zip(RUNES, RUNES[1:] + ("XI",)):
        seeds = {name: queue.getrandbits(64) for name in ("window", "chart", "affine", "anchors", "shuffle")}
        quote, first, last, eligible = window(lines, rune, next_rune, random.Random(seeds["window"]))
        coordinates = random.Random(seeds["anchors"]).sample(range(FIELD), DOSES[-1])
        chart, start, key, path = prior.plant(quote, sorted(set(quote)), seeds["chart"], seeds["affine"])
        training = sorted(set(zip(quote[:TRAIN], path[:TRAIN], path[1:TRAIN + 1])))
        public.append({
            "rune": rune,
            "training": training,
            "suffix_letters": quote[TRAIN:],
            "connector": path[TRAIN],
            "anchors": [(chart[x], x) for x in coordinates],
        })
        answers.append({
            "rune": rune,
            "start_line": first,
            "end_line": last,
            "eligible_starts": eligible,
            "quote": quote,
            "chart": chart,
            "start": start,
            "key": key,
            "path": path,
            "seeds": seeds,
        })
    write(GENERATED / "packets.json", public)
    write(GENERATED / "evaluator.json", answers)
    return {"packets": digest(GENERATED / "packets.json"), "evaluator": digest(GENERATED / "evaluator.json")}


def predict():
    affine = upstream("W017/affine_quote_moves")
    packets = GENERATED / "packets.json"
    cases = []
    for packet in read(packets):
        training = [tuple(edge) for edge in packet["training"]]
        predictions = {}
        for dose in DOSES:
            closure = affine.close_training(FIELD, training, dict(packet["anchors"][:dose]))
            source = packet["connector"]
            prefix = []
            stop = None
            for step, letter in enumerate(packet["suffix_letters"], 1):
                glyph, coordinate, reason = affine.predict(FIELD, closure, letter, source)
                if glyph is None:
                    stop = {"step": step, "letter": letter, "source": source, "coordinate": coordinate, "reason": reason}
                    break
                prefix.append(glyph)
                source = glyph
            predictions[str(dose)] = {
                "prefix": prefix,
                "stop": stop,
                "coordinates_known": len(closure.coordinates),
                "coordinates": sorted(closure.coordinates.items()),
                "moves": closure.moves,
                "conflict": closure.conflict,
            }
        cases.append({"rune": packet["rune"], "predictions": predictions})
    output = GENERATED / "predictions.json"
    write(output, {"packets": digest(packets), "runner": digest(Path(__file__)), "cases": cases})
    return {"predictions": digest(output)}


def first_difference(expected, actual):
    """Return one-based offset from the beginning of the compared run."""
    return next((step for step, (u, v) in enumerate(zip(expected, actual), 1) if u != v), None)


def swap_census(quote, path, chart, fixed, predictions):
    lengths = {dose: len(prediction["prefix"]) for dose, prediction in predictions.items()}
    learned = set().union(*(prediction["moves"] for prediction in predictions.values()))
    first_use = {}
    for step, (letter, glyph) in enumerate(zip(quote[TRAIN:], path[TRAIN:-1]), 1):
        first_use.setdefault((letter, chart.index(glyph)), step)

    letters = {}
    outcome_hash = sha256()
    for letter in sorted(learned):
        untrained = sorted(set(range(FIELD)) - fixed[letter].keys())
        suffix_first = {x: first_use[letter, x] for x in untrained if (letter, x) in first_use}
        departures = Counter()
        for u, v in combinations(untrained, 2):
            first = min(suffix_first.get(u, LENGTH - TRAIN + 1), suffix_first.get(v, LENGTH - TRAIN + 1))
            departures[first] += 1
            outcome_hash.update(f"{letter},{u},{v},{first}\n".encode("ascii"))

        letters[letter] = {
            "untrained_coordinates": untrained,
            "suffix_first_uses": suffix_first,
            "first_divergence_histogram": dict(departures),
        }

    totals_by_dose = {}
    for dose, prediction in predictions.items():
        total = Counter()
        examples = {}
        for letter in sorted(prediction["moves"]):
            departures = letters[letter]["first_divergence_histogram"]
            dormant = departures.get(LENGTH - TRAIN + 1, 0)
            total["swaps"] += sum(departures.values())
            total["dormant"] += dormant
            total["active"] += sum(departures.values()) - dormant
            total["detected"] += sum(n for first, n in departures.items() if first <= lengths[dose])
            suffix_first = letters[letter]["suffix_first_uses"]
            for u, v in combinations(letters[letter]["untrained_coordinates"], 2):
                first = min(suffix_first.get(u, 33), suffix_first.get(v, 33))
                category = "dormant" if first == 33 else "detected" if first <= lengths[dose] else "missed_active"
                examples.setdefault(category, [letter, u, v, first])
                if len(examples) == 3:
                    break
        totals_by_dose[dose] = {
            **{name: total[name] for name in ("swaps", "active", "detected", "dormant")},
            "examples": examples,
        }
    return {"letters": letters, "doses": totals_by_dose, "outcome_sha256": outcome_hash.hexdigest()}


def grade(seal):
    prior = upstream("W032/affine_counterkeys")
    predictions_file = GENERATED / "predictions.json"
    assert digest(predictions_file) == seal
    selected = read(predictions_file)
    packets_file = GENERATED / "packets.json"
    assert selected["packets"] == digest(packets_file)
    assert selected["runner"] == digest(Path(__file__))
    answers_file = GENERATED / "evaluator.json"
    packets, answers = read(packets_file), read(answers_file)
    cases = []
    for packet, answer, selection in zip(packets, answers, selected["cases"]):
        assert packet["rune"] == answer["rune"] == selection["rune"]
        quote, path, chart = answer["quote"], answer["path"], answer["chart"]
        true_suffix = path[TRAIN + 1:]
        training = [tuple(edge) for edge in packet["training"]]
        prior.replay_plant(quote, chart, answer["start"], answer["key"], path)
        shuffled, fixed, accidental = prior.complete_counterkey(
            sorted(set(quote)), training, {glyph: x for x, glyph in enumerate(chart)}, answer["seeds"]["shuffle"]
        )
        state = answer["start"]
        shuffled_path = [chart[state]]
        for letter in quote:
            state = shuffled[letter][state]
            shuffled_path.append(chart[state])
        assert shuffled_path[:TRAIN + 1] == path[:TRAIN + 1]
        predictions = selection["predictions"]
        census = swap_census(quote, path, chart, fixed, predictions)
        for dose, prediction in predictions.items():
            prefix = prediction["prefix"]
            census["doses"][dose].update(
                forced=len(prefix),
                plant_errors=sum(u != v for u, v in zip(prefix, true_suffix)),
                shuffle_first_mismatch=first_difference(prefix, shuffled_path[TRAIN + 1:]),
            )
        cases.append({
            "rune": packet["rune"],
            "start_line": answer["start_line"],
            "end_line": answer["end_line"],
            "eligible_starts": answer["eligible_starts"],
            "seeds": answer["seeds"],
            "training_triples": len(training),
            "alphabet_size": len(shuffled),
            "connector": packet["connector"],
            "quote_suffix": packet["suffix_letters"],
            "true_suffix": true_suffix,
            "shuffled_suffix": shuffled_path[TRAIN + 1:],
            "accidental_affine": accidental,
            "predictions": predictions,
            "swaps": census,
        })
    totals = {}
    for dose in map(str, DOSES):
        rows = [case["swaps"]["doses"][dose] for case in cases]
        totals[dose] = {
            name: sum(row[name] for row in rows)
            for name in ("forced", "plant_errors", "swaps", "active", "detected", "dormant")
        }
        totals[dose]["eight_correct"] = sum(row["forced"] >= 8 and row["plant_errors"] == 0 for row in rows)
        totals[dose]["shuffle_agrees_with_prefix"] = sum(row["shuffle_first_mismatch"] is None for row in rows)
    primary = totals["32"]
    qualifies = (
        primary["eight_correct"] >= 6
        and not any(row["plant_errors"] for row in totals.values())
        and primary["active"] > 0
        and 4 * primary["detected"] >= 3 * primary["active"]
    )
    receipt = {
        "script_sha256": digest(Path(__file__)),
        "upstream_sha256": UPSTREAM,
        "book_sha256": BOOK_HASH,
        "packets_sha256": digest(packets_file),
        "evaluator_sha256": digest(answers_file),
        "sealed_predictions_sha256": seal,
        "seed": SEED,
        "field": FIELD,
        "anchor_doses": DOSES,
        "training_length": TRAIN,
        "sequence_length": LENGTH,
        "cases": cases,
        "totals": totals,
        "qualifies_before_independent_replay": qualifies,
    }
    write(RESULTS / "whole_suffix.json", receipt)
    return totals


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
    print(json.dumps({"phase": args.phase, "seconds": round(perf_counter() - start, 3), **summary}))


if __name__ == "__main__":
    main()
