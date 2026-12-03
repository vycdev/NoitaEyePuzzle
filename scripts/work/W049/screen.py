"""Generate and score the frozen W049 matched synthetic packets."""

import json
import random
from pathlib import Path
from time import perf_counter


LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
PHASES = range(3)
ARMS = ("plant", "null")
RESULTS = Path(__file__).resolve().parents[3] / "results/work/W049"


def plant_trace(length, phase, rng):
    classes = [rng.randrange(3) for _ in range(phase)]
    last_missing = None
    while len(classes) + 3 <= length:
        if rng.randrange(3) == 0:
            doubled = rng.randrange(3) if last_missing is None else last_missing
            last_missing = rng.choice([c for c in PHASES if c != doubled])
            single = 3 - doubled - last_missing
            triple = [doubled, doubled, single]
        else:
            triple = list(PHASES)
        rng.shuffle(triple)
        classes.extend(triple)
    classes.extend(rng.randrange(3) for _ in range(length - len(classes)))
    return classes


def null_trace(classes, phase, rng):
    shuffled = classes.copy()
    for start in range(phase, len(classes) - 2, 3):
        triple = classes[start:start + 3]
        if len(set(triple)) == 2:
            permutation = list(PHASES)
            rng.shuffle(permutation)
            shuffled[start:start + 3] = [permutation[c] for c in triple]
    return shuffled


def draw_labels(classes, groups, rng):
    labels = []
    previous = None
    for c in classes:
        previous = rng.choice([label for label in groups[c] if label != previous])
        labels.append(previous)
    return labels


def generate_pair(index):
    seed = {
        "plant_trace": 4900100 + index,
        "plant_labels": 4900200 + index,
        "null_trace": 4900300 + index,
        "null_labels": 4900400 + index,
    }
    rng = random.Random(seed["plant_trace"])
    labels = list(range(83))
    rng.shuffle(labels)
    chart = [0] * 83
    for c, group in enumerate((labels[:28], labels[28:56], labels[56:])):
        for label in group:
            chart[label] = c
    groups = [[label for label, cls in enumerate(chart) if cls == c] for c in PHASES]
    phase = rng.randrange(3)
    planted = [plant_trace(length, phase, rng) for length in LENGTHS]
    null_rng = random.Random(seed["null_trace"])
    shuffled = [null_trace(classes, phase, null_rng) for classes in planted]

    pair = {"index": index, "seed": seed, "chart": chart, "phase": phase}
    for arm, traces in zip(ARMS, (planted, shuffled)):
        label_rng = random.Random(seed[f"{arm}_labels"])
        pair[arm] = {
            "classes": traces,
            "bodies": [draw_labels(classes, groups, label_rng) for classes in traces],
        }
    return pair


def score_body(classes, phase):
    invalid = []
    links = []
    previous_missing = previous_start = None
    starts = range(phase, len(classes) - 2, 3)
    for start in starts:
        triple = classes[start:start + 3]
        counts = [triple.count(c) for c in PHASES]
        if 3 in counts:
            invalid.append(start)
        elif 2 in counts:
            doubled = counts.index(2)
            if previous_start is not None:
                links.append([previous_start, start, previous_missing, doubled])
            previous_start = start
            previous_missing = counts.index(0)
    return {"triplets": len(starts), "invalid": invalid, "links": links}


def score_split(classes, phase):
    bodies = [score_body(body, phase) for body in classes]
    return {
        "phase": phase,
        "class_violations": sum(len(body["invalid"]) for body in bodies),
        "recurrence_violations": sum(link[2] != link[3] for body in bodies for link in body["links"]),
        "link_count": sum(len(body["links"]) for body in bodies),
        "bodies": bodies,
    }


def score_packet(chart, bodies):
    classes = [[chart[label] for label in body] for body in bodies]
    training = [score_split(classes[:6], phase) for phase in PHASES]
    winner = min(training, key=lambda score: (
        score["class_violations"] + score["recurrence_violations"], score["phase"]
    ))
    holdout = score_split(classes[6:], winner["phase"])
    passed = (
        holdout["class_violations"] == 0
        and holdout["recurrence_violations"] == 0
        and holdout["link_count"] >= 8
    )
    return {"training": training, "holdout": holdout, "passed": passed}


def write_json(name, data):
    (RESULTS / name).write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")


def main():
    start = perf_counter()
    pairs = [generate_pair(index) for index in range(8)]
    scores = [
        {"index": pair["index"], **{
            arm: score_packet(pair["chart"], pair[arm]["bodies"]) for arm in ARMS
        }}
        for pair in pairs
    ]
    RESULTS.mkdir(parents=True, exist_ok=True)
    write_json("packets.json", pairs)
    write_json("scores.json", scores)
    print(f"Scored {len(pairs)} synthetic matched pairs in {perf_counter() - start:.6f} seconds")


if __name__ == "__main__":
    main()
