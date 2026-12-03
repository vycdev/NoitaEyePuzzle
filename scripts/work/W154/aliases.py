"""Register copy locations using cross-row label equalities forced by each weave."""

import argparse
import json
import random
import signal
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter

import register as run
from phase import (TRACTS, encode, literal_replay, phase_protocol, physical_wires,
                   shifted_weave, source_pair)
from scripts.work.W154.replay import describe, replay_scores, row_rivals_added, within


SEEDS = range(2026120315600, 2026120315664)
ORDER_SEED = 2026120315699
TITLE = "### Follow-up 2 — Register the exact cross-row equalities forced by a weave"
RANKINGS = ("wide", "narrow")
LAYOUTS = tuple(run.prior.windows())


def alias_conditions(anchor, receiver):
    by_translation = defaultdict(list)
    for i, left in enumerate(anchor):
        for j, right in enumerate(receiver):
            if any(axis != other_axis for (_, axis), (_, other_axis) in zip(left, right)):
                continue
            differences = {b - a for (a, _), (b, _) in zip(left, right)}
            if len(differences) == 1:
                positions = [pos for pos, _ in left]
                by_translation[differences.pop()].append((i, j, min(positions), max(positions)))
    return by_translation


def alias_index():
    index = [[], []]
    for setting, periods in enumerate(run.SETTINGS):
        wires = [physical_wires(period, 0) for period in periods]
        for n in (1, 2):
            valid = alias_conditions(wires[0], wires[n])
            for window in LAYOUTS:
                a, b, width = window
                implied = tuple((i, j) for i, j, low, high in valid[b - a]
                                if a <= low and high < a + width)
                index[n - 1].append((setting, window, implied))
    return index


def replay_alias_index(index):
    matches = 0
    nonempty = 0
    for n, claims in enumerate(index, 1):
        for setting, (a, b, width), stated in claims:
            periods = run.SETTINGS[setting]
            anchor = [tuple((0, pos, axis) for axis in range(3)) for pos in range(26)]
            receiver = [tuple((n, pos, axis) for axis in range(3)) for pos in range(26)]
            receiver[b:b + width] = anchor[a:a + width]
            left = shifted_weave(anchor, periods[0], 0)
            right = shifted_weave(receiver, periods[n], 0)
            by_triple = {cell: i for i, cell in enumerate(left)}
            assert len(by_triple) == len(left)
            expected = tuple(sorted((by_triple[cell], j) for j, cell in enumerate(right) if cell in by_triple))
            assert expected == stated
            matches += len(expected)
            nonempty += bool(expected)
    return {"hypotheses": sum(map(len, index)), "nonempty": nonempty, "forced_pairs": matches}


def orders(seed):
    rng = random.Random(seed + 300000)
    return [rng.sample(range(83), 83) for _ in range(2)]


def scramble(rows, seed):
    return [rows[0]] + [[codebook[label] for label in row]
                       for codebook, row in zip(orders(seed), rows[1:])]


def generate():
    packets = []
    for index, seed in enumerate(SEEDS):
        for arm, absent, source, match in source_pair(seed, index):
            rows, chart = encode(source, run.SETTINGS[0], (0, 0, 0), seed)
            packets.append((rows, {"arm": arm, "seed": seed, "noncopy_row": absent,
                                   "source": source, "chart": chart, "match": match}))
            if arm == "two":
                packets.append((scramble(rows, seed), {"arm": "relabelled", "seed": seed}))
    random.Random(ORDER_SEED).shuffle(packets)
    run.write(run.WORK / "alias_public.json", [{"id": n, "rows": rows}
                                             for n, (rows, _) in enumerate(packets)])
    run.write(run.WORK / "alias_truth.json", [{"id": n, **truth} for n, (_, truth) in enumerate(packets)])
    return {"packets": len(packets)}


def matching_candidates(anchor, receiver, hypotheses):
    options = []
    for setting, window, forced in hypotheses:
        if len(forced) >= 2 and all(anchor[i] == receiver[j] for i, j in forced):
            labels = {anchor[i] for i, _ in forced}
            if len(labels) >= 2:
                options.append((len(labels), len(forced), window, setting))
    return options


def propose(candidates, ranking):
    direction = -1 if ranking == "wide" else 1
    return min(candidates, key=lambda x: (-x[0], -x[1], direction * x[2][2], x[2], x[3]), default=None)


def seal_packet(rows, index):
    per_receiver = [matching_candidates(rows[0], row, hypotheses)
                    for row, hypotheses in zip(rows[1:], index)]
    output = {"options": per_receiver}
    for ranking in RANKINGS:
        output[ranking] = [propose(candidate, ranking) for candidate in per_receiver]
    return output


def choose():
    public_path = run.WORK / "alias_public.json"
    index = alias_index()
    index_replay = replay_alias_index(index)
    output = [{"id": packet["id"], **seal_packet(packet["rows"], index)}
              for packet in run.read(public_path)]
    run.write(run.WORK / "alias_select.json", {"protocol_sha256": phase_protocol(TITLE),
                                              "public_sha256": run.digest(public_path),
                                              "index_replay": index_replay, "packets": output})
    return index_replay


def score():
    data_path = run.WORK / "alias_public.json"
    select_path = run.WORK / "alias_select.json"
    proposals = run.read(select_path)
    assert proposals["public_sha256"] == run.digest(data_path)
    assert proposals["protocol_sha256"] == phase_protocol(TITLE)
    results = []
    for packet, report in zip(run.read(data_path), proposals["packets"]):
        assert packet["id"] == report["id"]
        cases = {}
        for ranking in RANKINGS:
            windows = [choice[2] if choice else None for choice in report[ranking]]
            cases[ranking] = run.score_windows(packet["rows"], windows)
        results.append({"id": packet["id"], **cases})
    assert len(results) == 3 * len(SEEDS)
    run.write(run.WORK / "alias_closure.json", {"selection_sha256": run.digest(select_path),
                                               "packets": results})


def verify_options(rows, report, index):
    """Score aliases by the contradiction set and reproduce both orderings."""
    for r, hypotheses in enumerate(index, 1):
        observed_equalities = {(a, b) for a, x in enumerate(rows[0]) for b, y in enumerate(rows[r]) if x == y}
        possible = {}
        for setting, window, forced in hypotheses:
            if len(forced) < 2:
                continue
            if set(forced) <= observed_equalities:
                distinct = len(set(rows[0][i] for i, _ in forced))
                if distinct >= 2:
                    possible[setting, window] = (distinct, len(forced))
        claimed = report["options"][r - 1]
        assert len(possible) == len(claimed)
        assert possible == {(setting, tuple(window)): (distinct, count)
                            for distinct, count, window, setting in claimed}
        for ranking in RANKINGS:
            if not possible:
                assert report[ranking][r - 1] is None
                continue
            maximum = max(possible.values())
            remaining = [(setting, window) for (setting, window), evidence in possible.items()
                         if evidence == maximum]
            widths = [window[-1] for _, window in remaining]
            width = max(widths) if ranking == "wide" else min(widths)
            window, setting = sorted((window, setting) for setting, window in remaining if window[-1] == width)[0]
            assert report[ranking][r - 1] == [*maximum, list(window), setting]


def verify():
    public_path = run.WORK / "alias_public.json"
    private_path = run.WORK / "alias_truth.json"
    select_path = run.WORK / "alias_select.json"
    closure_path = run.WORK / "alias_closure.json"
    public, truths, selected, scored = map(run.read, (public_path, private_path, select_path, closure_path))
    assert selected["protocol_sha256"] == phase_protocol(TITLE)
    assert selected["public_sha256"] == run.digest(public_path)
    assert scored["selection_sha256"] == run.digest(select_path)
    assert len(public) == len(truths) == len(selected["packets"]) == len(scored["packets"]) == 3 * len(SEEDS)
    index = alias_index()
    assert replay_alias_index(index) == selected["index_replay"]
    maps = [physical_wires(period, 0) for period in run.SETTINGS[0]]
    tally = {ranking: {arm: Counter() for arm in ("two", "one", "relabelled")}
             for ranking in RANKINGS}
    records = []
    paths = []
    by_seed = {(truth["seed"], truth["arm"]): packet["rows"] for packet, truth in zip(public, truths)}
    assert len(by_seed) == len(public)
    for packet, truth, report, result in zip(public, truths, selected["packets"], scored["packets"]):
        assert packet["id"] == truth["id"] == report["id"] == result["id"]
        rows = packet["rows"]
        arm = truth["arm"]
        seed = truth["seed"]
        absent = truth.get("noncopy_row")
        planted = arm != "relabelled"
        chart = truth.get("chart")
        if planted:
            chart = list(map(tuple, chart))
            source = [list(map(tuple, row)) for row in truth["source"]]
            literal_replay(rows, chart, source, maps)
            assert all(source[0][a:a + n] == source[r][b:b + n]
                       for r, (a, b, n) in enumerate(TRACTS, 1) if r != absent)
            if arm == "one":
                assert truth["match"] and abs(truth["match"]["target_pairs"] - truth["match"]["actual_pairs"]) <= 1
                a, b, n = TRACTS[absent - 1]
                assert source[0][a:a + n] != source[absent][b:b + n]
                assert abs(run.equal_pairs(source[0][a:a + n]) - run.equal_pairs(source[absent][b:b + n])) <= 1
        else:
            assert rows == scramble(by_seed[seed, "two"], seed)
            chart = [None] * 83
            chart = [(None,) * 3 for _ in chart]
        verify_options(rows, report, index)

        for ranking in RANKINGS:
            choices = report[ranking]
            windows = [choice[2] if choice else None for choice in choices]
            checks, added = replay_scores(rows, windows, chart, expected=result[ranking])
            status = describe(checks)
            combined = status["union"]
            correct = [planted and absent != n and within(window, master)
                       for n, (window, master) in enumerate(zip(windows, TRACTS), 1)]
            newly = row_rivals_added(status)
            new_hard = [i for i in newly if i in status["row2"]]
            paths.extend({"id": packet["id"], "ranking": ranking, **proof} for proof in added)
            counter = tally[ranking][arm]
            counter["packets"] += 1
            counter["both_selected"] += all(choices)
            counter["true_survived"] += planted and 0 in combined
            counter["proper_subset"] += 0 < len(combined) < 3
            counter["proper_subset_dual_selected"] += all(choices) and 0 < len(combined) < 3
            counter["unique"] += len(combined) == 1
            counter["unique_true"] += planted and combined == [0]
            counter["all_rejected"] += not combined
            counter["newly_reject_rival"] += planted and bool(newly)
            counter["strict_union_only_rival"] += planted and bool(new_hard)
            counter["both_correct"] += all(correct)
            counter["qualifies"] += all(correct) and 0 in combined and bool(newly)
            counter["qualifies_strict_union_only"] += all(correct) and 0 in combined and bool(new_hard)
            details = []
            for n, (choice, options, master, is_correct) in enumerate(
                    zip(choices, report["options"], TRACTS, correct), 1):
                shifts = sorted({w[1] - w[0] for labels, count, w, _ in options
                                 if choice and [labels, count] == choice[:2]})
                true_shift = master[1] - master[0]
                genuine = planted and absent != n
                window = choice[2] if choice else None
                correct_shift = genuine and window is not None and window[1] - window[0] == true_shift
                opportunity = genuine and any(within(option[2], master) for option in options)
                counter["has_correct_tract"] += opportunity
                counter["correct_shift"] += correct_shift
                counter["correct_leg"] += is_correct
                counter["correct_shift_overhang"] += correct_shift and not is_correct
                counter["one_top_shift"] += len(shifts) == 1
                counter["noncopy_selected"] += planted and absent == n and choice is not None
                if is_correct:
                    assert checks[0]["mismatches"][n - 1] == 0
                    counter["correct_tract_true_exclusions"] += checks[0]["reject"][n - 1]
                details.append({"choice": choice, "top_shifts": shifts, "eligible": len(options),
                                "correct": is_correct, "correct_opportunity": opportunity,
                                "correct_shift": correct_shift})
            if all(correct):
                counter["correct_tract_true_exclusions"] += checks[0]["reject"][2]
            records.append({"id": packet["id"], "seed": seed, "arm": arm, "ranking": ranking,
                            "legs": details, "survivors": status, "new_rivals": newly,
                            "known_chart_mismatches": [check["mismatches"] for check in checks] if planted else None})
    pass_by_rank = {}
    for ranking, arms in tally.items():
        pass_by_rank[ranking] = (arms["two"]["qualifies"] >= 32
                                and all(arms[arm]["proper_subset_dual_selected"] <= 5
                                        for arm in ("one", "relabelled"))
                                and all(not arm["correct_tract_true_exclusions"] for arm in arms.values()))
    report = {"tallies": tally, "pass_by_rank": pass_by_rank, "index_replay": selected["index_replay"],
              "records": records, "path_certificates": paths,
              "replayed_stages": len(records) * 9, "reencoded_source_cells": 2 * len(SEEDS) * 78,
              "pins": {path.name: run.digest(path) for path in
                       (public_path, private_path, select_path, closure_path, Path(__file__))},
              "protocol_sha256": phase_protocol(TITLE)}
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "choose", "score", "verify"))
    args = parser.parse_args()
    signal.alarm(300)
    started = perf_counter()
    task = {"generate": generate, "choose": choose, "score": score, "verify": verify}[args.stage]
    output = task()
    elapsed = perf_counter() - started
    if args.stage == "verify":
        run.write(run.ROOT / "results/work/W154/aliases.json", {**output, "seconds": elapsed})
        print(json.dumps({key: output[key] for key in ("tallies", "pass_by_rank", "index_replay")}, indent=2))
    else:
        print(json.dumps(output))
    print(json.dumps({"stage": args.stage, "seconds": elapsed}))


if __name__ == "__main__":
    main()
