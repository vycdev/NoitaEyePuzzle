"""Rebuild physical Eye triangles and verify the W158 score certificates."""

import csv
import json
import resource
import sys
from collections import Counter
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
from random import Random
from time import process_time


PANELS = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
DIGITS = tuple((value // 25, value // 5 % 5, value % 5) for value in range(125))
CHARTS = tuple(permutations(range(-2, 3)))
RULES = ("all_successors", "opposite_parity")
RESULTS = Path("results/work/W158")


def require(ok, context):
    if not ok:
        raise ValueError(context)


def json_read(name):
    return json.loads((RESULTS / name).read_text())


def independent_eyes():
    document = json.loads(Path("data/derived/messages.json").read_text())
    require(set(document["messages"]) == set(PANELS), "JSON panel names differ")
    csv_rows = {name: [] for name in PANELS}
    with Path("data/derived/trigrams.csv").open(newline="") as handle:
        for record in csv.DictReader(handle):
            csv_rows[record["message"]].append(record)

    bodies = []
    for name in PANELS:
        message = document["messages"][name]
        rows = message["rows"]
        require(len(rows) % 2 == 0, "Odd number of physical rows")
        found = []
        for pair in range(len(rows) // 2):
            upper, lower = rows[2 * pair:2 * pair + 2]
            used = set()
            pair_width = (max(len(upper), len(lower)) + 2) // 3
            for order in range(2 * pair_width):
                col = 3 * (order // 2)
                if order % 2:
                    positions = ((1, col + 2), (1, col + 1), (0, col + 2))
                    kind = "down"
                else:
                    positions = ((0, col), (0, col + 1), (1, col))
                    kind = "up"
                valid = [(row, c) for row, c in positions if c < len((upper, lower)[row])]
                if valid:
                    require(len(valid) == 3 and not used.intersection(valid),
                            f"Partial or duplicate triangle in {name}")
                    used.update(valid)
                    coords = [[2 * pair + row, c] for row, c in valid]
                    digits = [rows[row][c] for row, c in coords]
                    value = int("".join(map(str, digits)), base=5)
                    found.append({
                        "index": len(found), "row_pair": pair, "type": kind, "coordinates": coords,
                        "digits": digits, "value": value,
                    })
            require(len(used) == len(upper) + len(lower), f"Unconsumed physical eye in {name}")

        require(found == message["trigrams"], f"Physical row replay differs for {name}")
        csv_expected = [{
            "message": name, "index": str(row["index"]), "row_pair": str(row["row_pair"]),
            "type": row["type"], "digits_base5": "".join(map(str, row["digits"])),
            "value": str(row["value"]),
        } for row in found]
        require(csv_expected == csv_rows[name], f"Physical reconstruction differs from CSV in {name}")
        values = tuple(row["value"] for row in found)
        require(values[1] == 66 and list(values) == message["values"], f"Raw values differ in {name}")
        require(all(a != b for a, b in zip(values[1:], values[2:])), f"Adjacent doubles in {name}")
        bodies.append(values[1:])
    require(tuple(map(len, bodies)) == LENGTHS, "Body lengths differ")
    require(len(set().union(*bodies)) == 83, "Body support differs")
    return tuple(bodies)


def signature(point):
    mask = 0
    for level in point:
        mask = 2 * mask + level % 2
    return mask


def partition(points):
    high_bit = 1 << (len(points[0]) - 1)
    all_bits = 2 * high_bit - 1
    signatures = list(map(signature, points))
    pools = [bits ^ all_bits if bits & high_bit else bits for bits in signatures]
    return signatures, pools


def distance(first, second):
    return sum(pow(abs(b - a), 2) for a, b in zip(first, second))


def decode(mapping):
    return [tuple(mapping[direction] for direction in digits) for digits in DIGITS]


def compatibility(points):
    signs, pools = partition(points)
    table = [
        [(pools[a] == pools[b], signs[a] != signs[b], distance(first, second))
         for b, second in enumerate(points)]
        for a, first in enumerate(points)
    ]
    return pools, table


def grouped(body, pools):
    streams = [[] for _ in range(max(pools) + 1)]
    for i, label in enumerate(body):
        streams[pools[label]].append((i, label))
    return streams


def replay_pairs(body, pools, table):
    checked = (Counter(), Counter())
    failed = ([], [])
    for stream in grouped(body, pools):
        for (start, a), (end, b) in zip(stream, stream[1:]):
            same_pool, opposite, squared = table[a][b]
            require(same_pool, "Replay paired different pools")
            checked[0][squared] += 1
            if opposite:
                checked[1][squared] += 1
            if squared < 4:
                failed[0].append((start, end, a, b, squared))
                if opposite:
                    failed[1].append((start, end, a, b, squared))
    return checked, failed


def reverse_depth(stream, table, rule):
    labels = [value for _, value in stream]
    depths = [1] * len(labels)
    for i in reversed(range(len(labels))):
        relations = table[labels[i]]
        continuations = []
        for j in range(i + 1, len(labels)):
            _, opposite, squared = relations[labels[j]]
            if squared >= 4 or (rule == 1 and not opposite):
                continuations.append(depths[j])
        depths[i] += max(continuations, default=0)
    return max(depths, default=0)


def verify_eye_rows(bodies):
    receipt = json_read("eye_charts.json")
    rows = receipt["chart_rows"]
    require([tuple(row["levels_by_digit"]) for row in rows] == list(CHARTS), "Wrong chart menu")
    witness_count = 0
    scores = ([], [])
    for mapping, row in zip(CHARTS, rows):
        pools, table = compatibility(decode(mapping))
        distances = (Counter(), Counter())
        violations = ([], [])
        per_body = ([], [])
        for body_index, body in enumerate(bodies):
            histogram, failed = replay_pairs(body, pools, table)
            streams = grouped(body, pools)
            for rule, name in enumerate(RULES):
                distances[rule].update(histogram[rule])
                violations[rule].extend((body_index, *v) for v in failed[rule])
                optimum = sum(reverse_depth(stream, table, rule) for stream in streams)
                per_body[rule].append(len(body) - optimum)
                mask = int(row[name]["keep_masks_hex"][body_index], 16)
                require(mask >> len(body) == 0, "Witness mask exceeds body")
                retained = [label for i, label in enumerate(body) if mask & (1 << i)]
                require(len(retained) == optimum, "Wrong witness length")
                require(not replay_pairs(retained, pools, table)[1][rule], "Witness is illegal")
        for rule, name in enumerate(RULES):
            record = row[name]
            scores[rule].append(sum(per_body[rule]))
            require(record["deletions_by_body"] == per_body[rule], "Independent optimum disagrees")
            require(record["deletions"] == scores[rule][-1], "Packet deletion total differs")
            require(record["comparisons"] == sum(distances[rule].values()), "Comparison total differs")
            require({int(d): c for d, c in record["distances_squared"].items()} == distances[rule],
                    "Physical distance counts differ")
            require(record["violations"] == len(violations[rule]), "Violation total differs")
            if not violations[rule]:
                require(record["witnesses"] is None, "Claimed violation in compatible chart")
                continue
            order = lambda event: (event[0], event[2])
            expected = {
                "first": min(violations[rule], key=order),
                "shortest_distance": min(violations[rule], key=lambda v: (v[5], *order(v))),
                "shortest_gap": min(violations[rule], key=lambda v: (v[2] - v[1], *order(v))),
            }
            require(record["witnesses"] == {key: list(v) for key, v in expected.items()},
                    "First or shortest witness differs")
            witness_count += 3
    return scores, witness_count


def verify_plants():
    receipt = json_read("plants.json")
    plants = receipt["plants"]
    require(len(plants) == 16, "Wrong plant menu")
    for rule in range(2):
        for offset in range(8):
            row = plants[8 * rule + offset]
            require(row["seed"] == 15841000 + 1000 * rule + offset and row["rule"] == RULES[rule],
                    "Wrong plant order")
            require(tuple(map(len, row["bodies"])) == LENGTHS, "Wrong plant lengths")
            require(len(set().union(*row["bodies"])) == row["support"] >= 82, "Wrong plant support")
            pools, table = compatibility(decode(CHARTS[row["chart_index"]]))
            counts = [0, 0]
            for body in row["bodies"]:
                require(all(a != b for a, b in zip(body, body[1:])), "Plant has adjacent double")
                _, failures = replay_pairs(body, pools, table)
                for i in range(2):
                    counts[i] += len(failures[i])
            require(counts == row["violation_counts_planted_chart"], "Plant violation counts differ")
            require(counts[rule] == 0 and (rule == 0 or counts[0] > 0),
                    "Plant fails to distinguish its law")

    witness = tuple(map(tuple, receipt["full_grid_witness"]))
    require(len(witness) == 125 and set(witness) == set(product(range(-2, 3), repeat=3)),
            "Full-grid support witness differs")
    for chart in CHARTS:
        points = decode(chart)
        point_to_label = {point: label for label, point in enumerate(points)}
        pulled_back = [point_to_label[point] for point in witness]
        pools, table = compatibility(points)
        require(not any(replay_pairs(pulled_back, pools, table)[1]),
                "Invalid full-grid witness after direction relabelling")


def brute_subsequences(body, pools, table):
    optimum = [0, 0]
    for mask in range(1 << len(body)):
        retained = [label for i, label in enumerate(body) if mask & (1 << i)]
        count = len(retained)
        if count <= min(optimum):
            continue
        lasts = {}
        legal = [True, True]
        for label in retained:
            pool = pools[label]
            if pool in lasts:
                _, opposite, squared = table[lasts[pool]][label]
                if squared < 4:
                    legal[0] = False
                    if opposite:
                        legal[1] = False
            lasts[pool] = label
        for rule in range(2):
            if legal[rule]:
                optimum[rule] = max(optimum[rule], count)
    return optimum


def verify_tiny():
    from scripts.work.W158.pam5 import longest_path

    checked = 0
    for levels in ((-1, 0, 1), (-2, -1, 1)):
        points = list(product(levels, repeat=2))
        padded = [(x, y, 0) for x, y in points]
        pools, table = compatibility(points)
        for width in range(6):
            for body in product(range(len(points)), repeat=width):
                streams = grouped(body, pools)
                expected = brute_subsequences(body, pools, table)
                for rule in range(2):
                    forward = sum(len(longest_path(stream, padded, rule)) for stream in streams)
                    backward = sum(reverse_depth(stream, table, rule) for stream in streams)
                    require(forward == backward == expected[rule], f"Tiny path mismatch: {body}")
                checked += 1
    return checked


class ReverseScoreMenu:
    """Independently rank all feasible path starts, scanning the body backwards."""

    def __init__(self):
        # Reindex glyphs by physical point to build adjacency.
        grid = tuple(product(range(-2, 3), repeat=3))
        physical = {point: i for i, point in enumerate(grid)}
        _, table = compatibility(grid)
        self.can_follow = [
            [tuple((same_pool and (squared >= 4 or (rule == 1 and not opposite)))
                   for same_pool, opposite, squared in entries) for entries in table]
            for rule in range(2)
        ]
        self.mappings = [tuple(physical[point] for point in decode(chart)) for chart in CHARTS]
        _, self.pools = partition(grid)

    def scores(self, packets):
        scores = [[], []]
        for mapping in self.mappings:
            reversed_bodies = [[mapping[label] for label in reversed(body)] for body in packets]
            for rule in range(2):
                kept = 0
                for body in reversed_bodies:
                    ranked_by_pool = [[] for _ in range(4)]
                    for point in body:
                        ranked = ranked_by_pool[self.pools[point]]
                        legal = self.can_follow[rule][point]
                        # Entries are ordered by length, greatest first. An
                        # optimal path may start at any later occurrence with
                        # a compatible point. The improved entry is inserted
                        # just ahead of entries of its length.
                        best = next((depth for depth, later in ranked if legal[later]), 0) + 1
                        position_in_rank = 0
                        while position_in_rank < len(ranked) and ranked[position_in_rank][0] > best:
                            position_in_rank += 1
                        ranked.insert(position_in_rank, (best, point))
                    kept += sum(ranked[0][0] for ranked in ranked_by_pool if ranked)
                scores[rule].append(sum(map(len, packets)) - kept)
        return scores


def check_null_receipts(bodies, eye_scores):
    menu = ReverseScoreMenu()
    records = json_read("histogram_null.json")
    observed = [min(scores) for scores in eye_scores]
    matches = [0, 0]
    for i, record in enumerate(records["nulls"]):
        seed = 15804000 + i
        require(seed == record["seed"], "Wrong null seed")
        rng = Random(seed)
        packets = []
        attempts = []
        for original in bodies:
            permutation = list(original)
            for attempt in range(1, 10001):
                rng.shuffle(permutation)
                if all(a != b for a, b in zip(permutation, permutation[1:])):
                    break
            else:
                raise TimeoutError("Null replay cap")
            require(Counter(permutation) == Counter(original), "Null body histogram differs")
            attempts.append(attempt)
            packets.append(tuple(permutation))
        digest = sha256(bytes(label for body in packets for label in body)).hexdigest()
        require(attempts == record["attempts"] and digest == record["body_labels_sha256"],
                "Null draw differs")
        scores = menu.scores(packets)
        for rule in range(2):
            values = scores[rule]
            low = min(values)
            require(record["menu"][rule] == {
                "minimum_deletions": low, "survivors": values.count(0),
                "minimizing_charts": [i for i, value in enumerate(values) if value == low],
            }, "Independent null chart grade disagrees")
            matches[rule] += low <= observed[rule]
    require(len(records["nulls"]) == 199, "Wrong null count")
    for rule, row in enumerate(records["eye"]):
        require(row["minimum_deletions"] == observed[rule], "Wrong Eye statistic")
        require(row["matched_at_or_below"] == matches[rule], "Wrong empirical tail")
        require(row["lower_tail"] == (1 + matches[rule]) / 200, "Wrong add-one tail")
        require(row["adjusted_lower_tail"] == min(1., (1 + matches[rule]) / 100),
                "Wrong adjusted tail")
    return matches


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (900, 901))
    start = process_time()
    if sys.argv[1:] == ["--tiny"]:
        tiny = verify_tiny()
        (RESULTS / "tiny_replay.json").write_text(json.dumps({
            "exhaustive_tiny_sequences": tiny, "sequence_rule_comparisons": 2 * tiny,
            "cpu_seconds": process_time() - start,
        }) + "\n")
        print(f"Verified both rules on {tiny:,} exhaustive tiny sequences")
        return
    if sys.argv[1:] == ["--plants"]:
        verify_plants()
        print(f"Replayed 16 planted packets and 120 full-grid witnesses in {process_time() - start:.3f}s")
        return
    bodies = independent_eyes()
    if sys.argv[1:] == ["--framing"]:
        print(f"Verified {sum(LENGTHS) + len(PANELS):,} physical triangles and {sum(LENGTHS):,} body cells")
        return
    if sys.argv[1:]:
        raise SystemExit("usage: python3 -B -m scripts.work.W158.replay [--tiny|--plants|--framing]")
    eye_scores, witnesses = verify_eye_rows(bodies)
    print(f"Verified the Eye menu and {witnesses} first/shortest witnesses", flush=True)
    matches = check_null_receipts(bodies, eye_scores)
    result = {
        "eye_chart_rule_pairs": 2 * len(CHARTS), "violation_witnesses": witnesses,
        "retained_body_subsequences": 2 * len(CHARTS) * len(PANELS),
        "planted_packets": 16, "full_grid_charts": 120,
        "null_packets": 199, "null_chart_rule_pairs": 199 * len(CHARTS) * 2,
        "nulls_at_or_below_eye": matches, "cpu_seconds": process_time() - start,
    }
    (RESULTS / "replay.json").write_text(json.dumps(result) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
