"""Independently audit the crib minima and practice totals."""

from bisect import bisect_left
from collections import defaultdict
import csv

from cr1768_geometry import GOALS, TIERS, bits, closure, seed_indices
from ft1578_runtime import pin, read


def check(geo, cells, labels, out, record, tick):
    reach = read(out / "STAGE1.json")
    measured = {(r["tier"], r["mode"], r["goal"]): r["guessed"]
                for r in reach["targets"] if r["profile"] == "none"}
    verified_minima = {}
    for tier in TIERS:
        ids = labels[tier]
        classes = defaultdict(list)
        for i, label in enumerate(ids):
            classes[label].append(i)
        class_masks = {label: bits(group) for label, group in classes.items()}
        per_body = [[0] for _ in geo["lengths"]]
        for i, (body, _) in enumerate(cells):
            per_body[body].append(per_body[body][-1] | class_masks[ids[i]])

        # For a fixed subset and extra message, coverage grows monotonically.
        # Find the first feasible prefix by bisection instead of scanning.
        minimum = {(mode, goal): len(cells) for mode in ("whole_only", "whole_plus_prefix")
                   for goal in GOALS}
        for mask in range(1 << len(per_body)):
            tick()
            cover, dose, available = 0, 0, []
            for body, prefix in enumerate(per_body):
                if mask & (1 << body):
                    cover |= prefix[-1]
                    dose += len(prefix) - 1
                else:
                    available.append(prefix)
            for goal in GOALS:
                if cover.bit_count() >= goal:
                    for mode in ("whole_only", "whole_plus_prefix"):
                        minimum[mode, goal] = min(minimum[mode, goal], dose)
                else:
                    for prefix in available:
                        # Full length is already covered by a whole subset.
                        depth = bisect_left(prefix, goal, 1, len(prefix) - 1,
                                            key=lambda p: (cover | p).bit_count())
                        if depth < len(prefix) - 1:
                            key = "whole_plus_prefix", goal
                            minimum[key] = min(minimum[key], dose + depth)
        for (mode, goal), value in minimum.items():
            assert measured[tier, mode, goal] == value
        verified_minima[tier] = {mode: [minimum[mode, goal] for goal in GOALS]
                                 for mode in ("whole_only", "whole_plus_prefix")}

    for item in reach["targets"]:
        assert item["guessed"] == measured[item["tier"], item["mode"], item["goal"]]
        seeds = seed_indices(item, cells, labels["P0"])
        assert item["fixed"] == len(closure(labels[item["tier"]], seeds))
    passage_masks = {}
    for tier, shapes in reach["passages"].items():
        passage_masks[tier] = {}
        for name, shape in shapes.items():
            seeds = [i for i, (b, t) in enumerate(cells)
                     if b == shape["body"] and shape["start"] <= t < shape["stop"]]
            assert len(seeds) == 40
            fixed = closure(labels[tier], seeds)
            assert len(fixed) == shape["fixed"]
            passage_masks[tier][name] = [sum(cells[i][0] == b for i in fixed) for b in range(9)]

    stage2 = read(out / "STAGE2.json")
    practice_plan = read(out / "PRACTICE_PLAN.json")
    primary = set(stage2["primary_scenarios"])
    totals = defaultdict(lambda: [0, 0])
    checked_rows = 0
    for law in practice_plan["laws"]:
        group = defaultdict(list)
        with (out / f"PRACTICE_{law}.csv").open() as stream:
            for row in csv.DictReader(stream):
                checked_rows += 1
                language, scenario, arm = (row[k] for k in ("language", "scenario", "arm"))
                fixed, supplied, wrong, propagated = (int(row[k]) for k in
                                                       ("fixed", "supplied", "wrong", "propagated"))
                assert fixed - supplied == propagated
                assert 0 <= int(row["distinct_true_letters_wrong"]) <= wrong <= propagated
                passed = propagated > 0 and 100 * wrong <= propagated
                assert passed == (row["within_one_percent"] == "True")
                if arm in ("true", "openings"):
                    assert wrong == 0
                group[language, scenario, arm].append((wrong, propagated, passed))
                if scenario in primary:
                    aggregate = totals[law, language, arm]
                    aggregate[0] += wrong
                    aggregate[1] += propagated
        for (language, scenario, arm), entries in group.items():
            stored = stage2["summary"][law][language][scenario][arm]
            assert len(entries) == stored["plants"] == 10
            assert sum(e[0] for e in entries) == stored["total_wrong"]
            assert sum(e[1] for e in entries) == stored["total_propagated"]
            assert sum(e[2] for e in entries) == stored["at_most_one_percent"]
        for lang in practice_plan["languages"]:
            pass_count = sum(all(group[lang, scenario, "trimmed"][i][2] for scenario in primary)
                             for i in range(10))
            assert pass_count == stage2["joint_trim_pass_count"][law][lang]
    assert checked_rows == stage2["rows"]
    record("VERIFICATION", status="PASS", primary_minima_bisection=verified_minima,
           opening_profile_minima_replayed=len(reach["targets"]), passage_fixed_by_body=passage_masks,
           practice_rows_replayed=checked_rows,
           primary_practice_counts={"/".join(k): dict(wrong=v[0], propagated=v[1])
                                    for k, v in sorted(totals.items())},
           receipts=[pin(out / name) for name in ("STAGE0.json", "STAGE1.json", "STAGE2.json")])
