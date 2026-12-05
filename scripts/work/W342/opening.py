"""Recompute the no-double forecasts with explicit shared opening trees."""

import hashlib
import json
import random
import time
from functools import lru_cache
from itertools import combinations, product
from math import factorial, fsum, isclose, prod

from dynamics import INVENTORY, PERIOD, clock_updates, collision_table
from followup import CALIBRATION, LENGTHS, SOURCES, payload_doubles
from forecast import RANKS, SEED, masked_table, train_and_sample
from replay import Rotation, panels_from_native
from trial import ALPHABET, NAMES, NOTE, RESULTS, ROOT, dated, pin, read_eye, write_json


HEAD_LENGTH = 23


def opening_layers(rows, width):
    shapes = [(tuple(range(len(rows))),)]
    for cell in range(width):
        branches = []
        for group in shapes[-1]:
            children = {}
            for panel in group:
                children.setdefault(rows[panel][cell], []).append(panel)
            branches.extend(map(tuple, children.values()))
        shapes.append(tuple(branches))
    for depth, groups in enumerate(shapes):
        membership = {panel: idx for idx, group in enumerate(groups) for panel in group}
        assert len(membership) == len(rows)
        assert all(
            (membership[a] == membership[b]) == (rows[a][:depth] == rows[b][:depth])
            for a, b in combinations(membership, 2)
        )
    return tuple(shapes)


def distinct_sum(rows):
    if len(rows) == 1:
        return fsum(rows[0])
    mask_limit = 1 << len(rows)
    weights = [0.0] * mask_limit
    weights[0] = 1.0
    for rank in range(len(rows[0])):
        updated = weights.copy()
        for mask, mass in enumerate(weights):
            for child, row in enumerate(rows):
                flag = 1 << child
                if not mask & flag:
                    updated[mask | flag] += mass * row[rank]
        weights = updated
    return weights[-1]


@lru_cache(maxsize=None)
def set_partitions(size):
    if size == 0:
        return ((),)
    results = []
    for smaller in set_partitions(size - 1):
        results.append(smaller + ((size - 1,),))
        for i, block in enumerate(smaller):
            results.append(smaller[:i] + (block + (size - 1,),) + smaller[i + 1:])
    return tuple(results)


def distinct_sum_inclusion_exclusion(rows):
    parts = set_partitions(len(rows))
    common = {
        block: fsum(prod(rows[child][rank] for child in block) for rank in range(len(rows[0])))
        for part in parts for block in part
    }
    return fsum(
        prod((-1)**(len(block) - 1) * factorial(len(block) - 1) * common[block] for block in part)
        for part in parts
    )


def check_distinct_sum(rows):
    value = distinct_sum(rows)
    assert isclose(value, distinct_sum_inclusion_exclusion(rows), rel_tol=5e-11, abs_tol=1e-14)
    return value


def tail_survival(law, blocked, depth, length):
    result = (1.0,) * len(law)
    for t in range(length - 2, depth - 2, -1):
        result = tuple(
            fsum(weight * result[r] for r, weight in enumerate(row) if r != blocked[t % PERIOD][p])
            for p, row in enumerate(law)
        )
    return result


def shared_probability(law, initial, blocked, lengths, layers):
    width = len(layers) - 1
    size = len(law)
    tails = [tail_survival(law, blocked, width, length) for length in lengths]
    current = {group: tuple(prod(tails[panel][p] for panel in group) for p in range(size))
               for group in layers[width]}
    counts = {"sibling_coefficient_checks": 0}
    for depth in range(width - 1, -1, -1):
        previous = {}
        for group in layers[depth]:
            children = [weights for subgroup, weights in current.items() if subgroup[0] in group]
            assert children
            outcomes = []
            choices = (initial,) if depth == 0 else law
            for prior, distribution in enumerate(choices):
                denied = -1 if depth == 0 else blocked[(depth - 1) % PERIOD][prior]
                weights = tuple(tuple(distribution[r] * row[r] if r != denied else 0.0
                                      for r in range(size)) for row in children)
                numerator = check_distinct_sum(weights)
                denominator = check_distinct_sum((distribution,) * len(children))
                counts["sibling_coefficient_checks"] += 2
                assert 0.0 < denominator and 0.0 <= numerator <= denominator + 1e-14
                outcomes.append(numerator / denominator)
            previous[group] = tuple(outcomes)
        current = previous
    return current[tuple(range(len(lengths)))][0], counts


def tiny_tail(reference, law, ranks, prefix, length):
    survive, total = [], []
    for suffix in product(range(len(ranks)), repeat=length - len(prefix)):
        text = prefix + suffix
        weight = prod(law[p][r] for p, r in zip(text[len(prefix) - 1:], suffix))
        encoded = reference.encode("".join(ALPHABET[ranks[p]] for p in text))[1:]
        total.append(weight)
        if not payload_doubles(encoded):
            survive.append(weight)
    assert isclose(fsum(total), 1.0, rel_tol=0.0, abs_tol=1e-14)
    return fsum(survive)


def check_small(setting, table, collision):
    pair = collision["nonzero_increment_witness"]["pair"]
    ranks = tuple(ALPHABET.index(letter) for letter in pair + next(
        letter for letter in ALPHABET if letter not in pair
    ))
    law = ((0.5, 0.3, 0.2), (0.2, 0.3, 0.5), (0.25, 0.25, 0.5))
    initial = (0.3, 0.3, 0.4)
    reference = Rotation(setting, INVENTORY)
    blocked = masked_table(table, ranks)
    lengths = (6, 5)
    tails = [{
        prefix: tiny_tail(reference, law, ranks, prefix, length)
        for prefix in product(range(3), repeat=2)
    } for length in lengths]
    tiny_results = {}
    for forked in (False, True):
        layers = opening_layers(((0, 0), (0, int(forked))), 2)
        result, _ = shared_probability(law, initial, blocked, lengths, layers)
        if forked:
            literal = fsum(
                initial[a] * law[a][b] * law[a][c] / (1.0 - fsum(x*x for x in law[a]))
                * tails[0][a, b] * tails[1][a, c]
                for a, b, c in product(range(3), repeat=3) if b != c
            )
        else:
            literal = fsum(initial[a] * law[a][b] * tails[0][a, b] * tails[1][a, b]
                           for a, b in product(range(3), repeat=2))
        assert 0.0 < literal < 1.0 and isclose(result, literal, rel_tol=1e-13)
        tiny_results["forked" if forked else "shared"] = literal
    return tiny_results


def main():
    start = dated()
    begin = time.perf_counter()
    protocol = NOTE.read_text().split("### Follow-up 6", 1)[1].split("\n## Results\n", 1)[0].strip()
    primary = json.loads((RESULTS / "receipt.json").read_bytes())
    old_sources = json.loads((RESULTS / "followup.json").read_bytes())["sources"]
    forecast = json.loads((RESULTS / "forecast.json").read_bytes())
    rng = random.Random(SEED)
    sources = {}
    for language, name, header in SOURCES:
        sources[language], info = train_and_sample(name, header, old_sources[language], rng)
        assert info == forecast["sources"][language]

    csv_path = ROOT / "data/derived/trigrams.csv"
    json_path = ROOT / "data/derived/messages.json"
    csv_bytes, json_bytes = csv_path.read_bytes(), json_path.read_bytes()
    assert [pin(csv_path, csv_bytes), pin(json_path, json_bytes)] == primary["inputs"]
    raw = read_eye(csv_bytes)
    panels = panels_from_native(json_bytes, csv_bytes, NAMES)
    payloads = [raw[name][2:] for name in NAMES]
    assert tuple(map(len, payloads)) == LENGTHS
    native_payloads = [tuple(int(digits, 5) for digits in panels[name].digits[2:]) for name in NAMES]
    measured = opening_layers(payloads, HEAD_LENGTH)
    assert measured == opening_layers(native_payloads, HEAD_LENGTH)
    shared = opening_layers([(0,) * HEAD_LENGTH] * len(NAMES), HEAD_LENGTH)
    trees = {"eye_opening_tree": measured, "all_nine_shared_head": shared}
    rows = []
    for setting, independent in zip(CALIBRATION, forecast["menu"]):
        _, shifts = clock_updates(setting)
        table, audit = collision_table(setting, shifts)
        tiny = check_small(setting, table, audit)
        blocked = masked_table(table, RANKS)
        assert (setting.clock, setting.sign) == (independent["clock"], independent["sign"])
        trials = []
        for language, family in sources.items():
            for source, (law, initial, _) in family.items():
                baseline = prod(fsum(a*b for a, b in zip(initial, tail_survival(law, blocked, 1, length)))
                                for length in LENGTHS)
                declared = independent["forecasts"][language][source]["independent_packet_zero_probability"]
                assert isclose(baseline, declared, rel_tol=1e-12)
                for tree, layers in trees.items():
                    conditional, checks = shared_probability(law, initial, blocked, LENGTHS, layers)
                    fold = conditional / baseline
                    trials.append({
                        "language": language, "model": source, "tree": tree,
                        "independent_probability": baseline, "shared_probability": conditional,
                        "fold_change": fold, "factor_two_change": fold >= 2.0 or fold <= 0.5,
                        **checks,
                    })
        rows.append({"clock": setting.clock, "sign": setting.sign, "tiny": tiny, "forecasts": trials})
    write_json(RESULTS / "opening.json", {
        "command": "python3 -B scripts/work/W342/opening.py",
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
        "start_utc": start, "end_utc": dated(), "elapsed_seconds": time.perf_counter() - begin,
        "payload_prefix_length": HEAD_LENGTH, "panel_names": NAMES, "opened_inputs": primary["inputs"],
        "opening_prefix_partitions": measured, "menu": rows,
    })
    print("Replayed both native opening readings and all 48 conditional forecast cells.")


if __name__ == "__main__":
    main()
