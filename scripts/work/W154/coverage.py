"""Validate the narrow forced-equality selector on held-out Trifid geometries."""

import argparse
import json
import random
import signal
from collections import Counter
from itertools import permutations
from pathlib import Path
from time import perf_counter

import aliases
import register as run
from phase import (CUBE, TRACTS, encode, literal_replay, phase_protocol, physical_wires,
                   shifted_weave)
from scripts.work.W154.replay import (coordinate_graph, describe, graph_summary,
                                      replay_scores, within)


TITLE = "### Follow-up 3 — Validate registration across period assignments and tract boundaries"
MENU = tuple(permutations(run.SETTINGS[0]))
SLICES = {"fixed": range(2026120315700, 2026120315844),
          "varied": range(2026120315900, 2026120316044)}
LAYOUTS = tuple(aliases.LAYOUTS)
ARMS = ("two", "one", "renamed")
ORDER_SEED = 2026120316099
PUBLIC = run.WORK / "coverage_public.json"
PRIVATE = run.WORK / "coverage_truth.json"
SELECTION = run.WORK / "coverage_selection.json"
CLOSURE = run.WORK / "coverage_closure.json"


def declarations():
    for stratum, seeds in SLICES.items():
        for i, seed in enumerate(seeds):
            periods = MENU[i % len(MENU)]
            rng = random.Random(seed + 500000)
            tracts = TRACTS if stratum == "fixed" else tuple(rng.choice(LAYOUTS) for _ in range(2))
            yield stratum, seed, periods, tracts, 2 - (i // len(MENU)) % 2


def sources(seed, tracts, absent):
    rng = random.Random(seed)
    bank = rng.sample(CUBE, 27)
    original = [[rng.choice(bank) for _ in range(26)] for _ in range(3)]
    order = random.Random(seed + 400000).sample(bank, len(bank))
    cycle = dict(zip(order, order[1:] + order[:1]))
    for arm in ARMS:
        source = [row.copy() for row in original]
        match = None
        for n, (a, b, width) in enumerate(tracts, 1):
            anchor = original[0][a:a + width]
            insert = anchor
            if arm == "one" and n == absent:
                insert, match = run.match_tract(anchor, bank, seed)
            if arm == "renamed" and n == absent:
                insert = [cycle[cell] for cell in anchor]
            source[n][b:b + width] = insert
        yield arm, source, match


def generate():
    data = []
    for stratum, seed, periods, tracts, absent in declarations():
        for arm, source, match in sources(seed, tracts, absent):
            rows, chart = encode(source, periods, (0, 0, 0), seed)
            data.append((rows, {"stratum": stratum, "seed": seed, "periods": periods,
                                "tracts": tracts, "arm": arm, "absent": None if arm == "two" else absent,
                                "source": source, "chart": chart, "match": match}))
    random.Random(ORDER_SEED).shuffle(data)
    run.write(PUBLIC, [{"id": n, "rows": rows} for n, (rows, _) in enumerate(data)])
    run.write(PRIVATE, [{"id": n, **truth} for n, (_, truth) in enumerate(data)])
    return {"packets": len(data)}


def compile_index():
    index = [[], []]
    counts = {}
    for period_idx, periods in enumerate(MENU):
        maps = [physical_wires(period, 0) for period in periods]
        for n in (1, 2):
            hints = aliases.alias_conditions(maps[0], maps[n])
            count = Counter()
            replay_anchor = shifted_weave(
                [tuple((0, pos, a) for a in range(3)) for pos in range(26)], periods[0], 0)
            reverse_anchor = {cell: i for i, cell in enumerate(replay_anchor)}
            for window in LAYOUTS:
                left, right, width = window
                found = tuple((i, j) for i, j, lo, hi in hints[right - left]
                              if left <= lo and hi < left + width)
                alternate_source = [tuple((n, pos, a) for a in range(3)) for pos in range(26)]
                for pos in range(width):
                    alternate_source[right + pos] = tuple((0, left + pos, a) for a in range(3))
                alternate = shifted_weave(alternate_source, periods[n], 0)
                required = tuple(sorted((reverse_anchor[cell], j) for j, cell in enumerate(alternate)
                                        if cell in reverse_anchor))
                assert found == required
                index[n - 1].append((period_idx, window, found))
                count[len(found)] += 1
            counts[f"period_index_{period_idx}_row_{n}"] = dict(sorted(count.items()))
    return index, counts


def select():
    index, census = compile_index()
    packets = []
    for packet in run.read(PUBLIC):
        sealed = aliases.seal_packet(packet["rows"], index)
        packets.append({"id": packet["id"], **sealed})
    run.write(SELECTION, {"public_sha256": run.digest(PUBLIC), "protocol_sha256": phase_protocol(TITLE),
                          "index_alias_counts": census, "packets": packets})
    return {"candidate_checks": len(packets) * sum(map(len, index)), "index_size": sum(map(len, index))}


def score():
    freeze = run.read(SELECTION)
    assert freeze["public_sha256"] == run.digest(PUBLIC)
    assert freeze["protocol_sha256"] == phase_protocol(TITLE)
    results = []
    for packet, report in zip(run.read(PUBLIC), freeze["packets"]):
        assert packet["id"] == report["id"]
        windows = [choice[2] if choice else None for choice in report["narrow"]]
        results.append({"id": packet["id"], "scores": run.score_windows(packet["rows"], windows, MENU)})
    assert len(results) == sum(map(len, SLICES.values())) * len(ARMS)
    run.write(CLOSURE, {"selection_sha256": run.digest(SELECTION), "packets": results})
    return {"closure_stages": len(results) * len(MENU) * 3}


def check_input(rows, truth, expected):
    stratum, seed, periods, tracts, absent = expected
    assert (truth["stratum"], truth["seed"]) == (stratum, seed)
    assert truth["periods"] == list(periods) and truth["tracts"] == list(map(list, tracts))
    assert truth["absent"] == (None if truth["arm"] == "two" else absent)
    chart = list(map(tuple, truth["chart"]))
    source = [list(map(tuple, row)) for row in truth["source"]]
    literal_replay(rows, chart, source, [physical_wires(period, 0) for period in periods])
    for n, (left, right, width) in enumerate(tracts, 1):
        a = source[0][left:left + width]
        b = source[n][right:right + width]
        if n != truth["absent"]:
            assert a == b
        elif truth["arm"] == "one":
            assert a != b
            assert truth["match"]["target_pairs"] == run.equal_pairs(a)
            assert truth["match"]["actual_pairs"] == run.equal_pairs(b)
        else:
            assert all(x != y for x, y in zip(a, b))
            bijection = dict(zip(a, b))
            assert len(set(bijection.values())) == len(set(a)) and [bijection[x] for x in a] == b
    return chart


def upper_bound(rows, chart, true_index, options, real_window):
    candidates = sorted({tuple(w) for _, _, w, _ in options if within(w, real_window)})
    checks = 0
    for window in candidates:
        for i, periods in enumerate(MENU):
            if i == true_index:
                continue
            scored = run.prior.stages(rows, periods, (window, run.EMPTY), 0)["training"]
            edges, _ = coordinate_graph(rows, periods, (window, None), chart)
            assert graph_summary(edges[:1]) == json.loads(json.dumps(scored))
            checks += 1
            if not scored["rejected"]:
                return bool(candidates), {"row1_window": window, "rival": i}, checks
    return bool(candidates), None, checks


def gate(tallies):
    return (tallies["two"]["correct_dual_unique_true"] >= 132
            and all(tallies[arm]["both_selected"] <= 6 for arm in ("one", "renamed"))
            and all(not row["matched_draw_caps"] and not row["correct_tract_true_exclusions"]
                    for row in tallies.values()))


def verify():
    public, truths, selected, scored = map(run.read, (PUBLIC, PRIVATE, SELECTION, CLOSURE))
    assert selected["protocol_sha256"] == phase_protocol(TITLE)
    assert selected["public_sha256"] == run.digest(PUBLIC)
    assert scored["selection_sha256"] == run.digest(SELECTION)
    size = sum(map(len, SLICES.values())) * len(ARMS)
    assert len(public) == len(truths) == len(selected["packets"]) == len(scored["packets"]) == size
    declaration = {item[1]: item for item in declarations()}
    combinations = {(s, arm) for s in declaration for arm in ARMS}
    index, census = compile_index()
    assert census == {key: {int(k): v for k, v in counts.items()}
                      for key, counts in selected["index_alias_counts"].items()}
    top_forced = [{(idx, w): len(pairs) for idx, w, pairs in leg} for leg in index]
    aggregates = {stratum: {arm: Counter() for arm in ARMS} for stratum in SLICES}
    by_period = {stratum: {i: Counter() for i in range(len(MENU))} for stratum in SLICES}
    certificates = []
    records = []
    audited_bound_settings = 0

    for packet, truth, proposed, scored_packet in zip(public, truths, selected["packets"], scored["packets"]):
        assert packet["id"] == truth["id"] == proposed["id"] == scored_packet["id"]
        seed, st, arm = (truth[k] for k in ("seed", "stratum", "arm"))
        combinations.remove((seed, arm))
        rows = packet["rows"]
        chart = check_input(rows, truth, declaration[seed])
        aliases.verify_options(rows, proposed, index)
        choices = proposed["narrow"]
        windows = [c[2] if c else None for c in choices]
        true_idx = MENU.index(tuple(truth["periods"]))
        correct = [n != truth["absent"] and within(w, master)
                   for n, (w, master) in enumerate(zip(windows, truth["tracts"]), 1)]
        checks, paths = replay_scores(rows, windows, chart, MENU, expected=scored_packet["scores"])
        statuses = describe(checks)
        certificates.extend({"id": packet["id"], **path} for path in paths)
        rivals = set(range(len(MENU))) - {true_idx}
        new_rivals = sorted(rivals & (set(statuses["row1"]) - set(statuses["union"])))
        common_rivals = set(statuses["row1"]) & set(statuses["row2"]) & rivals
        strictly_joint = sorted(common_rivals - set(statuses["union"]))
        kept = statuses["union"]
        tally = aggregates[st][arm]
        tally["packets"] += 1
        tally["both_selected"] += all(choices)
        tally["both_correct"] += all(correct)
        tally["true_survived"] += true_idx in kept
        tally["unique_true"] += kept == [true_idx]
        tally["unique_wrong"] += len(kept) == 1 and kept[0] != true_idx
        tally["not_true"] += true_idx not in kept
        tally["row1_unique_true"] += statuses["row1"] == [true_idx]
        tally["row2_unique_true"] += statuses["row2"] == [true_idx]
        tally["correct_dual_unique_true"] += all(correct) and kept == [true_idx]
        tally["correct_dual_incremental"] += all(correct) and true_idx in kept and bool(new_rivals)
        tally["correct_dual_strict_union_only"] += all(correct) and true_idx in kept and bool(strictly_joint)
        tally["matched_draw_caps"] += bool(truth["match"] and abs(
            truth["match"]["target_pairs"] - truth["match"]["actual_pairs"]) > 1)
        if all(correct):
            tally["correct_tract_true_exclusions"] += checks[true_idx]["reject"][2]
        details = []
        for n, (master, choice, is_correct, possibilities) in enumerate(zip(
                truth["tracts"], choices, correct, proposed["options"]), 1):
            if n == truth["absent"]:
                tally["noncopy_selected"] += choice is not None
                details.append({"selected": choice, "noncopy": True})
                continue
            exact_shift = choice is not None and choice[2][1] - choice[2][0] == master[1] - master[0]
            max_pairs = max(top_forced[n - 1][true_idx, w] for w in LAYOUTS if within(w, master))
            opportunities = sum(within(w, master) for _, _, w, _ in possibilities)
            tally[f"genuine_legs_{min(max_pairs, 2)}_or_more_pairs" if max_pairs >= 2 else
                  f"genuine_legs_{max_pairs}_pair"] += 1
            tally["genuine_legs"] += 1
            tally["correct_tract_exists"] += opportunities > 0
            tally["correct_leg"] += is_correct
            tally["correct_shift"] += exact_shift
            tally["overhang"] += exact_shift and not is_correct
            if is_correct:
                assert checks[true_idx]["mismatches"][n - 1] == 0
                tally["correct_tract_true_exclusions"] += checks[true_idx]["reject"][n - 1]
            details.append({"selected": choice, "correct": is_correct, "correct_shift": exact_shift,
                            "possible_forced_pairs": max_pairs, "eligible_true_windows": opportunities})

        upper_witness = None
        if arm == "two":
            exists, upper_witness, count = upper_bound(rows, chart, true_idx, proposed["options"][0],
                                                       truth["tracts"][0])
            audited_bound_settings += count
            tally["incremental_feasible_upper_bound"] += upper_witness is not None
            tally["no_eligible_true_row1"] += not exists
            assert not (all(correct) and new_rivals) or upper_witness is not None
            period = by_period[st][true_idx]
            period["packets"] += 1
            period["dual_correct"] += all(correct)
            period["correct_dual_unique_true"] += all(correct) and kept == [true_idx]
            period["row1_candidate_leaves_rival"] += upper_witness is not None
        records.append({"id": packet["id"], "seed": seed, "stratum": st, "arm": arm, "true_idx": true_idx,
                        "tracts": truth["tracts"], "legs": details, "survivors": statuses,
                        "new_rivals": new_rivals, "strict_union_only": strictly_joint,
                        "upper_bound_witness": upper_witness})
    return {"qualification": {st: gate(tally) for st, tally in aggregates.items()},
            "summary": aggregates, "by_period": by_period, "index_alias_counts": census,
            "upper_bound_settings_checked": audited_bound_settings,
            "closure_stages": size * len(MENU) * 3, "positions_reencoded": size * 78,
            "records": records, "path_certificates": certificates,
            "protocol_sha256": phase_protocol(TITLE), "pins": {path.name: run.digest(path)
                for path in (PUBLIC, PRIVATE, SELECTION, CLOSURE, Path(__file__))}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "select", "score", "verify"))
    args = parser.parse_args()
    signal.alarm(300)
    started = perf_counter()
    task = {"generate": generate, "select": select, "score": score, "verify": verify}[args.stage]
    output = task()
    elapsed = perf_counter() - started
    if args.stage == "verify":
        records = output.pop("records")
        certificates = output.pop("path_certificates")
        run.write(run.ROOT / "results/work/W154/coverage.json", {**output, "seconds": elapsed})
        run.write(run.ROOT / "results/work/W154/coverage_packets.json", records)
        run.write(run.ROOT / "results/work/W154/coverage_paths.json", certificates)
        print(json.dumps({key: output[key] for key in ("qualification", "summary", "by_period",
                                                        "upper_bound_settings_checked")}, indent=2))
    else:
        print(json.dumps(output))
    print(json.dumps({"stage": args.stage, "seconds": elapsed}))


if __name__ == "__main__":
    main()
