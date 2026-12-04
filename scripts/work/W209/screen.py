"""W209's fixed train/holdout test, paired plants and triplet-margin reference."""

import argparse
import csv
import json
import math
import random
import time
from collections import defaultdict
from pathlib import Path


NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
LABELS = tuple(range(83))
COORDINATES = (25, 5, 1)
TRAIN = 6
SEED = 20920261204
DRAWS = 399
TOL = 1e-12
RESULTS = Path("results/work/W209")
BULK = Path("generated/work_W209")

# Both endpoint intervals from each published atlas row, in its listed order.
CORES = (
    (("E1", 52, 77), ("E2", 64, 89)),
    (("W1", 61, 86), ("E2", 36, 61)),
    (("W1", 28, 56), ("E2", 33, 61)),
    (("W1", 59, 86), ("E2", 69, 96)),
    (("W1", 31, 56), ("E2", 71, 96)),
    (("E3", 62, 90), ("E4", 71, 99)),
    (("E3", 62, 90), ("W4", 74, 102)),
    (("E3", 62, 90), ("E5", 72, 100)),
    (("E4", 67, 101), ("W4", 70, 104)),
    (("E4", 81, 107), ("W4", 84, 110)),
    (("E4", 56, 89), ("E5", 57, 90)),
    (("E4", 67, 97), ("E5", 68, 98)),
    (("E4", 70, 98), ("E5", 71, 99)),
    (("E4", 71, 99), ("E5", 72, 100)),
    (("W4", 67, 100), ("E5", 65, 98)),
    (("W4", 73, 101), ("E5", 71, 99)),
    (("W4", 74, 102), ("E5", 72, 100)),
    (("W4", 33, 66), ("E5", 32, 65)),
)


def rng(stage, case=0):
    return random.Random(SEED * 10**8 + stage * 10**5 + case)


def write_json(path, payload):
    path.write_text(json.dumps(payload, sort_keys=True, indent=2, allow_nan=False) + "\n")


def save_compact(path, payload):
    path.write_text(json.dumps(payload, separators=(",", ":"), allow_nan=False) + "\n")


def build_mask():
    masked = [set(range(24)) for _ in PANELS]
    for pair in CORES:
        for panel, start, stop in pair:
            body = PANELS.index(panel)
            assert 0 <= start < stop <= LENGTHS[body]
            masked[body].update(range(start, stop))
    return tuple(tuple(i in excluded for i in range(length)) for excluded, length in zip(masked, LENGTHS))


MASK = build_mask()
CENTERS = tuple(
    tuple(i for i in range(1, len(mask) - 1) if not any(mask[i - 1:i + 2]))
    for mask in MASK
)
SITES = tuple((body, center) for body, positions in enumerate(CENTERS) for center in positions)
ARMS = tuple(tuple(int((label // factor) % 5 >= 2) for factor in COORDINATES) for label in LABELS)


def assert_words(words):
    assert tuple(map(len, words)) == LENGTHS
    for word in words:
        assert all(label in LABELS for label in word)
        assert all(a != b for a, b in zip(word, word[1:]))


def load_eyes():
    panels = {name: [] for name in NAMES}
    with Path("data/derived/trigrams.csv").open(newline="") as handle:
        for row in csv.DictReader(handle):
            entries = panels[row["message"]]
            assert int(row["index"]) == len(entries)
            value = int(row["value"])
            entries.append(value)
    words = [panels[name][1:] for name in NAMES]
    assert_words(words)
    return words


def build_plan(words):
    """Keep live rows and any fixed candidate assignments across shuffles."""
    groups = defaultdict(list)
    for index, (body, site) in enumerate(SITES):
        groups[words[body][site]].append(index)
    menu = []
    for glyph, indices in sorted(groups.items()):
        training = [j for j in indices if SITES[j][0] < TRAIN]
        if len(training) < 6:
            continue
        by_coordinate = [
            tuple((index, SITES[index][0], ARMS[words[SITES[index][0]][SITES[index][1] - 1]][digit])
                  for index in indices)
            for digit in range(3)
        ]
        for digit, rows in enumerate(by_coordinate):
            train_arm1 = sum(arm for _, body, arm in rows if body < TRAIN)
            if min(train_arm1, len(training) - train_arm1) >= 3:
                menu.append((glyph, digit, rows))
    observed = bytes(words[body][site + 1] for body, site in SITES)
    return tuple(groups[glyph] for glyph in sorted(groups)), menu, observed


def histograms(rows, successors):
    by_body = [[[0] * 5 for _ in range(2)] for _ in PANELS]
    for index, body, arm in rows:
        by_body[body][arm][successors[index] // 25] += 1
    training = [[sum(by_body[body][arm][digit] for body in range(TRAIN))
                 for digit in range(5)] for arm in range(2)]
    return by_body, training


def gain(counts, fit):
    denominator = [sum(row) + 5 for row in fit]
    pooled_denominator = sum(denominator) - 5
    terms = []
    for arm, observed in enumerate(counts):
        for digit, count in enumerate(observed):
            if count:
                numerator = (fit[arm][digit] + 1) * pooled_denominator
                divisor = denominator[arm] * (fit[0][digit] + fit[1][digit] + 1)
                terms.append(count * math.log(numerator / divisor))
    return math.fsum(terms)


def out_of_body(by_body, training):
    return [
        gain(held, [[total - count for total, count in zip(train_arm, held_arm)]
                    for train_arm, held_arm in zip(training, held)])
        for held in by_body[:TRAIN]
    ]


def measure(menu, successors, detail=False):
    candidates = []
    for glyph, digit, rows in menu:
        by_body, training = histograms(rows, successors)
        fold_gains = out_of_body(by_body, training)
        candidates.append((math.fsum(fold_gains), glyph, digit, by_body, training, fold_gains))
    if not candidates:
        return {"choice": None, "total": None, "replication": False, "menu": []}
    top = max(candidate[0] for candidate in candidates)
    tied = [item for item in candidates if item[0] >= top - TOL]
    training_gain, glyph, digit, by_body, training, fold_gains = tied[0]
    held_gains = [gain(held, training) for held in by_body[TRAIN:]]
    both_arms = [all(map(sum, held)) for held in by_body[TRAIN:]]
    result = {
        "choice": [glyph, digit],
        "total": math.fsum(held_gains),
        "replication": sum(arms and value > TOL for arms, value in zip(both_arms, held_gains)) >= 2,
    }
    if detail:
        result.update(
            training_gain=training_gain, fold_gains=fold_gains, held_gains=held_gains,
            both_arms=both_arms, by_body=by_body, training_counts=training,
            menu=[[item[1], item[2], item[0]] for item in candidates],
            tied=[[item[1], item[2]] for item in tied],
            locations=[[body, SITES[index][1], arm] for g, d, rows in menu
                       if (g, d) == (glyph, digit) for index, body, arm in rows],
        )
    return result


def shuffled_successors(groups, observed, source):
    assigned = bytearray(observed)
    for group in groups:
        if len(group) < 2:
            continue
        pool = [observed[j] for j in group]
        source.shuffle(pool)
        for index, label in zip(group, pool):
            assigned[index] = label
    return bytes(assigned)


def score(words, stage, case=0):
    assert_words(words)
    groups, menu, observed = build_plan(words)
    result = measure(menu, observed, detail=True)
    ranks = []
    source = rng(stage, case)
    stem = f"stage{stage}_case{case:02d}"
    with (BULK / f"{stem}.bin").open("wb") as stream:
        for _ in range(DRAWS):
            shuffled = shuffled_successors(groups, observed, source)
            stream.write(shuffled)
            reference = measure(menu, shuffled)
            ranks.append([reference["choice"], reference["total"], reference["replication"]])
    total = result["total"]
    hits = None if total is None else sum(
        entry[1] is not None and entry[1] >= total - TOL for entry in ranks
    )
    result["null_hits"] = hits
    result["p"] = None if hits is None else (1 + hits) / (DRAWS + 1)
    result["qualified"] = result["replication"] and result["p"] <= .05
    save_compact(BULK / f"{stem}.json", {"words": words, "references": ranks})
    return result


def select_sites(available, count, source):
    assert 0 <= count <= len(available)
    for _ in range(4096):
        sites = sorted(source.sample(available, count))
        if all(right - left >= 3 for left, right in zip(sites, sites[1:])):
            return sites
    raise TimeoutError("disjoint-plant placement capped at 4096 attempts")


def fill_word(length, fixed, glyph, tape):
    word = []
    for index, uniform in enumerate(tape):
        if index in fixed:
            word.append(fixed[index])
        else:
            previous = word[-1] if word else None
            next_fixed = fixed.get(index + 1)
            allowed = [x for x in LABELS if x not in (glyph, previous, next_fixed)]
            word.append(allowed[int(uniform * len(allowed))])
    assert len(word) == length
    return word


def planted_pair(case):
    source = rng(10, case)
    glyph = source.choice(LABELS)
    coordinate = source.randrange(3)
    digits = source.sample(range(4), 2)
    banks = [[x for x in LABELS if x != glyph and x // 25 == digit] for digit in digits]
    predecessor_banks = [[x for x in LABELS if x != glyph and ARMS[x][coordinate] == arm]
                         for arm in range(2)]
    positive = []
    switched = []
    planted = []
    for body, length in enumerate(LENGTHS):
        sites = select_sites(CENTERS[body], 4, source)
        roles = [0, 0, 1, 1]
        source.shuffle(roles)
        predecessors = [iter(source.sample(bank, 2)) for bank in predecessor_banks]
        labels = [next(predecessors[arm]) for arm in roles]
        permutation = list(range(4))
        if body >= TRAIN:
            source.shuffle(permutation)
        switched_roles = [roles[index] for index in permutation]
        successor_tape = [source.random() for _ in sites]
        background_tape = [source.random() for _ in range(length)]
        for assigned_roles, words in ((roles, positive), (switched_roles, switched)):
            fixed = {}
            for site, predecessor in zip(sites, labels):
                fixed.update({site - 1: predecessor, site: glyph})
            for site, role, uniform in zip(sites, assigned_roles, successor_tape):
                next_predecessor = fixed.get(site + 2)
                allowed = [label for label in banks[role] if label != next_predecessor]
                fixed[site + 1] = allowed[int(uniform * len(allowed))]
            words.append(fill_word(length, fixed, glyph, background_tape))
        planted.append({"sites": sites, "roles": roles, "predecessors": labels, "permutation": permutation})
    assert positive[:TRAIN] == switched[:TRAIN]
    return positive, switched, {"target": [glyph, coordinate], "digits": digits, "bodies": planted}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eyes"))
    args = parser.parse_args()
    started = time.monotonic()
    if args.stage == "controls":
        rows = []
        for case in range(24):
            positive, switched, truth = planted_pair(case)
            yes = score(positive, 11, case)
            other = score(switched, 12, case)
            assert yes["choice"] == other["choice"] and yes["menu"] == other["menu"]
            rows.append({"case": case, "truth": truth, "merged": yes, "switched": other})
        counts = {name: sum(row[name]["qualified"] for row in rows) for name in ("merged", "switched")}
        write_json(RESULTS / "controls.json", {
            "counts": counts, "calibration_passed": counts["merged"] >= 18 and counts["switched"] <= 2,
            "cases": rows, "seconds": time.monotonic() - started,
        })
        print(counts)
    else:
        result = score(load_eyes(), 20)
        write_json(RESULTS / "eyes.json", {
            "centers_per_body": list(map(len, CENTERS)), "blocked_per_body": list(map(sum, MASK)),
            "observed": result, "seconds": time.monotonic() - started,
        })
        print(result)


if __name__ == "__main__":
    main()
