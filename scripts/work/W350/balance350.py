"""Equal-exposure scoring on all six-train/three-test partitions."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from math import fsum, log
from pathlib import Path
import random
from time import perf_counter

from score350 import LABELS, PERIOD, PREFIX, cells

ROOT = Path(__file__).resolve().parents[3]
BULK = ROOT / "generated/work_W350"
RESULTS = ROOT / "results/work/W350"
NAMESPACE = "W350|balance"
HOLDOUTS = tuple(combinations(range(9), 3))


def load(path):
    return json.loads(path.read_bytes())


def store(path, value):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, separators=(",", ":"), allow_nan=False)
        handle.write("\n")


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def seed_for_fold(layout, split, side, phase):
    split_name = "-".join(map(str, split))
    return random.Random(f"{NAMESPACE}|{layout}|{split_name}|{side}|{phase}")


def indexes(lengths, bodies):
    result = [[] for _ in range(PERIOD)]
    for body in bodies:
        for position in range(PREFIX, lengths[body]):
            result[(position - 1) % PERIOD].append((body, position))
    return result


def geometry(lengths, layout, split):
    sides = []
    for side, bodies in (("train", [body for body in range(9) if body not in split]), ("test", split)):
        groups = indexes(lengths, bodies)
        quota = min(map(len, groups))
        sides.append([seed_for_fold(layout, split, side, phase).sample(group, quota)
                      for phase, group in enumerate(groups)])
    return sides


def score_fold(packet, train, held):
    observed = packet["panels"]
    training = [Counter(observed[body][cell] for body, cell in phase) for phase in train]
    scoring = [Counter(observed[body][cell] for body, cell in phase) for phase in held]
    train_count, test_count = len(train[0]), len(held[0])
    assert train_count and test_count
    ratios = [log(k + 1) for k in range(2 * train_count + 1)]
    penalty = log((LABELS + 2 * train_count) / (LABELS + train_count))
    separate = fsum(uses * (ratios[count[glyph]] - log(LABELS + train_count))
                    for active, count in zip(scoring, training) for glyph, uses in active.items())
    cached = {}
    for grouping in packet["matchings"]:
        for a, b in grouping:
            if (a, b) not in cached:
                increment = fsum(uses * (ratios[training[p][glyph] + training[q][glyph]]
                                         - ratios[training[p][glyph]] - penalty)
                                 for p, q in ((a, b), (b, a)) for glyph, uses in scoring[p].items())
                cached[a, b] = increment
    scores = [separate, *(separate + fsum(cached[tuple(pair)] for pair in grouping)
                          for grouping in packet["matchings"])]
    return {"q": [train_count, test_count], "log_probabilities": scores}


def support_decomposition(packet):
    panels = packet["panels"]
    train = [Counter() for _ in range(PERIOD)]
    for phase, glyph in cells(panels, range(6)):
        train[phase][glyph] += 1
    sizes = [sum(count.values()) for count in train]
    heldout = cells(panels, range(6, 9))
    parts = []
    for grouping in packet["matchings"]:
        partner = {a: b for first, second in grouping for a, b in ((first, second), (second, first))}
        bins = [[], [], [], []]
        for phase, glyph in heldout:
            other = partner[phase]
            own, companion = train[phase][glyph], train[other][glyph]
            p0 = (own + 1) / (LABELS + sizes[phase])
            p1 = (own + companion + 1) / (LABELS + sizes[phase] + sizes[other])
            bins[2 * bool(own) + bool(companion)].append(log(p1 / p0))
        parts.append([[len(values), fsum(values)] for values in bins])
    return parts


def main():
    start = perf_counter()
    packets_path = BULK / "primary_packets.json"
    packets = load(packets_path)
    original_seal = load(RESULTS / "primary_seal.json")
    assert sha(packets_path) == original_seal["packets_sha256"]
    layouts = {}
    for case in load(BULK / "primary_answers.json")["cases"]:
        keys = case["tickets"]
        token = sha256(f"{keys['plant']}|{keys['euler']}".encode()).hexdigest()[:24]
        layouts.update({ticket: token for ticket in keys.values()})
    assert set(layouts) == {packet["id"] for packet in packets}
    rows = []
    for packet in packets:
        layout = layouts[packet["id"]]
        lengths = [len(panel) for panel in packet["panels"]]
        folds = [score_fold(packet, *geometry(lengths, layout, split)) for split in HOLDOUTS]
        rows.append({"id": packet["id"], "folds": folds, "support_bins": support_decomposition(packet)})
    score_path = BULK / "balance_scores.json"
    store(score_path, rows)
    store(RESULTS / "balance_seal.json", {"primary_packets_sha256": sha(packets_path),
          "scores_sha256": sha(score_path), "scorer_sha256": sha(Path(__file__)), "tickets": len(rows),
          "folds_each": len(HOLDOUTS), "scoring_seconds": perf_counter() - start})
    print(f"Sealed {len(rows) * len(HOLDOUTS)} balanced train/test folds")


if __name__ == "__main__":
    main()
