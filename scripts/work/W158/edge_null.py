"""A prefix- and directed-edge-preserving order control for the W158 rules."""

import json
import resource
import sys
from collections import Counter
from hashlib import sha256
from itertools import permutations, product
from random import Random
from time import process_time

from scripts.work.W158.pam5 import OUTPUT, ScoreMenu, read_csv, require, write_json
from scripts.work.W158.screen import score_summary


PREFIX_LENGTH = 25
SEEDS = range(15806000, 15806199)


def edge_counts(body):
    return Counter(zip(body, body[1:]))


def draw_panel(body, rng):
    prefix = body[:PREFIX_LENGTH]
    suffix = body[PREFIX_LENGTH - 1:]
    outgoing = {}
    for a, b in zip(suffix, suffix[1:]):
        outgoing.setdefault(a, []).append(b)

    for attempts in range(1, 10001):
        destinations = {source: list(choices) for source, choices in outgoing.items()}
        for sequence in destinations.values():
            rng.shuffle(sequence)
        path = [suffix[0]]
        while destinations.get(path[-1]):
            path.append(destinations[path[-1]].pop())
        if len(path) == len(suffix):
            return prefix[:-1] + tuple(path), attempts
    raise TimeoutError("Directed-edge draw exhausted its fixed rejection allowance")


def signature(sequence):
    return sequence[0], sequence[-1], tuple(sorted(edge_counts(sequence).items()))


def check_tiny():
    literal = {}
    for length in range(1, 8):
        for sequence in product(range(3), repeat=length):
            if all(a != b for a, b in zip(sequence, sequence[1:])):
                literal.setdefault(signature(sequence), set()).add(sequence)
    successes = 0
    trials = 0
    for (first, last, edges), expected in literal.items():
        neighbors = [[], [], []]
        for (a, b), count in edges:
            neighbors[a].extend([b] * count)
        orderings = [sorted(set(permutations(each))) for each in neighbors]
        observed = Counter()
        for stacks in product(*orderings):
            index = [0, 0, 0]
            trail = [first]
            while index[trail[-1]] < len(stacks[trail[-1]]):
                vertex = trail[-1]
                trail.append(stacks[vertex][index[vertex]])
                index[vertex] += 1
            if index != list(map(len, stacks)):
                continue
            require(trail[-1] == last, "Invalid tiny endpoint")
            observed[tuple(trail)] += 1
            successes += 1
        require(observed == Counter(expected), "Tiny trail support or multiplicity differs")
        trials += 1
    return trials, successes


def verify_match(original, shuffled):
    require(shuffled[:PREFIX_LENGTH] == original[:PREFIX_LENGTH], "Prefix differs")
    require(shuffled[-1] == original[-1], "Final glyph differs")
    require(Counter(shuffled) == Counter(original), "Histogram differs")
    require(edge_counts(shuffled) == edge_counts(original), "Adjacency multiset differs")


def change_counts(bodies, packets):
    return [sum(a != b for a, b in zip(orig, draw)) for orig, draw in zip(bodies, packets)]


def packet_bytes(bodies):
    return bytes(label for body in bodies for label in body)


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (900, 901))
    start = process_time()
    tiny_groups, tiny_strings = check_tiny()
    bodies = read_csv()
    menu = ScoreMenu()
    observed = score_summary(menu.scores(bodies))
    original = json.loads((OUTPUT / "histogram_null.json").read_text())["eye"]
    for row, expected in zip(observed, original):
        require(row["minimum_deletions"] == expected["minimum_deletions"],
                "Base Eye minimum changed")
    nulls = []
    draws_by_panel = [set() for _ in bodies]
    for seed in SEEDS:
        rng = Random(seed)
        draws = [draw_panel(body, rng) for body in bodies]
        packets, attempts = zip(*draws)
        for i, (body, packet) in enumerate(zip(bodies, packets)):
            verify_match(body, packet)
            draws_by_panel[i].add(packet)
        nulls.append({
            "seed": seed, "attempts": attempts, "changes_by_panel": change_counts(bodies, packets),
            "menu": score_summary(menu.scores(packets)),
            "body_labels_sha256": sha256(packet_bytes(packets)).hexdigest(),
        })
        if len(nulls) % 50 == 0:
            print(f"Completed {len(nulls)} edge-matched packets", flush=True)
    for rule, row in enumerate(observed):
        scores = [trial["menu"][rule]["minimum_deletions"] for trial in nulls]
        count = sum(score <= row["minimum_deletions"] for score in scores)
        row.update({
            "matched_at_or_below": count, "lower_tail": (1 + count) / 200,
            "adjusted_lower_tail": min(1., (1 + count) / 100),
            "null_minimum": min(scores), "null_maximum": max(scores),
        })
    receipt = {
        "prefix_length": PREFIX_LENGTH, "tiny_trail_groups": tiny_groups,
        "tiny_accepted_strings": tiny_strings, "eye": observed, "nulls": nulls,
        "distinct_suffixes_by_panel": list(map(len, draws_by_panel)),
        "cpu_seconds": process_time() - start,
    }
    write_json("edge_null.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "nulls"}))


if __name__ == "__main__":
    if sys.argv[1:]:
        raise SystemExit("usage: python3 -B -m scripts.work.W158.edge_null")
    main()
