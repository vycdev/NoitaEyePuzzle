"""Verify the square-only relaxation and its graph-symmetry menu."""

from collections import Counter
from itertools import combinations, permutations, product
import json
import random
import subprocess

from screen import (GENERATED, RESULTS, digest_path, edge_placement, eye_maps, native, orient, packet,
                 read_coverage, usage, utc, verify_catalog, write_json)

PAIRS = tuple(combinations(range(4), 2))


def tiny_join_tests():
    requests, expected = [], []
    for seed in range(132201, 132265):
        rng = random.Random(seed)
        sizes = [rng.randint(1, 4) for _ in range(4)]
        tables = [
            [[rng.randrange(3) for _ in range(sizes[b])] for _ in range(sizes[a])]
            for a, b in PAIRS
        ]
        requests.append(" ".join(map(str, sizes)))
        requests.extend(" ".join(map(str, row)) for table in tables for row in table)
        seen = set()
        for indices in product(*(range(n) for n in sizes)):
            states = [table[indices[a]][indices[b]] for (a, b), table in zip(PAIRS, tables)]
            if 0 not in states:
                seen.add(sum((state == 2) << i for i, state in enumerate(states)))
        expected.append(sum(
            1 << mask for mask in range(64) if any(mask & projection == mask for projection in seen)
        ))
    output = subprocess.run(
        [str(GENERATED / "projection"), "--join-test"], input="\n".join(requests) + "\n",
        text=True, capture_output=True, check=True, timeout=30
    )
    assert list(map(int, output.stdout.split())) == expected
    return {"packets": 64, "queries": 64 * 64, "negative_queries": 64 * 64 - sum(
        bin(mask).count("1") for mask in expected
    )}


def run(name, size, rows, maps, catalog, cpu):
    coverage = GENERATED / f"{name}.jsonl"
    measured = usage()
    output = subprocess.run(
        [str(GENERATED / "projection"), str(catalog), str(coverage)],
        input=packet(size, rows, maps, cpu), text=True, capture_output=True, check=True,
        timeout=2 * cpu + 30
    )
    result = json.loads(output.stdout)
    result["measured_cpu_s"] = usage() - measured
    result["coverage_sha256"] = digest_path(coverage)
    result["coverage_bytes"] = coverage.stat().st_size
    return result


def group_of(mask):
    selected = [edge for i, edge in enumerate(PAIRS) if mask & (1 << i)]
    relabeled = set()
    for permutation in permutations(range(4)):
        edges = {tuple(sorted((permutation[a], permutation[b]))) for a, b in selected}
        relabeled.add(sum((edge in edges) << i for i, edge in enumerate(PAIRS)))
    return min(relabeled), len(relabeled)


def replay_squares(size, maps, witness):
    anchor, columns = witness["anchor"], witness["columns"]
    rows = len(anchor)
    pairs = edge_placement(rows, len(maps), anchor, columns)
    assert sum(a >= 0 for a, _ in pairs) == rows * rows
    choices = [anchor, *columns]
    arrow = {choice: dict(orient(maps[choice // 2], choice))
             for column in choices for choice in column if choice >= 0}
    inverse = {choice: {y: x for x, y in mapping.items()} for choice, mapping in arrow.items()}

    def passes(col_a, col_b, r, s):
        a, b, c, d = choices[col_a][r], choices[col_a][s], choices[col_b][r], choices[col_b][s]
        cycle = [arrow[a], inverse[b], arrow[d], inverse[c]]
        for turn in range(4):
            path = cycle[turn:] + cycle[:turn]
            for x in range(size):
                y = x
                for step in path:
                    y = step.get(y)
                    if y is None:
                        break
                if y is not None and x != y:
                    return False
        return True

    count = 0
    for missing in range(rows):
        for r, s in combinations((i for i in range(rows) if i != missing), 2):
            assert passes(0, missing + 1, r, s)
            count += 1
    passed = 0
    if rows == 4:
        for index, (first, second) in enumerate(PAIRS):
            r, s = (i for i in range(rows) if i not in (first, second))
            if passes(first + 1, second + 1, r, s):
                passed |= 1 << index
        assert passed == witness["passed"]
        assert passed & witness["required"] == witness["required"]
    return {"anchored": count, "allowed_cross_mask": passed}


def run_controls():
    tests = tiny_join_tests()
    identity = ((0, 0), (1, 1), (2, 2))
    odd = ((0, 1), (1, 0), (2, 2))
    verdicts = []
    for name, maps, expected in (
        ("tiny_identity", [identity] * 9, True),
        ("tiny_one_odd", [odd] + [identity] * 8, False),
    ):
        catalog_name = f"projection_{name}_input"
        native("separator", catalog_name, 3, 3, maps, 5)
        verified = verify_catalog(catalog_name, 3, 3, maps)
        case = run(f"projection_{name}", 3, 3, maps, GENERATED / f"{catalog_name}.catalog", 5)
        assert case["orbits"] == 672
        most = next(row for row in case["groups"] if row["group"] == 63)
        assert (most["witness"] is not None) == expected
        if expected:
            assert replay_squares(3, maps, most["witness"])["anchored"] == 3
        verdicts.append({"case": name, "audited_catalog": verified, "result": case})
    return {"direct_joins": tests, "order_3": verdicts}


def main():
    started = usage()
    training = run_controls()
    primary = json.loads((RESULTS / "eye.json").read_text())
    maps, inputs = eye_maps()
    assert primary["inputs"] == inputs
    case = run("projection_eye", 83, 4, maps, GENERATED / "eye_primary.catalog", 280)
    expected = Counter(group_of(mask)[0] for mask in range(64))
    assert {row["group"]: row["members"] for row in case["groups"]} == expected
    rows = read_coverage("projection_eye")
    original = read_coverage("eye_primary")
    assert len(rows) == case["orbits"]
    assert rows == [{"anchor": row["anchor"], "support": row["support"]} for row in original[:len(rows)]]
    if case["status"] == "EXHAUSTED":
        assert len(rows) == len(original) == primary["orbits_expected"]
        for row in case["groups"]:
            if not row["witness"]:
                assert row["tried"] == row["members"] * case["populated"]
    for row in case["groups"]:
        if row["witness"]:
            assert group_of(row["witness"]["required"])[0] == row["group"]
            row["direct_replay"] = replay_squares(83, maps, row["witness"])
    measured = usage() - started
    assert measured <= 300 and primary["aggregate_cpu_s"] + measured < 2400
    result = {"finished_utc": utc(), "measured_cpu_s": measured, "controls": training,
              "result": case, "support_fingerprints_compared": len(rows),
              "catalog_sha256": digest_path(GENERATED / "eye_primary.catalog")}
    write_json("projection", result)
    print(json.dumps({key: value for key, value in result.items() if key != "controls"}))


if __name__ == "__main__":
    main()
