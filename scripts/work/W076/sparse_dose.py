"""Measure commutator detection for sparse departures from an affine law."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from random import Random
from time import perf_counter

from qualify import ORDER, OUT, chart_table, check_latin, columns_from_rows, make_tables, multiplier_pool
from replay import EXCLUDED, rebuild, square_class
from six_cell import chart_draws, packet_report
from six_cell_replay import encode_bits, evaluate_disclosures


SEED = 20261203476
DOSES = (16, 20, 24, 28, 32, 40, 48)
ARMS = ("sparse", "affine", "quadratic")


def load_templates():
    sparse = json.loads((OUT / "sparse.json").read_text(encoding="utf-8"))
    assert sparse["minimum_support"] == 6
    examples = sparse["results"]["6"]["examples"]
    templates = []
    for a in sorted(map(int, examples)):
        for item in examples[str(a)]:
            affine = [a * x % ORDER for x in range(ORDER)]
            theta = affine.copy()
            for x, y in item["changes"]:
                theta[x] = y
            assert sum(x != y for x, y in zip(affine, theta)) == 6
            assert sorted(theta) == sorted((y - x) % ORDER for x, y in enumerate(theta)) == list(range(ORDER))
            templates.append((a, theta))
    assert len(templates) == len({tuple(theta) for _, theta in templates}) == 84
    return templates


def complete_census(templates):
    p = ORDER
    totals = Counter()
    digest = sha256()
    by_template = []
    for index, (_, theta) in enumerate(templates):
        counts = Counter()
        moves = [tuple((x + theta[(b - x) % p]) % p for x in range(p)) for b in range(p)]
        undo = [0] * p
        for x, y in enumerate(moves[0]):
            undo[y] = x
        relative = [tuple(move[x] for x in undo) for move in moves]
        for b, d in combinations(range(1, p), 2):
            left, right = moves[b], moves[d]
            row_count = sum(right[undo[u]] != left[undo[v]] for u, v in zip(left, right))
            rel_b, rel_d = relative[b], relative[d]
            output_count = sum(rel_d[u] != rel_b[v] for u, v in zip(rel_b, rel_d))
            assert row_count == output_count <= 36
            counts[row_count] += 1
            digest.update(bytes((index, b, d, row_count)))
        totals.update(counts)
        by_template.append([min(counts), max(counts), counts[0]])
    return {"histogram": dict(sorted(totals.items())), "by_template": by_template,
            "triples": sum(totals.values()), "digest": digest.hexdigest()}


def fresh_quadratics(replay):
    main = json.loads((OUT / "qualification.json").read_text(encoding="utf-8"))
    dose = json.loads((OUT / "six_cell.json").read_text(encoding="utf-8"))
    allocation = json.loads((OUT / "allocation.json").read_text(encoding="utf-8"))
    old = {tuple(case["multipliers"]) for cases in (main["cases"], dose["cases"], allocation["groups"]) for case in cases}
    squares, _, candidates = multiplier_pool()
    if replay:
        p = ORDER
        candidates = [(q, n) for q in range(2, p) for n in range(2, p)
                      if q != n and square_class(q, p) == square_class(n, p)
                      and square_class(q - 1, p) == square_class(n - 1, p) and (q, n) not in EXCLUDED]
    return squares, [pair for pair in candidates if pair not in old]


def form_tables(a, theta, q, n, shift, axes, squares, replay):
    p = ORDER
    if replay:
        setup = {"multipliers": (q, n), "shift": shift, "axes": axes}
        quadratic = rebuild(setup, p)["parker"]
        row_external = {value: i for i, value in enumerate(axes["row"])}
        letter_external = {value: i for i, value in enumerate(axes["letter"])}
        sparse, affine = [[[-1] * p for _ in range(p)] for _ in range(2)]
        for x in range(p):
            for b in range(p):
                d = (b - x) % p
                i, j = row_external[x], letter_external[b]
                sparse[i][j] = axes["symbol"][(b + theta[d] + shift - d) % p]
                affine[i][j] = axes["symbol"][(b + (a - 1) * d + shift) % p]
    else:
        quadratic = make_tables(q, n, shift, axes, p, squares)["parker"]
        chart = tuple(axes[name] for name in ("row", "letter", "symbol"))
        sparse = chart_table(*chart, lambda x, b: (x + theta[(b - x) % p] + shift) % p)
        affine = chart_table(*chart, lambda x, b: (x + a * (b - x) + shift) % p)
    check_latin(sparse)
    check_latin(affine)
    return dict(zip(ARMS, (sparse, affine, quadratic)))


def case_packets(tables, letters, perms, replay):
    result = {}
    if replay:
        bits = encode_bits(letters, ORDER)
        masks = [sum(bits[b][r] for b in letters for r in perms[b][:k]) for k in DOSES]
        for arm, table in tables.items():
            result[arm], complete = evaluate_disclosures(table, letters, bits, masks)
            if arm == "sparse":
                assert 0 < complete[0] == complete[1] <= 36 * 60
                result["complete_sparse_failures"] = complete[0]
    else:
        for arm, table in tables.items():
            records = [packet_report(columns_from_rows(table, {b: perms[b][:k] for b in letters})) for k in DOSES]
            result[arm] = records
            if arm == "sparse":
                full = packet_report(columns_from_rows(table, {b: range(ORDER) for b in letters}))
                failures = full["failures"]
                assert 0 < failures[0] == failures[1] == failures[2] <= 36 * 60
                result["complete_sparse_failures"] = failures[0]
    return result


def cohort(templates, replay):
    squares, fresh = fresh_quadratics(replay)
    rng = Random(SEED)
    settings = iter(rng.sample(fresh, len(templates) * 4))
    groups = []
    totals = {arm: {k: {"original": 0, "forward": 0, "reverse": 0, "union": 0} for k in DOSES}
              for arm in ARMS}
    for index, (a, theta) in enumerate(templates):
        for _ in range(4):
            q, n = next(settings)
            if replay:
                p = range(ORDER)
                shift = rng.randrange(ORDER)
                axes = dict(zip(("row", "letter", "symbol"), [rng.sample(p, ORDER) for _ in range(3)]))
                letters = sorted(rng.sample(p, 6))
            else:
                shift, axes, letters = chart_draws(rng, 6)
            perms = {b: rng.sample(range(ORDER), ORDER) for b in letters}
            tables = form_tables(a, theta, q, n, shift, axes, squares, replay)
            packets = case_packets(tables, letters, perms, replay)
            group = {"template": index, "multipliers": [q, n], "sparse_complete": packets["complete_sparse_failures"],
                     "digest": sha256(json.dumps([shift, axes, letters, perms, packets]).encode()).hexdigest()}
            for arm in ARMS:
                group[arm] = []
                for k, item in zip(DOSES, packets[arm]):
                    original, forward, reverse = map(bool, item["failures"])
                    union = forward or reverse
                    group[arm].append(union)
                    for key, detected in zip(totals[arm][k], (original, forward, reverse, union)):
                        totals[arm][k][key] += detected
            groups.append(group)
    clean = all(metrics["union"] == 0 for metrics in totals["affine"].values())
    return {"groups": groups, "totals": totals,
            "qualified": {k: clean and totals["sparse"][k]["union"] >= 303 for k in (24, 32)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--replay", action="store_true")
    mode.add_argument("--census", action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    templates = load_templates()
    if args.census:
        result = complete_census(templates)
        name = "sparse_census.json"
    else:
        outcome = cohort(templates, args.replay)
        result = {"seed": SEED, "doses": DOSES, **outcome}
        name = "sparse_dose.json"
        if args.replay:
            raw = (OUT / name).read_bytes()
            previous = json.loads(raw)
            previous.pop("seconds")
            assert json.loads(json.dumps(result)) == previous
            name = "sparse_dose_replay.json"
            result = {"sha256": sha256(raw).hexdigest(),
                      "groups": len(templates) * 4, "packets": len(templates) * 4 * len(ARMS) * len(DOSES)}
    result["seconds"] = perf_counter() - start
    raw = json.dumps(result, separators=(",", ":")) + "\n"
    assert len(raw.encode()) < 2 ** 20
    (OUT / name).write_text(raw, encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if not isinstance(value, list)}, indent=2))


if __name__ == "__main__":
    main()
