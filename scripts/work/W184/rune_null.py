"""Exact sign randomization that keeps each rune's matched pairs together."""

from bisect import bisect_left, bisect_right
from collections import defaultdict
from fractions import Fraction
from itertools import product
from math import lcm

from common import RESULTS, TRAIN, answer_path, native, read, rng, utc, w150, write

METRICS = ("full_cut", "first12")


def signed_sums(weights):
    states = [0]
    for weight in weights:
        states = [n + sign * weight for n in states for sign in (-1, 1)]
    return states


def exact_tail(values):
    scale = lcm(*(x.denominator for x in values))
    values = [int(x * scale) for x in values]
    halfway = len(values) // 2
    own = abs(sum(values))
    if own == 0:
        return Fraction(1)
    left = signed_sums(values[:halfway])
    right = sorted(signed_sums(values[halfway:]))
    count = sum(bisect_right(right, -own - n) + len(right) - bisect_left(right, own - n) for n in left)
    return Fraction(count, len(left) * len(right))


def holm(tests):
    maximum = Fraction(0)
    results = {}
    for rank, (name, p) in enumerate(sorted(tests.items(), key=lambda entry: (entry[1], entry[0]))):
        maximum = max(maximum, min(Fraction(1), (len(tests) - rank) * p))
        results[name] = dict(p_holm=float(maximum), p_holm_exact=str(maximum))
    return results


def block_groups(edition):
    primary = read(RESULTS / f"primary_{edition}.json")
    key = {record["case"]: record for record in read(answer_path(edition)) if record["arm"] == "variable"}
    geometry = defaultdict(list)
    for packet in primary["rows"]:
        if packet["arm"] != "variable":
            continue
        windows = key[packet["case"]]["windows"]
        for i, pair in enumerate(packet["contrasts"]):
            formula, ordinary = [item["location"][0] for item in windows[TRAIN + 2 * i:TRAIN + 2 * i + 2]]
            assert (formula == ordinary) == pair["same_rune"]
            x, y = pair["letter_counts"]
            a, b = pair["prefix_glyph_counts"]
            geometry["primary"].append((pair["head"], formula, ordinary, (Fraction(20, y) - Fraction(20, x),
                                                                           Fraction(b - a, 12))))
    cross = read(RESULTS / f"crossfit_{edition}.json")
    for fold in cross["folds"]:
        for row in fold["rows"]:
            formula = row["locations"][0][0]
            sx, gx = row["measures"][0]
            for i, kind in enumerate(("once", "unseen"), 1):
                ordinary = row["locations"][i][0]
                assert (formula == ordinary) == row["same_rune"][i - 1]
                sy, gy = row["measures"][i]
                geometry[kind].append((row["head"], formula, ordinary,
                                       (Fraction(20, sy) - Fraction(20, sx), Fraction(gy - gx, 12))))
    return geometry


def summarize_groups(pairs, metric):
    votes = defaultdict(list)
    for head, formula, ordinary, outcomes in pairs:
        if formula == ordinary:
            votes[head].append((formula, outcomes[metric]))
    assert all(len(head) == 1 for head in votes.values()), "Registered heads must be distinct within test"
    blocks = defaultdict(Fraction)
    for [(rune, score)] in votes.values():
        blocks[rune] += score
    tails = exact_tail(list(blocks.values()))
    return dict(p=float(tails), p_exact=str(tails), included=len(votes), excluded=len(pairs) - len(votes),
                runes=len(blocks), positive=sum(x > 0 for x in blocks.values()),
                negative=sum(x < 0 for x in blocks.values()), zero=sum(x == 0 for x in blocks.values()),
                observed_mean=float(sum(blocks.values()) / len(votes)),
                weights={rune: str(diff) for rune, diff in sorted(blocks.items())})


def run():
    began = native.cpu()
    generator = rng("EN", 0, "tiny", cohort="rune-null")
    for size in range(1, 10):
        for _ in range(19):
            values = [Fraction(generator.randrange(-10, 11), generator.randrange(1, 11)) for _ in range(size)]
            reference = abs(sum(values))
            literal = sum(abs(sum(sign * score for sign, score in zip(signs, values))) >= reference
                          for signs in product((-1, 1), repeat=size))
            assert exact_tail(values) == Fraction(literal, 2 ** size)
    outputs = {}
    for edition in w150.ALPHABET:
        for name, pairs in block_groups(edition).items():
            for i, metric in enumerate(METRICS):
                outputs[f"{edition}:{name}:{metric}"] = summarize_groups(pairs, i)
    assert len(outputs) == 12
    adjusted = holm({name: Fraction(row["p_exact"]) for name, row in outputs.items()})
    for name in outputs:
        outputs[name].update(adjusted[name])
    write(RESULTS / "rune_null.json", dict(tiny=171, time=utc(), menu=outputs, cpu=native.cpu() - began))


if __name__ == "__main__":
    run()
