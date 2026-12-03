"""Test the six-cell certificate that uses four distinct letter columns."""

import argparse
from hashlib import sha256
from itertools import combinations
import json
from random import Random
from time import perf_counter

from allocation import direct_replay
from qualify import ARMS, ORDER, OUT, columns_from_rows, make_tables
from replay import rebuild
from six_cell import FIXTURE, packet_report
from sparse_dose import fresh_quadratics


SEED = 20261203576
SETTINGS = ((6, 20), (12, 12), (24, 9), (36, 7))
CASES = 192


def paths_from_output(columns):
    seen = {}
    for letter, cells in columns.items():
        for r, y in cells.items():
            seen.setdefault(y, {})[r] = letter
    for y, target_rows in seen.items():
        for r1, r2 in combinations(sorted(target_rows), 2):
            l1, l2 = target_rows[r1], target_rows[r2]
            i, j = columns[l1], columns[l2]
            for base in (i.keys() & j.keys()) - {r1, r2}:
                u, v = i[base], j[base]
                k1, k2 = seen[u].get(r2), seen[v].get(r1)
                if k1 is not None and k2 is not None:
                    yield base, r1, r2, y, l1, l2, u, v, k1, k2


def paths_from_base(columns):
    rows = {}
    for letter, cells in columns.items():
        for r, y in cells.items():
            rows.setdefault(r, {})[letter] = y
    inverse_rows = {r: {y: b for b, y in row.items()} for r, row in rows.items()}
    inverse_columns = {b: {y: r for r, y in column.items()} for b, column in columns.items()}
    for base, line in rows.items():
        for b, d in combinations(line, 2):
            inv_b, inv_d = inverse_columns[b], inverse_columns[d]
            for y in inv_b.keys() & inv_d.keys():
                r1, r2 = inv_b[y], inv_d[y]
                if base in (r1, r2):
                    continue
                u, v = line[b], line[d]
                k1, k2 = inverse_rows[r2].get(u), inverse_rows[r1].get(v)
                if k1 is None or k2 is None:
                    continue
                if r1 < r2:
                    yield base, r1, r2, y, b, d, u, v, k1, k2
                else:
                    yield base, r2, r1, y, d, b, v, u, k2, k1


def summarize_third(paths):
    defined, failures = 0, []
    for cert in paths:
        defined += 1
        if cert[-2] != cert[-1]:
            assert len({cert[4], cert[5], cert[8], cert[9]}) == 4
            assert len({cert[0], cert[1], cert[2]}) == 3
            assert len({cert[3], cert[6], cert[7]}) == 3
            failures.append(cert)
    failures.sort()
    return {"defined": defined, "failures": len(failures), "first": failures[0] if failures else None,
            "digest": sha256(json.dumps(failures, separators=(",", ":")).encode()).hexdigest()}


def check_fixture():
    support = ((1, 1), (2, 3), (0, 1), (0, 3), (2, 4), (1, 2))
    for k in range(len(support) + 1):
        for subset in combinations(support, k):
            masks = {b: {r for r, c in subset if c == b} for b in (1, 2, 3, 4)}
            columns = columns_from_rows(FIXTURE, masks)
            for implementation in (paths_from_output, paths_from_base):
                result = [rec[-2:] for rec in implementation(columns) if rec[:4] == (0, 1, 2, 0)]
                assert result == ([(4, 2)] if k == len(support) else [])
    return 1 << len(support)


def sample_inputs(rng, replay):
    p = range(ORDER)
    shift = rng.randrange(ORDER)
    if replay:
        axes = dict(zip(("row", "letter", "symbol"), [rng.sample(p, ORDER) for _ in range(3)]))
        ordered = rng.sample(p, 36)
        input_rows = dict(zip(sorted(ordered), [rng.sample(p, ORDER) for _ in ordered]))
    else:
        axes = {name: rng.sample(p, ORDER) for name in ("row", "letter", "symbol")}
        ordered = rng.sample(p, 36)
        input_rows = {b: rng.sample(p, ORDER) for b in sorted(ordered)}
    return shift, axes, ordered, input_rows


def cohort(replay):
    squares, candidates = fresh_quadratics(replay)
    earlier = json.loads((OUT / "sparse_dose.json").read_text(encoding="utf-8"))
    prior = {tuple(group["multipliers"]) for group in earlier["groups"]}
    fresh = [pair for pair in candidates if pair not in prior]
    rng = Random(SEED)
    stats = {
        arm: {f"{m}x{k}": {"first_two": 0, "third": 0, "third_only": 0, "all_three": 0,
                           "third_defined": 0, "third_failures": 0} for m, k in SETTINGS}
        for arm in ARMS
    }
    group_digests = []
    for q, n in rng.sample(fresh, CASES):
        shift, axes, ordered, input_rows = sample_inputs(rng, replay)
        if replay:
            packet = {"axes": axes, "shift": shift, "multipliers": (q, n)}
            tables = rebuild(packet, ORDER)
        else:
            tables = make_tables(q, n, shift, axes, ORDER, squares)
        digest = sha256(json.dumps([q, n, shift, axes, ordered, input_rows]).encode())
        for count, k in SETTINGS:
            masks = {b: input_rows[b][:k] for b in sorted(ordered[:count])}
            for arm, table in tables.items():
                cols = columns_from_rows(table, masks)
                older = (direct_replay if replay else packet_report)(cols)
                paths = (paths_from_base if replay else paths_from_output)(cols)
                third = summarize_third(paths)
                first_two = bool(older["failures"][1] or older["failures"][2])
                hit = bool(third["failures"])
                row = stats[arm][f"{count}x{k}"]
                row["first_two"] += first_two
                row["third"] += hit
                row["third_only"] += hit and not first_two
                row["all_three"] += first_two or hit
                row["third_defined"] += third["defined"]
                row["third_failures"] += third["failures"]
                digest.update(json.dumps([count, k, arm, older, third], separators=(",", ":")).encode())
        group_digests.append(digest.hexdigest())
    clean = all(row["all_three"] == 0 for arm in ("cyclic", "affine") for row in stats[arm].values())
    return {"seed": SEED, "groups": group_digests, "statistics": stats,
            "increment_qualified": clean and stats["parker"]["36x7"]["third_only"] >= 13}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    fixture = check_fixture()
    result = {"fixture_masks": fixture, **cohort(args.replay)}
    name = "orientation.json"
    if args.replay:
        raw = (OUT / name).read_bytes()
        previous = json.loads(raw)
        previous.pop("seconds")
        assert previous == result
        result = {"sha256": sha256(raw).hexdigest(),
                  "packets": CASES * len(ARMS) * len(SETTINGS), "fixture_masks": fixture}
        name = "orientation_replay.json"
    result["seconds"] = perf_counter() - start
    raw = json.dumps(result, separators=(",", ":")) + "\n"
    assert len(raw.encode()) < 2 ** 20
    (OUT / name).write_text(raw, encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "groups"}, indent=2))


if __name__ == "__main__":
    main()
