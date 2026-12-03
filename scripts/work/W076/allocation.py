"""Compare how 96 known-cell queries or trace steps can expose a certificate."""

import argparse
from hashlib import sha256
from itertools import combinations
import json
from random import Random
from time import perf_counter

from qualify import ARMS, ORDER, OUT, columns_from_rows, make_tables, multiplier_pool
from replay import EXCLUDED, rebuild, square_class
from six_cell import packet_report


SEED = 20261203376
CASE_COUNT = 192
ALLOCATIONS = ((3, 32), (4, 24), (6, 16), (8, 12), (12, 8))
DESIGNS = ("independent", "shared", "trace", "trace_matched")


def draws(rng, letters):
    for count, k in ALLOCATIONS:
        selected = sorted(letters[:count])
        prefixes = {b: rng.sample(range(ORDER), ORDER) for b in selected}
        shared = rng.sample(range(ORDER), k)
        start = rng.randrange(ORDER)
        schedule = [b for _ in range(k) for b in rng.sample(selected, count)]
        yield selected, prefixes, shared, start, schedule


def replay_draws(rng, letters):
    for count, k in ALLOCATIONS:
        selected = sorted(letters[i] for i in range(count))
        p = range(ORDER)
        prefixes = dict(zip(selected, [rng.sample(p, ORDER) for _ in selected]))
        shared = rng.sample(p, k)
        initial = rng.randrange(ORDER)
        blocks = [rng.sample(selected, len(selected)) for _ in range(k)]
        yield selected, prefixes, shared, initial, sum(blocks, [])


def trace(table, letters, start, schedule):
    masks = {b: set() for b in letters}
    path = []
    state = start
    for b in schedule:
        masks[b].add(state)
        after = table[state][b]
        path.append((state, b, after))
        state = after
    return masks, path


def replay_trace(table, letters, start, schedule):
    moves = {b: [row[b] for row in table] for b in letters}
    states = [start]
    for b in schedule:
        states.append(moves[b][states[-1]])
    path = list(zip(states, schedule, states[1:]))
    masks = {b: {r for r, used, after in path if used == b} for b in letters}
    return masks, path


def reverse_partial(columns):
    return {b: dict(zip(col.values(), col.keys())) for b, col in columns.items()}


def direct_replay(columns):
    defined, failures = [0, 0, 0], [[], [], []]
    for reverse in (False, True):
        source = reverse_partial(columns) if reverse else columns
        inverse = reverse_partial(source)
        mode = 2 if reverse else 1
        for c in sorted(source):
            undo = inverse[c]
            for b, d in combinations(sorted(set(source) - {c}), 2):
                left, right = source[b], source[d]
                for start in sorted(r for r in left if r in right):
                    u, v = left[start], right[start]
                    rb, rd = undo.get(u), undo.get(v)
                    if rb not in right or rd not in left:
                        continue
                    end_bd, end_db = right[rb], left[rd]
                    defined[mode] += 1
                    anchored = not reverse and start in source[c]
                    defined[0] += anchored
                    if end_bd != end_db:
                        cert = (c, b, d, start, u, v, rb, rd, end_bd, end_db)
                        failures[mode].append(cert)
                        if anchored:
                            failures[0].append(cert)
    return {"defined": defined, "failures": [len(records) for records in failures],
            "first": [records[0] if records else None for records in failures],
            "digest": sha256(json.dumps(failures, separators=(",", ":")).encode()).hexdigest()}


def masks_for(letters, k, row_permutations, common_rows, traced):
    return {
        "independent": {b: row_permutations[b][:k] for b in letters},
        "shared": {b: common_rows for b in letters},
        "trace": traced,
        "trace_matched": {b: row_permutations[b][:len(traced[b])] for b in letters},
    }


def stats_seed():
    return {"hits": 0, "cells_min": 96, "cells_max": 0, "cells_sum": 0,
            "defined": [0, 0, 0], "failures": [0, 0, 0]}


def tally(stats, packet, cells, hit):
    stats["cells_min"] = min(stats["cells_min"], cells)
    stats["cells_max"] = max(stats["cells_max"], cells)
    stats["cells_sum"] += cells
    stats["hits"] += hit
    for key in ("defined", "failures"):
        for i, count in enumerate(packet[key]):
            stats[key][i] += count


def encode(value):
    return json.dumps(value, separators=(",", ":")).encode()


def group_results(tables, all_draws, stats, replay):
    digest = sha256()
    outcomes = {arm: [] for arm in ARMS}
    for (count, k), drawn in zip(ALLOCATIONS, all_draws):
        letters, prefixes, shared, start, schedule = drawn
        assert len(schedule) == count * k == 96
        assert all(schedule.count(b) == k for b in letters)
        key = f"{count}x{k}"
        for arm in ARMS:
            table = tables[arm]
            traced, path = (replay_trace if replay else trace)(table, letters, start, schedule)
            digest.update(encode(path))
            for design, masks in masks_for(letters, k, prefixes, shared, traced).items():
                columns = columns_from_rows(table, masks)
                packet = (direct_replay if replay else packet_report)(columns)
                cells = sum(map(len, masks.values()))
                hit = bool(packet["failures"][1] or packet["failures"][2])
                outcomes[arm].append(hit)
                tally(stats[arm][key][design], packet, cells, hit)
                digest.update(encode([arm, key, design, cells, packet]))
    return {"outcomes": outcomes, "digest": digest.hexdigest()}


def summarize_contrasts(groups, stats):
    settings = [(allocation, design) for allocation in ALLOCATIONS for design in DESIGNS]
    independent_six = ((6, 16), "independent")
    selected = {"concentration": (((3, 32), "independent"), independent_six),
                "shared_row_advantage": (((6, 16), "shared"), independent_six),
                "trace_effect": (((6, 16), "trace"), ((6, 16), "trace_matched"))}
    outcome_lists = [item["outcomes"]["parker"] for item in groups]
    contrasts = {}
    for key, (left, right) in selected.items():
        a, b = settings.index(left), settings.index(right)
        left_only = sum(case[a] and not case[b] for case in outcome_lists)
        right_only = sum(case[b] and not case[a] for case in outcome_lists)
        contrasts[key] = {"left_only": left_only, "right_only": right_only,
                          "left_minus_right": left_only - right_only}
    clean = all(item["hits"] == 0 for arm in ("cyclic", "affine")
                for designs in stats[arm].values() for item in designs.values())
    return {
        "controls_clean": clean,
        "contrasts": contrasts,
        "concentration_confirmed": clean and contrasts["concentration"]["left_minus_right"] >= 39,
        "shared_advantage_confirmed": clean and stats["parker"]["6x16"]["shared"]["hits"] >= 183
        and contrasts["shared_row_advantage"]["left_minus_right"] >= 77,
        "material_trace_effect": clean and abs(contrasts["trace_effect"]["left_minus_right"]) >= 20,
    }


def cohort(replay):
    main = json.loads((OUT / "qualification.json").read_text(encoding="utf-8"))
    six = json.loads((OUT / "six_cell.json").read_text(encoding="utf-8"))
    prior = {tuple(case["multipliers"]) for earlier in (main, six) for case in earlier["cases"]}
    squares, _, eligible = multiplier_pool()
    if replay:
        eligible = [(q, n) for q in range(2, ORDER) for n in range(2, ORDER)
                    if q != n and square_class(q, ORDER) == square_class(n, ORDER)
                    and square_class(q - 1, ORDER) == square_class(n - 1, ORDER) and (q, n) not in EXCLUDED]
    fresh = [pair for pair in eligible if pair not in prior]
    rng = Random(SEED)
    stats = {arm: {f"{count}x{k}": {design: stats_seed() for design in DESIGNS}
                   for count, k in ALLOCATIONS} for arm in ARMS}
    groups = []
    for q, n in rng.sample(fresh, CASE_COUNT):
        if replay:
            labels = range(ORDER)
            shift = rng.randrange(ORDER)
            axes = dict(zip(("row", "letter", "symbol"), [rng.sample(labels, ORDER) for _ in range(3)]))
            letters = rng.sample(labels, 12)
            tables = rebuild({"axes": axes, "shift": shift, "multipliers": (q, n)}, ORDER)
            all_draws = list(replay_draws(rng, letters))
        else:
            labels = range(ORDER)
            shift = rng.randrange(ORDER)
            axes = {name: rng.sample(labels, ORDER) for name in ("row", "letter", "symbol")}
            letters = rng.sample(labels, 12)
            tables = make_tables(q, n, shift, axes, ORDER, squares)
            all_draws = list(draws(rng, letters))
        item = group_results(tables, all_draws, stats, replay)
        item["multipliers"] = [q, n]
        item["design_sha256"] = sha256(encode([shift, axes, letters, all_draws])).hexdigest()
        groups.append(item)
    summary = summarize_contrasts(groups, stats)
    return {"seed": SEED, "groups": groups, "statistics": stats, "summary": summary}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    result = cohort(args.replay)
    if args.replay:
        raw = (OUT / "allocation.json").read_bytes()
        primary = json.loads(raw)
        primary.pop("seconds")
        assert primary == result
        result = {
            "sha256": sha256(raw).hexdigest(),
            "groups_replayed": CASE_COUNT,
            "packets": CASE_COUNT * len(ALLOCATIONS) * len(DESIGNS) * len(ARMS),
            "continuous_steps": 96 * CASE_COUNT * len(ALLOCATIONS) * len(ARMS),
        }
    result["seconds"] = perf_counter() - start
    data = json.dumps(result, separators=(",", ":")) + "\n"
    assert len(data.encode()) < 2 ** 20
    name = "allocation_replay.json" if args.replay else "allocation.json"
    (OUT / name).write_text(data, encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "groups"}, indent=2))


if __name__ == "__main__":
    main()
