"""Evaluate the sealed W154 registrations and replay every equality graph."""

import json
import random
import signal
from collections import Counter, defaultdict
from itertools import combinations, product
from time import perf_counter

import register as run
from scripts.work.W103.replay import (connected_components, graph, reencode,
                                     shortest_path, wire_by_source_slot)


TRUTH_INDEX = 0


def geometry():
    return tuple((left, right, width)
                 for width in range(12, 24)
                 for left, right in product(range(min(12, 27 - width)), repeat=2))


def relations(window):
    """Equality relation represented as pairs of positions, independent of symbol names."""
    by_value = defaultdict(list)
    for position, symbol in enumerate(window):
        by_value[symbol].append(position)
    pairs = tuple(sorted(pair for group in by_value.values() for pair in combinations(group, 2)))
    return pairs, sum(len(group) > 1 for group in by_value.values())


def candidate_list(anchor, receiver, windows, min_types=2):
    relations_by_row = [{(start, width): relations(row[start:start + width])
                         for start, width in {(window[column], window[-1]) for window in windows}}
                        for column, row in enumerate((anchor, receiver))]
    hits = [(relations_by_row[0][a, n][1], [a, b, n]) for a, b, n in windows
            if relations_by_row[0][a, n][1] >= min_types
            and relations_by_row[0][a, n] == relations_by_row[1][b, n]]
    return sorted(hits, key=lambda match: (-match[0], -match[1][-1], match[1]))


def within(window, master):
    if window is None:
        return False
    a, b, n = window
    left, right, width = master
    return b - a == right - left and left <= a and a + n <= left + width


def coordinate_graph(rows, periods, windows, chart):
    wires = [wire_by_source_slot(row, period) for row, period in zip(rows, periods)]
    edge_sets = []
    mismatch_counts = []
    for receiver, window in enumerate(windows, 1):
        edges = set()
        mismatches = 0 if window else None
        if window:
            a, b, n = window
            for i, j in zip(range(a, a + n), range(b, b + n)):
                aligned = [(wires[0][i, axis], wires[receiver][j, axis]) for axis in range(3)]
                edges.update(tuple(sorted(pair)) for pair in aligned)
                left, right = zip(*aligned)
                mismatches += tuple(chart[label][axis] for label, axis in left) != tuple(
                    chart[label][axis] for label, axis in right)
        edge_sets.append(edges)
        mismatch_counts.append(mismatches)
    return edge_sets, mismatch_counts


def graph_summary(edges):
    classes = connected_components(graph(edges))
    by_signature = defaultdict(list)
    for label in range(83):
        by_signature[tuple(classes[label, axis] for axis in range(3))].append(label)
    pairs = sorted(list(pair) for labels in by_signature.values() for pair in combinations(labels, 2))
    return {"classes": len(set(classes.values())), "colliding_labels": pairs, "rejected": bool(pairs)}


def witnesses(edge_sets, statuses):
    """Check all added settings and retain one collision certificate for each."""
    first, second, union = statuses
    if first["rejected"] or not union["rejected"]:
        return None
    left, right = union["colliding_labels"][0]
    neighbors = graph(edge_sets)
    paths = []
    for axis in range(3):
        nodes = shortest_path(neighbors, (left, axis), (right, axis))
        assert nodes[0] == (left, axis) and nodes[-1] == (right, axis)
        edges = [tuple(sorted(pair)) for pair in zip(nodes, nodes[1:])]
        memberships = [[index for index, edge_set in enumerate(edge_sets, 1) if edge in edge_set]
                       for edge in edges]
        assert all(memberships)
        paths.append({"nodes": nodes, "edge_rows": memberships})
    membership = [rows for path in paths for rows in path["edge_rows"]]
    assert [2] in membership
    if not second["rejected"]:
        assert [1] in membership
    return {"pair": [left, right], "strict_union_only": not second["rejected"], "paths": paths}


def replay_scores(rows, windows, chart, periods_menu=run.SETTINGS, expected=None):
    if expected is not None:
        assert len(expected) == len(periods_menu)
    checks = []
    paths = []
    for i, periods in enumerate(periods_menu):
        edge_sets, mismatches = coordinate_graph(rows, periods, windows, chart)
        stages = [graph_summary(edges) for edges in (edge_sets[:1], edge_sets[1:], edge_sets)]
        if expected is not None:
            assert stages == expected[i]
        proof = witnesses(edge_sets, stages)
        if proof:
            paths.append({"tuple_index": i, **proof})
        checks.append({"mismatches": mismatches,
                       "reject": [stage["rejected"] for stage in stages],
                       "collision_counts": [len(stage["colliding_labels"]) for stage in stages]})
    return checks, paths


def plant_replay(rows, truth, tracts):
    seed = truth["seed"]
    source = tuple(tuple(map(tuple, row)) for row in truth["source"])
    chart = list(map(tuple, truth["chart"]))
    bank = list(map(tuple, truth["bank"]))
    periods = tuple(truth["periods"])
    cube = [(a, b, c) for a, b, c in product(range(5), repeat=3)]
    assert len(set(chart)) == len(chart) == 83 and set(chart) <= set(cube)
    assert len(set(bank)) == len(bank) == 27 and set(bank) <= set(cube)
    assert set().union(*map(set, source)) <= set(bank)
    assert tuple(reencode(row, period, chart) for row, period in zip(source, periods)) == tuple(
        map(tuple, rows))
    for row, period, expected in zip(rows, periods, source):
        wiring = wire_by_source_slot(row, period)
        obtained = [tuple(chart[label][axis] for label, axis in (wiring[i, a] for a in range(3)))
                    for i in range(len(row))]
        assert tuple(obtained) == expected

    rng = random.Random(seed)
    assert bank == rng.sample(cube, 27)
    base = [[bank[rng.randrange(27)] for _ in row] for row in rows]
    absent = truth["noncopy_row"]
    if absent is None:
        assert truth["arm"] == "two" and truth["match"] is None
        a, b, c = run.prior.make_plant(seed, tracts)
        assert tuple(map(tuple, a)) == source and b == chart and c == tuple(map(tuple, rows))
    else:
        assert truth["arm"] == "one" and absent == 2 - (seed - run.SEEDS.start) % 2

    for receiver, (a, b, n) in enumerate(tracts, 1):
        anchor = source[0][a:a + n]
        tract = source[receiver][b:b + n]
        assert list(source[receiver][:b]) == base[receiver][:b]
        assert list(source[receiver][b + n:]) == base[receiver][b + n:]
        if receiver != absent:
            assert anchor == tract
            continue
        rng = random.Random(seed + 100000)
        goal = len(relations(anchor)[0])
        legal = []
        for attempt in range(1, 65):
            draw = tuple(bank[rng.randrange(27)] for _ in anchor)
            count = len(relations(draw)[0])
            if draw != anchor:
                legal.append((abs(count - goal), attempt, count, draw))
                if abs(count - goal) <= 1:
                    break
        delta, _, count, best = min(legal)
        assert best == tract and truth["match"] == {"draws": attempt, "target_pairs": goal,
                                                    "actual_pairs": count}
        assert delta == abs(count - goal)
    return chart


def describe(checks):
    stages = ("row1", "row2", "union")
    return {stage: [i for i, case in enumerate(checks) if not case["reject"][j]]
            for j, stage in enumerate(stages)}


def update(tally, status, new):
    survived = status["union"]
    tally["true_survived"] += TRUTH_INDEX in survived
    tally["informative"] += 0 < len(survived) < len(run.SETTINGS)
    tally["unique_survivor"] += len(survived) == 1
    tally["unique_true"] += survived == [TRUTH_INDEX]
    tally["all_rejected"] += not survived
    tally["any_new_rival"] += bool(new)
    tally["new_and_true"] += bool(new) and TRUTH_INDEX in survived


def row_rivals_added(status):
    return [i for i in status["row1"] if i != TRUTH_INDEX and i not in status["union"]]


def main():
    signal.alarm(300)
    started = perf_counter()
    public_path = run.WORK / "public.json"
    private_path = run.WORK / "answers.json"
    proposed_path = run.WORK / "registrations.json"
    scored_path = run.WORK / "closure.json"
    frozen = run.read(proposed_path)
    scored = run.read(scored_path)
    assert frozen["protocol_sha256"] == scored["protocol_sha256"] == run.protocol_pin()
    assert frozen["public_sha256"] == run.digest(public_path)
    assert scored["registrations_sha256"] == run.digest(proposed_path)
    assert scored["period_menu"] == list(map(list, run.SETTINGS))

    layout = run.read(run.LAYOUT)["layout"]["selected"]
    tracts = layout["tracts"]
    windows = geometry()
    assert len(windows) == frozen["menu_per_row"]
    oracle = [min((window for window in windows if within(window, tract)),
                  key=lambda window: (-window[2], window)) for tract in tracts]
    comparators = [("longest", oracle)] + [(f"W103_menu_{i}", w) for i, w in layout["menu"]]
    tallies = {arm: Counter() for arm in ("two", "one")}
    oracle_tallies = {name: {arm: Counter() for arm in tallies} for name, _ in comparators}
    rows_evaluated = {arm: [Counter(), Counter()] for arm in tallies}
    records = []
    proofs = []
    stages_replayed = 0

    paired = [(seed, arm) for seed in run.SEEDS for arm in ("two", "one")]
    random.Random(run.ORDER_SEED).shuffle(paired)
    public = run.read(public_path)
    private = run.read(private_path)
    assert len(public) == len(private) == len(frozen["packets"]) == len(scored["packets"]) == len(paired)
    for i, (packet, truth, proposal, result, pair) in enumerate(
            zip(public, private, frozen["packets"], scored["packets"], paired)):
        assert i == packet["id"] == truth["id"] == proposal["id"] == result["id"]
        assert (truth["seed"], truth["arm"]) == pair
        rows = packet["rows"]
        chart = plant_replay(rows, truth, tracts)
        arm = truth["arm"]
        tally = tallies[arm]
        tally["packets"] += 1
        if truth["match"]:
            gap = abs(truth["match"]["target_pairs"] - truth["match"]["actual_pairs"])
            tally["unmatched"] += gap > 1
            tally["match_within_one"] += gap <= 1

        selected = []
        correct = []
        opportunities = []
        for n, (receiver, registration, tract) in enumerate(zip(rows[1:], proposal["rows"], tracts), 1):
            hits = candidate_list(rows[0], receiver, windows)
            assert registration["count"] == len(hits)
            best = hits[0] if hits else None
            assert registration["best"] == (list(best) if best is not None else None)
            choice = best[1] if best is not None else None
            source_copy = n != truth["noncopy_row"]
            possible = sum(within(w, tract) and source_copy for _, w in hits)
            aligned = within(choice, tract) and source_copy
            tally_row = rows_evaluated[arm][n - 1]
            tally_row["exists"] += bool(hits)
            tally_row["candidates"] += len(hits)
            tally_row["correct"] += aligned
            tally_row["has_correct_candidate"] += possible > 0
            tally_row["correct_candidates"] += possible
            selected.append(choice)
            correct.append(aligned)
            opportunities.append(possible)
        tally["both_selected"] += all(selected)
        tally["dual_possible"] += all(opportunities)
        tally["dual_correct"] += all(correct)

        checks, paths = replay_scores(rows, selected, chart, expected=result["stages"])
        stages_replayed += 3 * len(run.SETTINGS)
        proofs.extend({"id": i, "scope": "selected", **proof} for proof in paths)
        status = describe(checks)
        new = row_rivals_added(status)
        update(tally, status, new)
        tally["strict_union_only"] += any(p["strict_union_only"] for p in paths)
        qualified = all(correct) and TRUTH_INDEX in status["union"] and bool(new)
        tally["qualifies"] += qualified
        tally["two_copy_oracle_rank_lost"] += all(opportunities) and not all(correct)
        for n, (is_correct, chosen, mismatches) in enumerate(zip(correct, selected, checks[0]["mismatches"])):
            if is_correct:
                assert mismatches == 0
                tally["correct_tract_checks"] += 1
                tally["correct_tract_true_exclusions"] += checks[0]["reject"][n]
            elif chosen is not None and mismatches == 0:
                rows_evaluated[arm][n]["unplanted_literal_match"] += 1
        if all(correct):
            tally["correct_tract_checks"] += 1
            tally["correct_tract_true_exclusions"] += checks[0]["reject"][2]

        oracle_states = {}
        for name, spans in comparators:
            audit, paths = replay_scores(rows, spans, chart)
            stages_replayed += 3 * len(run.SETTINGS)
            proofs.extend({"id": i, "scope": name, **proof} for proof in paths)
            observed = describe(audit)
            oracle_states[name] = observed
            if arm == "two":
                assert TRUTH_INDEX in observed["union"] and audit[0]["mismatches"] == [0, 0]
            update(oracle_tallies[name][arm], observed, row_rivals_added(observed))
        records.append({"id": i, "seed": truth["seed"], "arm": arm, "noncopy_row": truth["noncopy_row"],
                        "match": truth["match"], "hits": [row["count"] for row in proposal["rows"]],
                        "selected": selected, "correct_candidates": opportunities,
                        "correct": correct, "checks": checks, "status": status, "qualifies": qualified,
                        "oracles": oracle_states})

    success = (tallies["two"]["qualifies"] >= 12 and tallies["one"]["informative"] <= 2
               and not sum(tally["correct_tract_true_exclusions"] for tally in tallies.values()))
    if tallies["one"]["unmatched"]:
        verdict = "UNCLEAR"
    elif success:
        verdict = "TOOL"
    elif not tallies["two"]["qualifies"]:
        verdict = "NOTHING"
    else:
        verdict = "UNCLEAR"
    out = {"verdict": verdict, "window_menu_per_receiver": len(windows), "period_menu": run.SETTINGS,
           "oracle_windows": dict(comparators), "tallies": tallies, "receiver_counts": rows_evaluated,
           "oracle_tallies": oracle_tallies, "records": records, "path_certificates": proofs,
           "stages_replayed": stages_replayed, "source_positions_reencoded": len(records) * 78,
           "pins": {path.name: run.digest(path) for path in
                    (public_path, private_path, proposed_path, scored_path, run.LAYOUT,
                     run.ROOT / "scripts/work/W154/register.py", run.ROOT / "scripts/work/W154/replay.py")},
           "protocol_sha256": run.protocol_pin(), "seconds": perf_counter() - started}
    run.write(run.ROOT / "results/work/W154/primary.json", out)
    print(json.dumps({key: out[key] for key in ("verdict", "tallies", "receiver_counts", "oracle_tallies",
                                                "stages_replayed", "seconds")}, indent=2))


if __name__ == "__main__":
    main()
