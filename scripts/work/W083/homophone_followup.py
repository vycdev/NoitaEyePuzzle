"""Check the one-way equality implication without fitting or completing a decoder."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, groupby, permutations, product, zip_longest
import json
from random import Random
from time import perf_counter

from closing_control import shuffle_shape
from screen import (
    ARMS, HEADS, LENGTHS, NULLS, RESULTS, SHORT_NAMES, STARTS,
    csv_messages, fields, random_body, scan as scan_injective,
)

SEED = 836083
CASES = 16


def erase_cost(literal, glyphs):
    assert len(literal) == len(glyphs)
    by_glyph = defaultdict(Counter)
    for letter, glyph in zip(literal, glyphs):
        by_glyph[glyph][letter] += 1
    return sum(sum(counts.values()) - max(counts.values()) for counts in by_glyph.values())


def certificate(literal, glyphs):
    pairs = sorted(zip(glyphs, literal))
    erasures = 0
    for _, glyph_cells in groupby(pairs, key=lambda pair: pair[0]):
        classes = [tuple(rows) for _, rows in groupby(glyph_cells, key=lambda pair: pair[1])]
        # Each layer has the same glyph and distinct letters. At most one cell
        # can survive per layer, and the layers cover disjoint occurrences.
        erasures += sum(
            sum(cell is not None for cell in layer) - 1 for layer in zip_longest(*classes)
        )
    return erasures


def zero_conflicts(literal, glyphs):
    return not any(
        glyphs[i] == glyphs[j] and literal[i] != literal[j]
        for i, j in combinations(range(len(literal)), 2)
    )


def verify_tiny():
    checked = 0
    for n in range(5):
        seqs = tuple(product(range(2), repeat=n))
        erasures = tuple(keep for k in range(n, -1, -1) for keep in combinations(range(n), k))
        for literal, glyphs in product(seqs, repeat=2):
            retained = next(
                keep
                for keep in erasures
                if zero_conflicts(tuple(literal[i] for i in keep), tuple(glyphs[i] for i in keep))
            )
            assert n - len(retained) == erase_cost(literal, glyphs) == certificate(literal, glyphs)
            checked += 1
    return checked


def grade(head, tail):
    literal = "".join(text for text, _ in head + tail)
    glyphs = sum((values for _, values in head + tail), ())
    joint = erase_cost(literal, glyphs)
    assert joint == certificate(literal, glyphs)
    assert (joint == 0) == zero_conflicts(literal, glyphs)
    separate = sum(erase_cost(h + t, a + b) for (h, a), (t, b) in zip(head, tail))
    assert separate == sum(certificate(h + t, a + b) for (h, a), (t, b) in zip(head, tail))
    known = set(head[0][1] + head[1][1])
    predicted = tuple(sum(glyph in known for glyph in values) for _, values in tail)
    return joint, separate, predicted


def scan(packet):
    return {
        arm: {
            (start, i, j): grade(*fields(packet, start, i, j, tails))
            for start in STARTS
            for i, j in permutations(range(len(packet)), 2)
        }
        for arm, tails in ARMS.items()
    }


def count_supported(rows):
    return sum(joint == 0 and min(predicted) >= 5 for joint, _, predicted in rows.values())


def plant(seed, start, i, j, tails):
    rng = Random(seed)
    alphabet = range(83)
    shuffled = rng.sample(alphabet, len(alphabet))
    aliases = {
        letter: shuffled[3 * k : 3 * k + 3] for k, letter in enumerate(" ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    }
    heads = tuple(tuple(rng.choice(aliases[c]) for c in text) for text in HEADS)
    known = set(heads[0] + heads[1])
    endings = []
    for text in tails:
        tail = []
        for c in text:
            seen = [glyph for glyph in aliases[c] if glyph in known]
            menu = seen if seen and rng.random() < 0.75 else aliases[c]
            tail.append(rng.choice(menu))
        endings.append(tail)
    packet = []
    for k, length in enumerate(LENGTHS):
        fixed = {}
        if k in (i, j):
            form = (i, j).index(k)
            fixed.update(enumerate(heads[form], start))
            fixed.update(enumerate(endings[form], length - len(endings[form])))
        packet.append(random_body(rng, length, fixed, alphabet))
    return packet, {glyph: letter for letter, uses in aliases.items() for glyph in uses}


def calibration():
    output = []
    for k in range(CASES):
        seed = 836100 + k
        placement = (2 * ((k // 2) % 2), k % 9, (k + 1 + k % 7) % 9)
        arm = "matched" if k % 2 == 0 else "crossed"
        packet, oracle = plant(seed, *placement, ARMS[arm])
        head, tail = fields(packet, *placement, ARMS[arm])
        assert all("".join(oracle[glyph] for glyph in values) == text for text, values in head + tail)
        joint, separate, predicted = scan(packet)[arm][placement]
        competing_stage, _, _ = scan_injective(packet)[arm][placement]
        assert joint == 0 and separate == 0
        output.append(
            {
                "seed": seed,
                "arm": arm,
                "placement": [placement[0], SHORT_NAMES[placement[1]], SHORT_NAMES[placement[2]]],
                "closing_prediction_counts": predicted,
                "injective_stage": competing_stage,
            }
        )
    return output


def summary(placements):
    output = {}
    for start in STARTS:
        rows = [result for key, result in placements.items() if key[0] == start]
        output[str(start)] = {
            "tested": len(rows),
            "joint_minimum_erasures": min(row[0] for row in rows),
            "per_body_minimum_erasures": min(row[1] for row in rows),
            "joint_zero": sum(row[0] == 0 for row in rows),
            "per_body_zero": sum(row[1] == 0 for row in rows),
            "joint_zero_plus_five": sum(row[0] == 0 and min(row[2]) >= 5 for row in rows),
            "joint_erasure_histogram": dict(sorted(Counter(row[0] for row in rows).items())),
        }
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="Run time recorded by date -u")
    args = parser.parse_args()
    clock = perf_counter()
    tiny = verify_tiny()
    plants = calibration()
    supported_plants = sum(min(case["closing_prediction_counts"]) >= 5 for case in plants)
    rejected_injective = sum(case["injective_stage"] != "witness" for case in plants)
    assert supported_plants >= 14 and rejected_injective >= 14
    packet = tuple(body[1:] for body in csv_messages())
    assert tuple(map(len, packet)) == LENGTHS
    observed = scan(packet)
    observed_counts = [count_supported(rows) for rows in observed.values()]
    rng = Random(SEED)
    null_arm_counts = []
    for _ in range(NULLS):
        permuted = tuple(shuffle_shape(body, rng) for body in packet)
        null_arm_counts.append(tuple(count_supported(rows) for rows in scan(permuted).values()))
    exceedances = sum(max(counts) >= observed_counts[0] for counts in null_arm_counts)
    result = {
        "run_started_utc": args.utc,
        "tiny_erasure_checks": tiny,
        "plants": plants,
        "plants_with_five_predictions": supported_plants,
        "plants_rejected_injective": rejected_injective,
        "eye_by_arm_and_start": {arm: summary(rows) for arm, rows in observed.items()},
        "null_seed": SEED,
        "null_count": NULLS,
        "null_arm_count_frequency": {str(key): value for key, value in Counter(null_arm_counts).items()},
        "inclusive_tail": (1 + exceedances) / (1 + NULLS),
        "relaxed_menu_placements_replayed": (1 + CASES + NULLS) * 2 * 144,
        "elapsed_seconds": perf_counter() - clock,
    }
    (RESULTS / "homophones.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "plants"}, indent=2))


if __name__ == "__main__":
    main()
