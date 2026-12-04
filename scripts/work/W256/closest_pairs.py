#!/usr/bin/env python3
"""Compare the closest source-supported paired tails with the uniform W256 banks."""

import argparse
import itertools
import signal
import subprocess
import sys
from collections import Counter
from pathlib import Path

from library_pairs import distance
from prose import ALPHABET, WIDTH, first_libraries, model, pools, replace, stream
from study_prose import (
    HOLD, READERS, RESULT, SEEDS, SIZE, bounded, engine, grade, menu, protocol_pin, ticket,
)
from run import file_pin, load, save
from study import CpuCap


def closest(truth, branches):
    originals = [truth[panel][boundary:] for panel, boundary, *_ in branches]
    rankings, histograms = [], []
    for original, (_, _, tails, _, _) in zip(originals, branches):
        costs = {tail: distance(original, tail) for tail in tails}
        rankings.append(sorted(costs, key=lambda tail: (costs[tail], tail))[:15])
        histograms.append(Counter(costs.values()))
    pairs = sorted(itertools.product(*rankings), key=lambda x: (
        sum(distance(a, b) for a, b in zip(originals, x)), x
    ))[:15]
    total = Counter()
    for (a, n_a), (b, n_b) in itertools.product(*[hist.items() for hist in histograms]):
        total[a + b] += n_a * n_b
    distances = [sum(distance(a, b) for a, b in zip(originals, pair)) for pair in pairs]
    cutoff = [x for x in sorted(total) for _ in range(min(15, total[x]))][:15]
    assert distances == cutoff and len(set(pairs)) == 15
    for idx, ranking in enumerate(rankings):
        pool = branches[idx][2]
        original = originals[idx]
        assert all((distance(original, tail), tail) >= (distance(original, ranking[-1]), ranking[-1])
                   for tail in set(pool) - set(ranking))
    return pairs, distances, total


def build(path, seed):
    prefix_path = path / "prefix.json.gz"
    prefix = load(prefix_path)
    score = load(path / "score.json")
    truth_index = score["truth"]
    truth = prefix["bank"][truth_index]
    early, _, _, _ = pools()
    branches = first_libraries(early, truth)
    pairs, distances, histogram = closest(truth, branches)
    labels = load(path / "answers.json.gz")["labels"]
    keep = [(tuple(row), label, None) for row, label in zip(prefix["bank"], labels) if label != "joint"]
    bank = keep + [(replace(truth, branches, pair), "joint", d) for pair, d in zip(pairs, distances)]
    stream(seed, "closest-order").shuffle(bank)
    assert len({rows for rows, _, _ in bank}) == 32
    for entry, _, _ in bank:
        model.check_tree(entry, clipped=True)
    save(path / "closest.prefix.json.gz", {"bank": [row for row, _, _ in bank], "wire": prefix["wires"]["planted"]})
    save(path / "closest.labels.json", {
        "labels": [label for _, label, _ in bank], "distances": [d for _, _, d in bank],
        "population_distances": histogram, "source_prefix": file_pin(prefix_path),
    })


def screen(path):
    input_path = path / "closest.prefix.json.gz"
    packet = load(input_path)
    bank = [engine.encode(x, ALPHABET) for x in packet["bank"]]
    wire = packet["wire"]
    fits = engine.census(bank, wire, menu(), SIZE, READERS)
    matches = fits["shared"]
    replays = engine.binding_replays(
        bank, wire, menu(), {"shared": matches, "separate": [[] for _ in bank]}, SIZE, READERS
    )
    save(path / "closest.fit.sealed.json.gz", {
        "prefix": file_pin(input_path), "matches": matches, "replays": replays,
    })


def forecast(path):
    fit_path, prefix_path = path / "closest.fit.sealed.json.gz", path / "closest.prefix.json.gz"
    fitted, prefix = load(fit_path), load(prefix_path)
    assert fitted["prefix"] == file_pin(prefix_path)
    hold_path = path / "hold-cipher.json.gz"
    extra = load(hold_path)["wires"]["planted"]
    bank = [engine.encode(x, ALPHABET) for x in prefix["bank"]]
    forecasts = engine.forecast_bank(
        bank, prefix["wire"], extra, menu(),
        {"shared": fitted["matches"], "separate": [[] for _ in bank]}, SIZE, READERS,
    )["shared"]
    save(path / "closest.forecast.sealed.json.gz", {
        "fit": file_pin(fit_path), "hold": file_pin(hold_path), "forecasts": forecasts,
    })


def score_packet(path, seed):
    fit_path, forecast_path = path / "closest.fit.sealed.json.gz", path / "closest.forecast.sealed.json.gz"
    fitted, predictions = load(fit_path), load(forecast_path)
    assert predictions["fit"] == file_pin(fit_path)
    assert predictions["hold"] == file_pin(path / "hold-cipher.json.gz")
    metadata = load(path / "closest.labels.json")
    truth = metadata["labels"].index("truth")
    answers = load(path / "answers.json.gz")
    actual = [row[WIDTH:WIDTH + HOLD] for row in answers["bodies"]]
    legal = [i for i, indices in enumerate(fitted["matches"]) if indices]
    assert truth in legal and menu().index(tuple(answers["schedule"])) in fitted["matches"][truth]
    wrong = [i for i in legal if i != truth]
    facts = {
        "seed": seed, "sole_true": legal == [truth], "false_singleton": len(wrong) == 1,
        "forecast": grade(predictions["forecasts"]["present"], actual, ALPHABET),
        "absent_forecast": grade(predictions["forecasts"]["leave_one_out"][truth], actual, ALPHABET),
        "wrong_survivors": [
            {
                "index": i, "kind": metadata["labels"][i], "distance": metadata["distances"][i],
                "schedules": fitted["matches"][i],
            }
            for i in wrong
        ],
        "admitted_pair_distances": sorted(x for x in metadata["distances"] if x is not None),
        "population_distances": metadata["population_distances"],
        "train_replays": fitted["replays"], "forecast_seal": file_pin(forecast_path),
    }
    save(path / "closest.score.json", facts)


def packet(path, seed):
    build(path, seed)
    screen(path)
    forecast(path)
    score_packet(path, seed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, choices=SEEDS)
    args = parser.parse_args()
    if args.seed is not None:
        path = ticket(args.seed)
        try:
            bounded(path, "closest", 45, lambda: packet(path, args.seed))
        except CpuCap:
            sys.exit(124)
        return
    rows = []
    for seed in SEEDS:
        path = ticket(seed)
        if not (path / "score.json").is_file():
            rows.append({"seed": seed, "unknown": "primary packet unavailable"})
            continue
        child = subprocess.run([sys.executable, "-B", __file__, "--seed", str(seed)])
        if child.returncode in (124, -signal.SIGXCPU):
            rows.append({"seed": seed, "unknown": "45 CPU second cap"})
            print(seed, "cap", flush=True)
            continue
        child.check_returncode()
        row = load(path / "closest.score.json")
        row["time"] = load(path / "closest.time.json")
        rows.append(row)
        print(seed, row["sole_true"], row["false_singleton"], row["forecast"]["correct"], flush=True)
    save(RESULT / "closest.json", {
        "protocol": protocol_pin("### Follow-up 2 — Stress the closest joint rivals\n", "\n## Results\n"),
        "script": file_pin(Path(__file__)), "rows": rows,
    })


if __name__ == "__main__":
    main()
