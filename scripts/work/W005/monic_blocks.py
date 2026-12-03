"""Screen the four fixed W005 arrows for the monic-binomial product invariant."""

import hashlib
import json
import math
import random
import sys
import time
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles


FIELD = range(83)
SQUARES = {x * x % 83 for x in range(1, 83)}
KINDS = ("fixed_zero", "zero_mismatch", "preserve", "swap")
SEED = 20261203005
PRODUCT_LENGTHS = (2, 2, 3, 3, 4, 4, 5, 5)
REPLICATES = 199
PASSAGES = (
    (8, "east4", 71, 97, "west4", 74, 100),
    (10, "east4", 60, 85, "east5", 61, 86),
    (14, "west4", 71, 96, "east5", 69, 94),
    (17, "west4", 37, 62, "east5", 36, 61),
)


def pair_kind(x, y):
    if x == 0 or y == 0:
        return "fixed_zero" if x == y else "zero_mismatch"
    return "preserve" if (x in SQUARES) == (y in SQUARES) else "swap"


def euler_sign(x):
    value = pow(x, 41, 83)
    return -1 if value == 82 else value


def assess(pairs):
    counts = dict.fromkeys(KINDS, 0)
    for pair in pairs:
        counts[pair_kind(*pair)] += 1
    modes = [
        mode for mode, opposite in (("preserve", "swap"), ("swap", "preserve"))
        if counts["zero_mismatch"] + counts[opposite] == 0
    ]
    replay = [
        mode for mode, sign in (("preserve", 1), ("swap", -1))
        if all(euler_sign(y) == sign * euler_sign(x) for x, y in pairs)
    ]
    assert modes == replay, (counts, modes, replay)
    return {"counts": counts, "modes": modes, "pass": bool(modes)}


def census():
    keys, images, modes = [], [], Counter()
    assert len(SQUARES) == 41
    for n in range(1, 41):
        powers = [pow(x, n, 83) for x in FIELD]
        for a in FIELD:
            image = tuple(xn * (pow(x, 41, 83) + a) % 83 for x, xn in enumerate(powers))
            admit = len(set(image)) == 83
            plus, minus = euler_sign((a + 1) % 83), euler_sign((a - 1) % 83)
            assert admit == (plus * minus == (-1) ** (n + 1)), (n, a)
            if admit:
                status = assess(list(enumerate(image)))
                expected = "preserve" if plus == 1 else "swap"
                assert status["modes"] == [expected], (n, a)
                keys.append((n, a))
                images.append(image)
                modes[expected] += 1
    per_n = Counter(n for n, _ in keys)
    assert per_n == {n: 41 - n % 2 for n in range(1, 41)}, per_n
    assert len(keys) == len(set(images)) == 1620
    zero_coefficients = sum(a == 0 for _, a in keys)
    assert zero_coefficients == 20
    fixed_points = sum(x == y for x, y in enumerate(images[keys.index((1, 2))]))
    assert fixed_points == 42
    return keys, images, {
        "candidate_count": 40 * len(FIELD),
        "retained_count": len(images),
        "nonzero_coefficient_count": len(images) - zero_coefficients,
        "zero_coefficient_count": zero_coefficients,
        "retained_per_n": per_n,
        "retained_modes": modes,
        "fixed_points_n1_a2": fixed_points,
    }


def make_plants(rng, keys, images, single_moves):
    plants = []
    for length in PRODUCT_LENGTHS:
        indices = [rng.randrange(len(images)) for _ in range(length)]
        image = tuple(FIELD)
        expected_sign = 1
        for index in indices:
            factor = images[index]
            image = tuple(factor[y] for y in image)
            expected_sign *= euler_sign(factor[1])
        assert set(image) == set(FIELD)
        status = assess(list(enumerate(image)))
        assert status["modes"] == ["preserve" if expected_sign == 1 else "swap"]
        plants.append({
            "factors": [keys[index] for index in indices],
            "image": image,
            "block_test": status,
            "single_move": image in single_moves,
        })
    return plants


def load_bodies():
    path = ROOT / "data" / "derived" / "messages.json"
    raw = path.read_bytes()
    messages = json.loads(raw)["messages"]
    bodies = {}
    for name in NAMES:
        message = messages[name]
        # Replay the physical triangles separately from the stored numeric values.
        assert [row["value"] for row in triangles(message["rows"])] == message["values"]
        bodies[name] = message["values"][1:]
        assert bodies[name][0] == 66
    lengths = [len(body) for body in bodies.values()]
    assert lengths == [98, 102, 117, 101, 136, 123, 118, 119, 113]
    chart = sorted({value for body in bodies.values() for value in body})
    assert len(chart) == len(FIELD)
    ranks = {value: rank for rank, value in enumerate(chart)}
    return bodies, ranks, {
        "path": str(path.relative_to(ROOT)),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "body_lengths": dict(zip(NAMES, lengths)),
        "chart_in_rank_order": chart,
    }


def eye_arrow(spec, bodies, ranks):
    passage, source, start, stop, target, target_start, target_stop = spec
    left = bodies[source][start:stop]
    right = bodies[target][target_start:target_stop]
    assert len(left) == len(right) == stop - start == target_stop - target_start
    aligned = [(ranks[x], ranks[y]) for x, y in zip(left, right)]
    assert len(set(aligned)) == len(set(left)) == len(set(right)), passage
    unique = {}
    for offset, (x, y) in enumerate(aligned):
        unique.setdefault(x, (y, offset))
    pairs = [(x, y) for x, (y, _) in unique.items()]
    first = {}
    for x, (y, offset) in unique.items():
        kind = pair_kind(x, y)
        first.setdefault(kind, {
            "body_cells": [start + offset, target_start + offset],
            "canonical_values": [left[offset], right[offset]],
            "field_ranks": [x, y],
            "quadratic_signs": [euler_sign(x), euler_sign(y)],
        })
    return {
        "passage": passage,
        "source": [source, start, stop],
        "target": [target, target_start, target_stop],
        "aligned_positions": len(aligned),
        "distinct_pairs": pairs,
        "block_test": assess(pairs),
        "first_by_kind": first,
    }


def exact_null_probability(support):
    squares = sum(x in SQUARES for x in support)
    nonsquares = len(support) - squares - (0 in support)
    orientations = 2 if squares + nonsquares else 1
    return Fraction(
        orientations * math.perm(41, squares) * math.perm(41, nonsquares),
        math.perm(83, len(support)),
    )


def run_nulls(rng, supports, single_moves):
    pass_vectors = []
    single_move_count = 0
    for _ in range(REPLICATES):
        passes = []
        for support in supports:
            image = tuple(rng.sample(FIELD, len(FIELD)))
            single_move_count += image in single_moves
            status = assess([(x, image[x]) for x in support])
            passes.append(status["pass"])
        pass_vectors.append(passes)
    return {
        "replicates": REPLICATES,
        "full_draws": REPLICATES * len(supports),
        "full_single_move_count": single_move_count,
        "passes_by_passage": [sum(column) for column in zip(*pass_vectors)],
        "conjunction_passes": sum(all(row) for row in pass_vectors),
        "pass_vectors": pass_vectors,
    }


def main():
    started = time.perf_counter()
    rng = random.Random(SEED)
    keys, images, census_result = census()
    single_moves = set(images)
    plants = make_plants(rng, keys, images, single_moves)

    bodies, ranks, input_record = load_bodies()
    arrows = [eye_arrow(spec, bodies, ranks) for spec in PASSAGES]
    supports = [sorted(x for x, _ in arrow["distinct_pairs"]) for arrow in arrows]
    for plant in plants:
        restrictions = [
            assess([(x, plant["image"][x]) for x in support]) for support in supports
        ]
        assert all(status["pass"] for status in restrictions)
        plant["restrictions"] = restrictions

    nulls = run_nulls(rng, supports, single_moves)
    for arrow, support, passes in zip(arrows, supports, nulls["passes_by_passage"]):
        arrow["null_pass_count"] = passes
        arrow["null_exact_probability"] = float(exact_null_probability(support))
    joint = all(arrow["block_test"]["pass"] for arrow in arrows)
    joint_exact = math.prod(exact_null_probability(support) for support in supports)
    p = (1 + nulls["conjunction_passes"]) / (1 + REPLICATES) if joint else 1.0
    verdict = "NOTHING"
    if joint:
        verdict = "SIGNAL" if p <= 0.05 else "UNCLEAR"

    receipt = {
        "work": "W005",
        "python": sys.version.split()[0],
        "seed": SEED,
        "input": input_record,
        "census": census_result,
        "plants": plants,
        "eye_arrows": arrows,
        "nulls": nulls,
        "eye_conjunction": joint,
        "null_exact_conjunction_probability": float(joint_exact),
        "joint_upper_tail": p,
        "verdict": verdict,
        "elapsed_seconds": time.perf_counter() - started,
    }
    out = ROOT / "results" / "work" / "W005" / "monic_blocks.json"
    out.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in ("verdict", "eye_conjunction", "elapsed_seconds")}))


if __name__ == "__main__":
    main()
