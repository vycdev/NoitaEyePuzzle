"""Score the four frozen W051 passage arrows and replay their certificates."""

import argparse
from collections import Counter
import csv
import hashlib
import io
from itertools import combinations
import json
from math import comb
from pathlib import Path
import random
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

from affine_action_probe import partial_maps
from corpus import NAMES
from projective_coordinate_probe import apply, canonical, compose, three_point_action

Q = 83
SEEDS = {"order7": 51007, "plants": 51083, "nulls": 51199}
NULL_PACKETS = 199
# ID, source body and start, destination body and start, length, distinct pairs.
PASSAGES = (
    ("P01", ("east1", 52), ("east2", 64), 25, 22),
    ("P03", ("west1", 28), ("east2", 33), 28, 21),
    ("P09", ("east4", 67), ("west4", 70), 34, 27),
    ("P18", ("west4", 33), ("east5", 32), 33, 27),
)


def finite_matches(matrix, pairs, q):
    # apply returns q at infinity; a finite target cannot match it.
    return [i for i, (x, y) in enumerate(pairs) if apply(matrix, x, q) == y]


def score_triples(pairs, q):
    assert len({x for x, _ in pairs}) == len({y for _, y in pairs}) == len(pairs) >= 3
    coordinates = range(q)
    maps = {three_point_action(triple, coordinates, q) for triple in combinations(pairs, 3)}
    scores = {matrix: len(finite_matches(matrix, pairs, q)) for matrix in maps}
    histogram = Counter(scores.values())
    assert min(histogram) >= 3
    assert sum(comb(k, 3) * n for k, n in histogram.items()) == comb(len(pairs), 3)
    best = max(histogram)
    return best, sorted(matrix for matrix in maps if scores[matrix] == best), histogram


def all_projective_matrices(q):
    # Normalize affine maps to d=1 and write the others as v+u/(x-p), u != 0.
    for slope in range(1, q):
        for intercept in range(q):
            yield slope, intercept, 0, 1
    for pole in range(q):
        for offset in range(q):
            for scale in range(1, q):
                yield offset, (scale - offset * pole) % q, 1, -pole % q


def score_exhaustive(pairs, q):
    best = 0
    winners = []
    pairs_with_products = [(x, y, x * y) for x, y in pairs]
    for count, matrix in enumerate(all_projective_matrices(q), 1):
        a, b, c, d = matrix
        # A nonsingular matrix cannot send (x,1) to (0,0), so a pole
        # automatically fails this homogeneous coincidence check.
        score = sum((a * x + b - c * xy - d * y) % q == 0 for x, y, xy in pairs_with_products)
        if score > best:
            best, winners = score, []
        if score == best:
            winners.append(canonical(matrix, q))
    assert count == q * (q * q - 1)
    assert len(set(winners)) == len(winners)
    return best, sorted(winners), count


def replay_witness(matrix, pairs, q, best):
    a, b, c, d = matrix
    assert (a * d - b * c) % q
    matches = []
    poles = []
    for index, (x, y) in enumerate(pairs):
        image_x = (a * x + b) % q
        image_w = (c * x + d) % q
        if image_w == 0:
            assert image_x != 0
            poles.append(index)
        elif (image_x - y * image_w) % q == 0:
            matches.append(index)
    assert len(matches) == best and matches == finite_matches(matrix, pairs, q)
    assert len(poles) <= 1
    return [*matrix, matches, next(iter(poles), None)]


def order7_controls():
    q = 7
    rng = random.Random(SEEDS["order7"])
    sizes = Counter()
    for size in range(4, q + 1):
        for _ in range(16):
            pairs = list(zip(sorted(rng.sample(range(q), size)), rng.sample(range(q), size)))
            assert score_triples(pairs, q)[:2] == score_exhaustive(pairs, q)[:2]
            sizes[size] += 1

    examples = {
        "affine": ([(x, (2 * x + 3) % q) for x in range(q)], q),
        "one_inversion": ([(x, pow(x, q - 2, q)) for x in range(q)], q - 1),
        "two_inversions": ([(x, pow((pow(x, q - 2, q) + 1) % q, q - 2, q))
                           for x in range(q)], q - 2),
    }
    for pairs, expected in examples.values():
        best, winners, _ = score_triples(pairs, q)
        oracle_best, oracle_winners, oracle_count = score_exhaustive(pairs, q)
        assert best == expected and (best, winners) == (oracle_best, oracle_winners)
        for matrix in winners:
            replay_witness(matrix, pairs, q, best)
    return {"exhaustive_maps": oracle_count, "random_by_support": sizes,
            "example_scores": {name: expected for name, (_, expected) in examples.items()}}


def rank_two_controls():
    rng = random.Random(SEEDS["plants"])
    inversion = (0, 1, 1, 0)
    records = []
    for arrow_id, _, _, _, size in PASSAGES:
        for _ in range(8):
            a, b = rng.randrange(1, Q), rng.randrange(Q)
            c, d = rng.randrange(1, Q), rng.randrange(1, Q)
            e, f = rng.randrange(1, Q), rng.randrange(Q)
            finite = []
            for x in range(Q):
                mid = (c * pow((a * x + b) % Q, Q - 2, Q) + d) % Q
                finite.append((e * pow(mid, Q - 2, Q) + f) % Q)
            assert len(set(finite)) == Q

            matrix = (a, b, 0, 1)
            for outer in (inversion, (c, d, 0, 1), inversion, (e, f, 0, 1)):
                matrix = compose(outer, matrix, Q)
            exceptions = [x for x in range(Q) if apply(matrix, x, Q) != finite[x]]
            expected_exceptions = {
                (-b * pow(a, -1, Q)) % Q,
                ((-c * pow(d, -1, Q) - b) * pow(a, -1, Q)) % Q,
            }
            assert len(expected_exceptions) == 2 and set(exceptions) == expected_exceptions
            ordinary = [x for x in range(Q) if x not in expected_exceptions]
            inputs = sorted(exceptions + rng.sample(ordinary, size - 2))
            pairs = [(x, finite[x]) for x in inputs]
            best, winners, _ = score_triples(pairs, Q)
            assert best == size - 2 and winners == [matrix]
            replay_witness(matrix, pairs, Q, best)
            records.append({"support_of": arrow_id, "affines": [[a, b], [c, d], [e, f]],
                            "exceptions": exceptions, "support": inputs, "best": best})
    return records


def load_eye_arrows():
    csv_bytes = (ROOT / "data/derived/trigrams.csv").read_bytes()
    rows = csv.DictReader(io.StringIO(csv_bytes.decode("utf-8"), newline=""))
    messages = {}
    for row in rows:
        values = messages.setdefault(row["message"], [])
        assert int(row["index"]) == len(values)
        values.append(int(row["value"]))
    assert list(messages) == NAMES
    chart = sorted({value for values in messages.values() for value in values})
    assert len(chart) == Q
    ranks = {value: index for index, value in enumerate(chart)}
    bodies = {name: [ranks[value] for value in values[1:]] for name, values in messages.items()}
    specs = [{"reference": left, "other": right, "length": length}
             for _, left, right, length, _ in PASSAGES]
    for spec in specs:
        for side in ("reference", "other"):
            name, start = spec[side]
            assert 0 <= start <= start + spec["length"] <= len(bodies[name])
    arrows = {}
    mappings = partial_maps(bodies, specs)
    assert len(mappings) == len(PASSAGES)
    for (arrow_id, _, _, _, size), row in zip(PASSAGES, mappings):
        pairs = sorted(row["mapping"].items())
        assert len(pairs) == size
        arrows[arrow_id] = pairs
    return hashlib.sha256(csv_bytes).hexdigest(), chart, arrows


def eye_results(arrows):
    records = {}
    for arrow_id, pairs in arrows.items():
        best, winners, histogram = score_triples(pairs, Q)
        oracle_best, oracle_winners, oracle_count = score_exhaustive(pairs, Q)
        assert (best, winners) == (oracle_best, oracle_winners)
        deficit = len(pairs) - best
        records[arrow_id] = {
            "pairs": pairs, "triples": comb(len(pairs), 3), "best": best,
            "deficit": deficit, "passes_bound": deficit <= 2,
            "histogram_of_triple_maps_by_agreement": histogram,
            "maximizers": [replay_witness(matrix, pairs, Q, best) for matrix in winners],
        }
    return oracle_count, records


def matched_nulls(arrows, observed):
    rng = random.Random(SEEDS["nulls"])
    scores = {arrow_id: [] for arrow_id in arrows}
    for _ in range(NULL_PACKETS):
        for arrow_id, pairs in arrows.items():
            targets = rng.sample(range(Q), len(pairs))
            random_pairs = [(x, y) for (x, _), y in zip(pairs, targets)]
            best, _, _ = score_triples(random_pairs, Q)
            scores[arrow_id].append(best)

    results = {}
    for arrow_id, best_scores in scores.items():
        record = observed[arrow_id]
        upper = 1 + sum(score >= record["best"] for score in best_scores)
        results[arrow_id] = {
            "max_scores_in_packet_order": best_scores, "histogram": Counter(best_scores),
            "passing_bound": sum(len(record["pairs"]) - score <= 2 for score in best_scores),
            "inclusive_upper_tail_numerator": upper,
            "bonferroni_numerator": min(NULL_PACKETS + 1, len(arrows) * upper),
            "tail_denominator": NULL_PACKETS + 1,
        }
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True, help="Use date -u to supply the time.")
    parser.add_argument("--output", type=Path, default=ROOT / "results/work/W051/receipt.json")
    args = parser.parse_args()
    start = perf_counter()
    order7 = order7_controls()
    plants = rank_two_controls()
    controls_done = perf_counter()
    print("Passed all F7 cases and all 32 F83 plants", flush=True)

    csv_sha256, chart, arrows = load_eye_arrows()
    exhaustive_maps, observed = eye_results(arrows)
    eye_done = perf_counter()
    print("All four Eye scores and complete tie sets independently replayed", flush=True)

    nulls = matched_nulls(arrows, observed)
    nulls_done = perf_counter()
    receipt = {
        "started_utc": args.started_utc, "python": sys.version.split()[0],
        "seconds": {"synthetic": round(controls_done - start, 3),
                    "eye": round(eye_done - controls_done, 3),
                    "nulls": round(nulls_done - eye_done, 3), "total": round(nulls_done - start, 3)},
        "csv_sha256": csv_sha256, "chart_values_by_rank": chart, "passages": PASSAGES, "seeds": SEEDS,
        "order7": order7, "plants": plants, "eye_exhaustive_maps_per_arrow": exhaustive_maps,
        "witness_fields": ["a", "b", "c", "d", "matching_pair_indices", "pole_pair_index"],
        "eye": observed, "nulls": nulls,
    }
    args.output.parent.mkdir(exist_ok=True, parents=True)
    args.output.write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
