"""Common-chart PAM5 screens and exact deletion witnesses for W158."""

import csv
import json
from itertools import permutations, product
from pathlib import Path
from random import Random

from scripts.work.W040.verify import LEVELS, distance_squared, parity, pool_name


OUTPUT = Path("results/work/W158")
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
DIGITS = tuple(product(range(5), repeat=3))
GRID = tuple(product(LEVELS, repeat=3))
COMMON = tuple(permutations(LEVELS))
RULES = ("all_successors", "opposite_parity")
POOLS = ("000", "001", "010", "011")


def require(condition, explanation):
    if not condition:
        raise ValueError(explanation)


def write_json(name, data):
    (OUTPUT / name).write_text(json.dumps(data, separators=(",", ":")) + "\n")


def no_doubles(body):
    return all(a != b for a, b in zip(body, body[1:]))


def read_csv():
    raw = {name: [] for name in NAMES}
    with Path("data/derived/trigrams.csv").open(newline="") as handle:
        for record in csv.DictReader(handle):
            body = raw[record["message"]]
            label = int(record["value"])
            written_digits = tuple(int(digit) for digit in record["digits_base5"])
            require(0 <= label < 125 and DIGITS[label] == written_digits, "Invalid CSV label")
            require(int(record["index"]) == len(body), "Unexpected CSV index")
            body.append(label)
    require(all(body[1] == 66 for body in raw.values()), "Unexpected first body glyph")
    bodies = tuple(tuple(raw[name][1:]) for name in NAMES)
    require(tuple(map(len, bodies)) == LENGTHS, "Unexpected body lengths")
    require(len({label for body in bodies for label in body}) == 83, "Unexpected support")
    require(all(map(no_doubles, bodies)), "An original body has an adjacent double")
    return bodies


def points_for(chart):
    return tuple(tuple(chart[digit] for digit in digits) for digits in DIGITS)


def legal(distance, rule):
    # This function is called only within one complementary pool. A distance
    # below four there is either an exact repeat or a complementary unit diagonal.
    return distance >= 4 or (rule == 1 and distance == 0)


class ScoreMenu:
    """Track bitsets of possible path endpoints at each retained length."""

    def __init__(self):
        self.charts = []
        for chart in COMMON:
            points = points_for(chart)
            pools = tuple(int(pool_name(point), 2) for point in points)
            masks = [[], []]
            for label, point in enumerate(points):
                valid = sum(1 << prior for prior, other in enumerate(points)
                            if pools[label] == pools[prior] and distance_squared(point, other) >= 4)
                masks[0].append(valid)
                masks[1].append(valid | (1 << label))
            self.charts.append((pools, masks))

    def scores(self, bodies):
        total = sum(map(len, bodies))
        scores = [[], []]
        for pools, masks in self.charts:
            for rule, predecessors in enumerate(masks):
                kept = 0
                for body in bodies:
                    layers_by_pool = [[0] for _ in range(4)]
                    for label in body:
                        layers = layers_by_pool[pools[label]]
                        possible = predecessors[label]
                        depth = len(layers) - 1
                        while depth and not (layers[depth] & possible):
                            depth -= 1
                        if depth + 1 == len(layers):
                            layers.append(1 << label)
                        else:
                            layers[depth + 1] |= 1 << label
                    kept += sum(len(layers) - 1 for layers in layers_by_pool)
                scores[rule].append(total - kept)
        return scores


def longest_path(stream, points, rule):
    """Stream elements are (original body position, glyph label)."""
    best_by_label = {}
    lengths = []
    previous = []
    for position, label in stream:
        best_length = 0
        best_end = -1
        for earlier_label, earlier in best_by_label.items():
            distance = distance_squared(points[label], points[earlier_label])
            if lengths[earlier] > best_length and legal(distance, rule):
                best_length = lengths[earlier]
                best_end = earlier
        best_by_label[label] = len(lengths)
        lengths.append(best_length + 1)
        previous.append(best_end)

    kept = []
    end = max(range(len(lengths)), key=lengths.__getitem__, default=-1)
    while end != -1:
        kept.append(stream[end][0])
        end = previous[end]
    return kept[::-1]


def violation_summary(violations):
    if not violations:
        return None
    # Rows arrive in natural packet order. Python's min is stable on ties.
    return {
        "first": violations[0],
        "shortest_distance": min(violations, key=lambda row: row[5]),
        "shortest_gap": min(violations, key=lambda row: row[2] - row[1]),
    }


def detailed_chart(bodies, chart):
    points = points_for(chart)
    pools = tuple(pool_name(point) for point in points)
    violations = ([], [])
    per_body = ([], [])
    keep_masks = ([], [])
    comparisons = [0, 0]
    distance_histograms = ({}, {})
    for body_index, body in enumerate(bodies):
        streams = {name: [] for name in POOLS}
        for position, label in enumerate(body):
            stream = streams[pools[label]]
            if stream:
                earlier, previous_label = stream[-1]
                distance = distance_squared(points[previous_label], points[label])
                opposite = parity(points[previous_label]) != parity(points[label])
                for rule in range(1 + opposite):
                    comparisons[rule] += 1
                    histogram = distance_histograms[rule]
                    histogram[distance] = histogram.get(distance, 0) + 1
                    if distance < 4:
                        violations[rule].append(
                            (body_index, earlier, position, previous_label, label, distance)
                        )
            stream.append((position, label))
        for rule in range(2):
            kept = [position for stream in streams.values()
                    for position in longest_path(stream, points, rule)]
            per_body[rule].append(len(body) - len(kept))
            keep_masks[rule].append(format(sum(1 << position for position in kept), "x"))
    return [
        {
            "comparisons": comparisons[rule],
            "distances_squared": distance_histograms[rule],
            "violations": len(violations[rule]),
            "deletions": sum(per_body[rule]),
            "deletions_by_body": per_body[rule],
            "witnesses": violation_summary(violations[rule]),
            "keep_masks_hex": keep_masks[rule],
        }
        for rule in range(2)
    ]


def shuffled_packet(bodies, seed):
    rng = Random(seed)
    shuffled = []
    attempts = []
    for original in bodies:
        trial = list(original)
        for attempt in range(1, 10001):
            rng.shuffle(trial)
            if no_doubles(trial):
                shuffled.append(tuple(trial))
                attempts.append(attempt)
                break
        else:
            raise TimeoutError("Matched shuffle rejection cap")
    return tuple(shuffled), attempts


def violation_counts(bodies, chart):
    points = points_for(chart)
    pools = tuple(pool_name(point) for point in points)
    counts = [0, 0]
    for body in bodies:
        last = {}
        for label in body:
            pool = pools[label]
            if pool in last:
                distance = distance_squared(points[label], points[last[pool]])
                counts[0] += distance < 4
                counts[1] += 0 < distance < 4
            last[pool] = label
    return counts


def plant(rule, seed):
    rng = Random(seed)
    membership = tuple(pool_name(point) for point in GRID)
    valid = tuple(tuple(pool_name(a) != pool_name(b) or legal(distance_squared(a, b), rule)
                        for b in GRID) for a in GRID)
    for attempt in range(1, 33):
        index = rng.randrange(len(COMMON))
        chart = COMMON[index]
        labels = {point: label for label, point in enumerate(points_for(chart))}
        bodies = []
        for length in LENGTHS:
            last = {}
            walk = []
            for _ in range(length):
                choices = [j for j, pool in enumerate(membership)
                           if (not walk or j != walk[-1])
                           and (pool not in last or valid[last[pool]][j])]
                chosen = rng.choice(choices)
                walk.append(chosen)
                last[membership[chosen]] = chosen
            bodies.append(tuple(labels[GRID[vertex]] for vertex in walk))
        support = len({label for body in bodies for label in body})
        counts = violation_counts(bodies, chart)
        require(counts[rule] == 0 and all(map(no_doubles, bodies)), "Plant violated its own law")
        if support >= 82 and (rule == 0 or counts[0] > 0):
            return index, tuple(bodies), attempt, support, counts
    raise TimeoutError("Plant support rejection cap")


def full_grid_witness():
    ordered = []
    for pool in POOLS:
        sides = [[point for point in GRID if parity(point) == bits]
                 for bits in (pool, "".join("0" if bit == "1" else "1" for bit in pool))]
        first, second = next((a, b) for a in sides[0] for b in sides[1]
                             if distance_squared(a, b) >= 4)
        ordered.extend(point for point in sides[0] if point != first)
        ordered.extend((first, second))
        ordered.extend(point for point in sides[1] if point != second)
    return ordered
