"""Paired likelihood misspecification check, with unchanged literal repeats."""

from collections import Counter
import json
from math import exp, log, log1p
from pathlib import Path
import struct
import sys

from equal_replay import LENGTHS, backward, ordinal_repeats, packet
from primary_report import read_table, wilson
from source_replay import BLOCK, MT64, mix, synthesize


def permutation():
    mapping = list(range(256))
    for k in range(21):
        a, b = 12 + k, 53 + k
        mapping[a], mapping[b] = b, a
    return bytes(mapping)


MAPPING = permutation()
CHART_RATES = (0.01, 0.1, 0.055)


def relabel(panels):
    return [panel[:1] + panel[1:].translate(MAPPING) for panel in panels]


def split(data):
    last = 0
    panels = []
    for length in LENGTHS:
        panels.append(data[last:last + length])
        last += length
    assert last == len(data)
    return panels


def class_table():
    out = {}
    for previous in (0, 1):
        for observed in (0, 1):
            pairs = []
            for state in (0, 1):
                lower, upper = (3, 1) if state == 0 else (1, 3)
                norm = (41 - (previous == 0)) * lower + (42 - (previous == 1)) * upper
                pairs.append((lower, upper)[observed] / norm)
            out[previous, observed] = pairs
    return out


TABLE = class_table()


def forward(panels):
    total = [0.0, 0.0, 0.0]
    for panel in panels:
        word = [int(glyph >= 41) for glyph in panel[24:]]
        pair_probabilities = [TABLE[a, b] for a, b in zip(word, word[1:])]
        for k, q in enumerate(CHART_RATES):
            low, high = 0.5, 0.5
            keep = 1 - q
            for fraction0, fraction1 in pair_probabilities:
                low, high = (
                    fraction0 * (keep * low + q * high),
                    fraction1 * (keep * high + q * low),
                )
            total[k] += log(low + high)
    low, high, fixed = total
    return max(low, high) - fixed + log1p(exp(-abs(low - high))) - log(2)


def validate_graph(before, after):
    assert relabel(after) == before
    for old, new in zip(before, after):
        assert old[:25] == new[:25] and old[-1:].translate(MAPPING) == new[-1:]
        actual = Counter(zip(new[1:-1], new[2:]))
        relabelled = Counter((MAPPING[a], MAPPING[b]) for a, b in zip(old[1:-1], old[2:]))
        assert actual == relabelled


def rank_invariance(primary, bulk):
    rows = read_table(primary)
    checked = 0
    with open(bulk, "rb") as stream:
        for i, row in enumerate(rows):
            if int(row["index"]) >= 4:
                continue
            stream.seek(200 * BLOCK * i)
            original = packet(stream)
            score = ordinal_repeats(original)[0]
            assert score == ordinal_repeats(relabel(original))[0] == int(row["repeat"])
            ge = 0
            for _ in range(199):
                reference = packet(stream)
                width = ordinal_repeats(reference)[0]
                assert width == ordinal_repeats(relabel(reference))[0]
                ge += width >= score
                checked += 1
            assert ge == int(row["larger"]) + int(row["ties"])
    return checked


def main():
    primary, bulk, output = sys.argv[1:]
    rankings = {}
    maximum_error = 0
    for arm, phase, size in [(1, 0, 1024), (0, 1, 512), (1, 1, 512)]:
        rows = []
        for index in range(size):
            data, _, _ = synthesize(369120581, arm, phase, index)
            tie_key = int.from_bytes(struct.pack(">IBBH", 369120582, arm, phase, index), "big")
            ties = MT64(mix(tie_key))
            correct = split(data)
            aligned_wrong = relabel(correct)
            validate_graph(correct, aligned_wrong)
            observed = forward(correct)
            swapped = forward(aligned_wrong)
            if index < 16:
                errors = [abs(observed - backward(relabel(aligned_wrong))), abs(swapped - backward(aligned_wrong))]
                maximum_error = max(maximum_error, *errors)
            rows.append(((observed, ties.draw()), (swapped, ties.draw())))
        rankings[arm, phase] = rows
    cut = [sorted(row[j] for row in rankings[1, 0])[973] for j in range(2)]
    result = {}
    for group, name in [(0, "mixture"), (1, "fixed")]:
        result[name] = {}
        for j, chart in enumerate(("correct", "crossed")):
            calls = sum(row[j] > cut[j] for row in rankings[group, 1])
            result[name][chart] = {"calls": calls, "interval": wilson(calls, 512)}
    assert maximum_error <= 1e-10
    assert sum(i != MAPPING[i] for i in range(83)) == 42
    assert rank_invariance(primary, bulk) == 24 * 199
    payload = {
        "results": result,
        "calls_qualify": (result["mixture"]["correct"]["calls"] >= 359
                          and result["mixture"]["crossed"]["calls"] <= 76
                          and all(r["calls"] <= 34 for r in result["fixed"].values())),
        "cutoffs": cut,
        "source_parents": 2048,
        "primary_repeat_references": 24 * 199,
        "maximum_independent_log_likelihood_error": maximum_error,
    }
    Path(output).write_text(json.dumps(payload, indent=2) + "\n")


if __name__ == "__main__":
    main()
