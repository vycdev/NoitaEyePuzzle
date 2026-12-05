"""Exact shared-cycle cover ranking over first-five synthetic ciphertext."""

from argparse import ArgumentParser
from dataclasses import dataclass
from functools import cache
from itertools import combinations
from math import comb, factorial
from time import process_time

import numpy as np

from audit import group_edges, literal_partitions, training_weights
from bench import BULK, N, OBJECTIVES, PAIR_ID, RESULTS, features, grade_arm, load
from bench import probabilities, save, score_matrices, sha, utc

MODES = {"main": ("visit", "renamed", "clock"),
         "flat": ("visit", "renamed", "clock", "shuffled")}


def vertices(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def projected_positions(bodies, n):
    blocks = []
    for body in bodies:
        pos = [[] for _ in range(n)]
        for t, x in enumerate(body):
            pos[x].append(t)
        blocks.append(pos)
    return blocks


def compatible(bodies, n):
    edges = np.array(list(combinations(range(n), 2)), dtype=np.int16)
    a, b = edges.T
    edge_id = PAIR_ID[a, b]
    canonical_first_a = np.zeros(len(a), dtype=bool)
    canonical_first_b = np.zeros(len(b), dtype=bool)
    coherent = np.full(len(a), True)
    observed = 0
    for row in bodies:
        counts = np.bincount(row, minlength=n)
        first = np.full(n, len(row), dtype=np.int16)
        for t, x in reversed(list(enumerate(row))):
            first[x] = t
            observed |= 1 << x
        gaps, _ = features(row)
        cross = gaps[edge_id].sum(axis=1)
        adjacent = np.maximum(0, counts[a] + counts[b] - 1)
        coherent &= cross == adjacent
        canonical_first_a |= first[a] < first[b]
        canonical_first_b |= first[b] < first[a]
    coherent &= ~(canonical_first_a & canonical_first_b)
    graph = [0] * n
    for x, y in edges[coherent].tolist():
        graph[x] |= 1 << y
        graph[y] |= 1 << x
    return graph, observed


def literal_graph(bodies, n):
    by_body = projected_positions(bodies, n)
    graph = [0] * n
    observed = 0
    for a in range(n):
        if any(sites[a] for sites in by_body):
            observed |= 1 << a
    for a, b in combinations(range(n), 2):
        leader = None
        for sites in by_body:
            direct = [flag for _, flag in sorted([(t, a) for t in sites[a]] + [(t, b) for t in sites[b]])]
            if direct:
                if leader is not None and leader != direct[0]:
                    break
                leader = direct[0]
                if any(c == d for c, d in zip(direct, direct[1:])):
                    break
        else:
            graph[a] |= 1 << b
            graph[b] |= 1 << a
    return graph, observed


def literal_legal(positions, block):
    projected = [
        [label for _, label in sorted((t, label) for label in block for t in at[label])]
        for at in positions
    ]
    longest = max(projected, key=len, default=[])
    order = list(dict.fromkeys(longest))
    order += sorted(set(block) - set(order))
    return all(all(g == order[t % len(order)] for t, g in enumerate(b)) for b in projected)


def check_full_key(bodies, partition, n):
    assert sorted(g for group in partition for g in group) == list(range(n))
    indexed = projected_positions(bodies, n)
    return all(literal_legal(indexed, b) for b in partition)


def observed_cliques(graph, available):
    def visit(run, support):
        while support:
            bit = support & -support
            support ^= bit
            a = bit.bit_length() - 1
            added = (*run, a)
            yield added
            if len(added) < 4:
                yield from visit(added, support & graph[a])
    yield from visit((), available)


@dataclass(frozen=True)
class Column:
    labels: tuple
    members: int
    width: int
    missing: int
    scores: tuple
    pairs: int


def column_model(graph, observed, weights, sizes, verifier=False, bodies=None):
    n = len(graph)
    hidden = [a for a in range(n) if not observed & (1 << a)]
    mapping = {pair: j for j, pair in enumerate(combinations(range(n), 2))}
    edge_score = {obj: dict(zip(mapping, weights[obj])) for obj in OBJECTIVES}
    for values in edge_score.values():
        for a in vertices(observed):
            assert len({values[min(a, b), max(a, b)] for b in hidden}) <= 1
        assert len({values[x] for x in combinations(hidden, 2)}) <= 1
    hidden_score = [int(edge_score[k][tuple(hidden[:2])]) if len(hidden) >= 2 else 0 for k in OBJECTIVES]
    price = {w: tuple(comb(w, 2) * q for q in hidden_score) for w in sizes}
    use = []
    literal = projected_positions(bodies, n) if verifier else None
    hidden_first = hidden[0] if hidden else None
    for block in observed_cliques(graph, observed):
        m = sum(1 << x for x in block)
        can_fill_missing = hidden_first is not None and (m & ~graph[hidden_first]) == 0
        e = sum(1 << mapping[p] for p in combinations(block, 2))
        for w in sizes:
            k = w - len(block)
            if k < 0 or k > len(hidden) or (k and not can_fill_missing):
                continue
            filled = sorted((*block, *hidden[:k]))
            if verifier:
                assert literal_legal(literal, filled)
            cost = tuple(sum(int(edge_score[obj][pair]) for pair in combinations(filled, 2))
                         for obj in OBJECTIVES)
            use.append(Column(block, m, w, k, cost, e))
    return sorted(use, key=lambda group: (group.width, group.labels)), hidden, price


@dataclass(frozen=True)
class Info:
    count: int
    scores: tuple
    paths: tuple
    common: int


EMPTY = Info(0, (), (), 0)


def solve(bodies, weights, sizes, seconds, verify=False):
    started = process_time()
    deadline = started + seconds
    n = sum(w * k for w, k in sizes.items())
    target = tuple(sizes[w] for w in sizes)
    width_id = {w: i for i, w in enumerate(sizes)}
    graph, visible = literal_graph(bodies, n) if verify else compatible(bodies, n)
    columns, hidden, hidden_price = column_model(graph, visible, weights, sizes, verify, bodies)
    by_label = [[] for _ in range(n)]
    for j, candidate in enumerate(columns):
        for a in candidate.labels:
            by_label[a].append(j)
    visits = 0

    @cache
    def cover(mask, widths):
        nonlocal visits
        visits += 1
        if process_time() > deadline:
            raise TimeoutError("cover CPU cap")
        hidden_left = sum(w * k for w, k in zip(sizes, widths)) - mask.bit_count()
        if hidden_left < 0 or hidden_left > len(hidden):
            return EMPTY
        if not mask:
            total = factorial(hidden_left)
            for w, k in zip(sizes, widths):
                total //= factorial(w)**k * factorial(k)
            val = tuple(sum(hidden_price[w][obj] * k for w, k in zip(sizes, widths))
                        for obj in range(len(OBJECTIVES)))
            return Info(total, val, ((), ()), 0)

        def admissible(j):
            c = columns[j]
            return widths[width_id[c.width]] and not (c.members & ~mask) and c.missing <= hidden_left

        pivots = list(vertices(mask))
        if verify:
            pivots.reverse()
        current = None
        for a in pivots:
            viable = [j for j in by_label[a] if admissible(j)]
            if not viable:
                return EMPTY
            if current is None or len(viable) < len(current):
                current = viable
        total = 0
        best = [None] * len(OBJECTIVES)
        route = [None] * len(OBJECTIVES)
        common = None
        for j in current:
            column = columns[j]
            left = list(widths)
            left[width_id[column.width]] -= 1
            child = cover(mask ^ column.members, tuple(left))
            if child.count == 0:
                continue
            total += comb(hidden_left, column.missing) * child.count
            always = child.common | column.pairs
            common = always if common is None else common & always
            for obj in range(len(OBJECTIVES)):
                value = child.scores[obj] + column.scores[obj]
                if best[obj] is None or value > best[obj]:
                    best[obj] = value
                    route[obj] = (j, *child.paths[obj])
        if not total:
            return EMPTY
        return Info(total, tuple(best), tuple(route), common)

    try:
        optimum = cover(visible, target)
    except TimeoutError:
        cover.cache_clear()
        return {"status": "capped", "states": visits, "visible": visible.bit_count(),
                "columns": len(columns), "cpu_seconds": process_time() - started}

    output = {"status": "complete", "count": optimum.count, "states": visits, "columns": len(columns),
              "edges_allowed": sum(g.bit_count() for g in graph) // 2, "visible": list(vertices(visible)),
              "zero_column_pivots": [a for a in vertices(visible) if not by_label[a]]}
    if optimum.count:
        selected = {}
        for obj_index, obj in enumerate(OBJECTIVES):
            ghosts = iter(hidden)
            partition = []
            remaining = dict(sizes)
            for j in optimum.paths[obj_index]:
                block = columns[j]
                missing = [next(ghosts) for _ in range(block.missing)]
                partition.append(sorted((*block.labels, *missing)))
                remaining[block.width] -= 1
            for width, k in remaining.items():
                for _ in range(k):
                    partition.append([next(ghosts) for _ in range(width)])
            assert next(ghosts, None) is None
            assert check_full_key(bodies, partition, n)
            selected[obj] = {"score": optimum.scores[obj_index], "groups": sorted(partition)}
        pair_menu = list(combinations(range(n), 2))
        output["entailed_observed_pairs"] = [pair_menu[j] for j in vertices(optimum.common)]
        output["selected"] = selected
    output["cpu_seconds"] = process_time() - started
    cover.cache_clear()
    return output


def tiny_control():
    from random import Random

    cases = 0
    checked = 0
    for i in range(72):
        widths = (3, 3) if i % 2 == 0 else (3, 4)
        n = sum(widths)
        rng = Random(32786000 + i)
        draw = rng.sample(range(n), n)
        pools = (draw[:3], draw[3:])
        bodies = []
        for j in range(3):
            visits = [rng.randrange(2) for _ in range((1 if i % 3 == 0 else 4) + j)]
            cursors = [0, 0]
            row = []
            for x in visits:
                row.append(pools[x][cursors[x]])
                cursors[x] = (cursors[x] + 1) % widths[x]
            if i % 4 == 2 and j == 2:
                rng.shuffle(row)
            bodies.append(row)
        pair_set = list(combinations(range(n), 2))
        observed = set(g for body in bodies for g in body)
        weights = {obj: [rng.randint(-5, 5) if a in observed and b in observed else 0 for a, b in pair_set]
                   for obj in OBJECTIVES}
        counts = {w: widths.count(w) for w in sorted(set(widths))}
        possible = list(literal_partitions(n, widths))
        checked += len(possible)
        valid = [p for p in possible if check_full_key(bodies, p, n)]
        results = [solve(bodies, weights, counts, 3, v) for v in (False, True)]
        for answer in results:
            assert answer["status"] == "complete" and answer["count"] == len(valid)
            if valid:
                edges = [group_edges(p) for p in valid]
                forced = set.intersection(*edges) & set(combinations(sorted(observed), 2))
                assert forced == set(answer["entailed_observed_pairs"])
                for key in OBJECTIVES:
                    w = dict(zip(pair_set, weights[key]))
                    score = max(sum(w[e] for e in p) for p in edges)
                    assert answer["selected"][key]["score"] == score
        cases += 1
    return {"tiny_cases": cases, "literal_partitions": checked}


def paths(mode):
    if mode == "main":
        return ("train.json", "held_and_truth.json", "calibration.json", "draw.json")
    return ("flat_train.json", "flat_held.json", "flat_calibration.json", "flat_draw.json")


def assemble(mode, audit=False):
    train_path, hold_path, cal_path, draw_path = paths(mode)
    draw = load(RESULTS / draw_path)
    assert sha(BULK / train_path) == draw["train_sha256"]
    assert sha(BULK / hold_path) == draw["held_sha256"]
    cal = load(RESULTS / cal_path)
    model = cal["probabilities_other_then_same"] if mode == "main" else {
        k: probabilities(v).tolist() for k, v in cal["counts"].items()}
    training = load(BULK / train_path)[:12]
    holds = load(BULK / hold_path)[:12]
    menus = MODES[mode]
    records = []
    for train, held in zip(training, holds, strict=True):
        assert train["index"] == held["index"]
        batch_start = process_time()
        fitted = {}
        for arm in menus:
            if process_time() - batch_start >= 45.0:
                fitted[arm] = {"status": "capped", "not_run_after_packet_cap": True}
                continue
            bodies = train["arms"][arm]
            weights = training_weights(bodies, model) if audit else score_matrices(bodies, model)
            remaining = 45.0 - (process_time() - batch_start)
            solved = (solve(bodies, weights, {3: 25, 4: 2}, remaining, audit) if remaining > 0 else
                      {"status": "capped", "not_run_after_packet_cap": True})
            fitted[arm] = solved
        records.append({"index": train["index"], "arms": fitted, "cpu_seconds": process_time() - batch_start})
        print("constrained", mode, "replay" if audit else "fit", train["index"],
              [(arm, record.get("count", record["status"])) for arm, record in fitted.items()], flush=True)
    return records


def holdout(path):
    solutions = load(path)
    output = {}
    for mode, fitted in solutions["fitted"].items():
        train_path, hold_path, cal_path, _ = paths(mode)
        cal = load(RESULTS / cal_path)
        model = cal["probabilities_other_then_same"] if mode == "main" else {
            k: probabilities(v).tolist() for k, v in cal["counts"].items()}
        truth_docs = load(BULK / hold_path)[:12]
        rows = []
        for fit, doc, train in zip(fitted, truth_docs, load(BULK / train_path)[:12], strict=True):
            assert fit["index"] == doc["index"]
            row = {}
            for arm, result in fit["arms"].items():
                if result["status"] != "complete" or not result["count"]:
                    row[arm] = {"status": result["status"], "complete_partition": False}
                    continue
                members = result["selected"]
                hold = doc["arms"][arm]
                truth = doc["truth"][arm][5:]
                legal = {obj: sum(check_full_key([b], answer["groups"], N) for b in hold)
                         for obj, answer in members.items()}
                transferred = {obj: sum(check_full_key([*train["arms"][arm], b], answer["groups"], N)
                                        for b in hold) for obj, answer in members.items()}
                first_truth = group_edges(doc["truth"][arm][0])
                inferred = set(map(tuple, result["entailed_observed_pairs"]))
                row[arm] = {"status": "complete", "complete_partition": True, "cover_count": result["count"],
                            "visible_labels": len(result["visible"]),
                            "true_visible_edges": sum(set(pair) <= set(result["visible"]) for pair in first_truth),
                            "entailed_observed_edges": len(inferred),
                            "entailed_correct": len(inferred & first_truth),
                            "individually_legal_held_bodies": legal, "shared_reset_held_bodies": transferred,
                            "metrics": grade_arm(members, hold, truth, model)}
            rows.append(row)
        output[mode] = rows
    return output


def compare_guards(truth, alt):
    checked = {"status": 0, "complete": 0, "objectives": 0, "caps": 0}
    for style in MODES:
        for main, replay in zip(truth[style], alt[style], strict=True):
            assert main["index"] == replay["index"]
            for arm in MODES[style]:
                g, r = main["arms"][arm], replay["arms"][arm]
                checked["status"] += 1
                if g["status"] != "complete" or r["status"] != "complete":
                    checked["caps"] += 1
                    continue
                assert all(g[k] == r[k] for k in ("count", "visible", "columns", "edges_allowed"))
                checked["complete"] += 1
                if g["count"]:
                    assert g["entailed_observed_pairs"] == [list(pair) for pair in r["entailed_observed_pairs"]]
                    for obj in OBJECTIVES:
                        assert g["selected"][obj]["score"] == r["selected"][obj]["score"]
                        checked["objectives"] += 1
    return checked


def decision(records):
    positive = []
    null_flags = {}
    closed = discarded = 0
    for cohort, rows in records.items():
        for row in rows:
            for arm, result in row.items():
                if result["status"] != "complete":
                    discarded += 1
                    continue
                if not result["complete_partition"]:
                    closed += 1
                    if arm == "visit":
                        discarded += 1
                    continue
                m = result["metrics"]
                diff = m["gap"]["f1"] - m["marginal"]["f1"]
                won = m["gap"]["loss"] < m["marginal"]["loss"]
                if arm == "visit":
                    positive.append((m["gap"]["f1"], m["marginal"]["f1"], won))
                else:
                    name = f"{cohort}_{arm}"
                    null_flags[name] = null_flags.get(name, 0) + int(won and diff >= .10)
    result = {"closed_infeasible": closed, "missing_or_capped": discarded, "complete_plants": len(positive),
              "null_flags": null_flags}
    if positive:
        med = np.median(np.asarray([p[:2] for p in positive]), axis=0)
        wins = sum(r[2] for r in positive)
        delta = float(med[0] - med[1])
        result.update({"median_f1_gap_and_marginal": med.tolist(), "median_f1_delta": delta,
                       "lower_held_loss": int(wins),
                       "passed": len(positive) == 24 and not discarded and delta >= .10 and wins >= 18
                       and max(null_flags.values(), default=0) <= 2})
    return result


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("qualify", "fit", "grade", "audit"))
    phase = parser.parse_args().phase
    start = utc()
    out = RESULTS / "constrained_fit.json"
    if phase == "qualify":
        receipt = tiny_control()
        save(RESULTS / "constrained_qualify.json", {"utc": start, **receipt})
    elif phase == "fit":
        solved = {k: assemble(k) for k in MODES}
        save(out, {"utc_started": start, "utc_finished": utc(), "fitted": solved})
    elif phase == "grade":
        grade = holdout(out)
        receipt = decision(grade)
        save(RESULTS / "constrained_grade.json", {"utc_started": start, "selection_sha256": sha(out),
                                                 "decision": receipt, "graded": grade})
        print(receipt)
    else:
        fitted = load(out)["fitted"]
        replay = {k: assemble(k, audit=True) for k in MODES}
        receipt = compare_guards(fitted, replay)
        from flat_audit import replay_metrics
        grade = load(RESULTS / "constrained_grade.json")
        checked = 0
        for mode, solved in fitted.items():
            train_path, hold_path, cal_path, _ = paths(mode)
            c = load(RESULTS / cal_path)
            distributions = c["probabilities_other_then_same"] if mode == "main" else {
                k: probabilities(v).tolist() for k, v in c["counts"].items()}
            cases = zip(solved, grade["graded"][mode], load(BULK / train_path)[:12],
                        load(BULK / hold_path)[:12], strict=True)
            for pick, result, train, truth in cases:
                for arm, comparison in result.items():
                    if not comparison["complete_partition"]:
                        continue
                    held = list(zip(truth["arms"][arm], truth["truth"][arm][5:], strict=True))
                    checked += replay_metrics(train["arms"][arm], held, pick["arms"][arm]["selected"],
                                              comparison["metrics"], distributions)
        assert decision(grade["graded"]) == grade["decision"]
        receipt["held_gaps_checked"] = checked
        save(RESULTS / "constrained_audit.json", {"utc_started": start, "utc_finished": utc(), **receipt})
        print(receipt)


if __name__ == "__main__":
    main()
