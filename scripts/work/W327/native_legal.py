"""Resolve capped exact shared-cycle fits and verify with a second traversal."""

from argparse import ArgumentParser
from itertools import combinations
from math import factorial
from random import Random
import subprocess

from audit import group_edges, literal_partitions, training_weights
from bench import BULK, OBJECTIVES, RESULTS, load, probabilities, save, score_matrices, sha, total_cpu, utc
from constrained import MODES, check_full_key, column_model, compatible, decision, holdout
from constrained import literal_graph, paths, vertices
from profiles import audit_prediction

INDICES = {"main": (0, 1, 5, 10), "flat": (1, 8)}


def native(bodies, weights, sizes, budget, checker=False):
    started = total_cpu()
    n = sum(w * k for w, k in sizes.items())
    triples, quads = (sizes.get(w, 0) for w in (3, 4))
    graph, visible = literal_graph(bodies, n) if checker else compatible(bodies, n)
    columns, hidden, prices = column_model(graph, visible, weights, sizes, checker, bodies)
    terminals = []
    for t in range(triples + 1):
        for q in range(quads + 1):
            slots = t * 3 + q * 4
            denominator = 6**t * 24**q * factorial(t) * factorial(q)
            terminals.append(factorial(slots) // denominator if slots <= len(hidden) else 0)
    lines = [
        [n, triples, quads, visible.bit_count(), len(columns)], list(vertices(visible)),
        [*prices.get(3, (0, 0)), *prices.get(4, (0, 0))], terminals,
    ]
    for block in columns:
        edges = list(vertices(block.pairs))
        lines.append([block.width, block.missing, *block.scores, len(block.labels), *block.labels, len(edges), *edges])
    stdin = "\n".join(" ".join(map(str, row)) for row in lines) + "\n"
    remaining = budget - (total_cpu() - started)
    if remaining <= 0:
        return {"status": "capped", "reason": "input_cpu"}
    child = subprocess.run(
        [str(BULK / "cover_native"), str(remaining), "reverse" if checker else "forward"],
        input=stdin, text=True, capture_output=True, check=True, timeout=max(30, 4 * remaining),
    )
    lines = child.stdout.splitlines()
    status, states, native_cpu, *exact = lines[0].split()
    if status != "complete" or total_cpu() - started > budget:
        return {"status": "capped", "reason": status, "states": int(states), "native_cpu": float(native_cpu)}
    count = int(exact[0])
    outcome = {"status": "complete", "count": count, "states": int(states), "native_cpu": float(native_cpu),
               "columns": len(columns), "edges_allowed": sum(g.bit_count() for g in graph) // 2,
               "visible": list(vertices(visible)), "cpu_seconds": total_cpu() - started}
    if not count:
        return outcome
    pairs = list(combinations(range(n), 2))
    outcome["entailed_observed_pairs"] = [list(pairs[int(j)]) for j in lines[2].split()]
    selected = {}
    for obj, points, plan in zip(OBJECTIVES, map(int, lines[1].split()), lines[3:], strict=True):
        available = iter(hidden)
        remaining = dict(sizes)
        groups = []
        for j in map(int, plan.split()):
            block = columns[j]
            groups.append(sorted((*block.labels, *(next(available) for _ in range(block.missing)))))
            remaining[block.width] -= 1
        for width, k in remaining.items():
            for _ in range(k):
                groups.append([next(available) for _ in range(width)])
        assert next(available, None) is None
        assert check_full_key(bodies, groups, n)
        table = dict(zip(pairs, weights[obj]))
        actual = sum(int(table[a, b]) for a, b in group_edges(groups))
        assert actual == points
        selected[obj] = {"score": points, "groups": sorted(groups)}
    outcome["selected"] = selected
    return outcome


def qualify():
    exhaustive = 0
    for i in range(32):
        sizes = {3: 1, 4: 1} if i % 2 else {3: 2}
        widths = tuple(w for w, k in sizes.items() for _ in range(k))
        n = sum(widths)
        rng = Random(32788000 + i)
        slots = rng.sample(range(n), n)
        pools = slots[:3], slots[3:]
        bodies = []
        for j in range(3):
            current = [0, 0]
            block = []
            for _ in range(i % 6 + j):
                u = rng.randrange(2)
                block.append(pools[u][current[u]])
                current[u] = (current[u] + 1) % widths[u]
            if j == 2 and i % 5 == 0:
                rng.shuffle(block)
            bodies.append(block)
        mappings = list(combinations(range(n), 2))
        visible = {g for body in bodies for g in body}
        model = {k: [rng.randint(-7, 7) if a in visible and b in visible else 0 for a, b in mappings]
                 for k in OBJECTIVES}
        all_parts = list(literal_partitions(n, widths))
        exhaustive += len(all_parts)
        allowed = [x for x in all_parts if check_full_key(bodies, x, n)]
        for reverse in (False, True):
            fit = native(bodies, model, sizes, 3, reverse)
            assert fit["status"] == "complete" and fit["count"] == len(allowed)
            if allowed:
                masks = [group_edges(g) for g in allowed]
                forced = set.intersection(*masks) & set(combinations(sorted(visible), 2))
                assert forced == set(map(tuple, fit["entailed_observed_pairs"]))
                for obj in OBJECTIVES:
                    w = dict(zip(mappings, model[obj]))
                    assert fit["selected"][obj]["score"] == max(sum(w[e] for e in p) for p in masks)
    return {"tiny_cases": 32, "literal_partitions": exhaustive}


def fit_cases():
    solved = {}
    for mode, indices in INDICES.items():
        train_path, _, cal_path, draw_path = paths(mode)
        train_docs = load(BULK / train_path)
        assert load(RESULTS / draw_path)["train_sha256"] == sha(BULK / train_path)
        cal = load(RESULTS / cal_path)
        model = cal["probabilities_other_then_same"] if mode == "main" else {
            k: probabilities(v).tolist() for k, v in cal["counts"].items()}
        fitted = []
        for i in indices:
            train = train_docs[i]
            assert train["index"] == i
            results = {}
            for reverse in (False, True):
                start = total_cpu()
                by_arm = {}
                for arm in MODES[mode]:
                    if total_cpu() - start >= 45:
                        by_arm[arm] = {"status": "capped", "not_run_after_packet_cap": True}
                        continue
                    bodies = train["arms"][arm]
                    scored = training_weights(bodies, model) if reverse else score_matrices(bodies, model)
                    remaining = 45 - (total_cpu() - start)
                    by_arm[arm] = native(bodies, scored, {3: 25, 4: 2}, remaining, reverse)
                results["reverse" if reverse else "forward"] = by_arm
            recovered = {
                arm: consistent(results["forward"][arm], results["reverse"][arm]) for arm in MODES[mode]
            }
            fitted.append({"index": i, "routes": results, "checked": recovered})
            print(mode, i, [(a, results["forward"][a].get("count", results["forward"][a]["status"]),
                              recovered[a]) for a in MODES[mode]], flush=True)
        solved[mode] = fitted
    return solved


def consistent(a, b):
    if a["status"] != "complete" or b["status"] != "complete":
        return False
    for key in ("count", "visible", "edges_allowed", "columns"):
        assert a[key] == b[key]
    if a["count"]:
        assert a["entailed_observed_pairs"] == b["entailed_observed_pairs"]
        for goal in OBJECTIVES:
            assert a["selected"][goal]["score"] == b["selected"][goal]["score"]
    return True


def combined():
    checked = load(RESULTS / "native_legal_fit.json")
    original = load(RESULTS / "constrained_fit.json")["fitted"]
    additions = []
    checked_common = 0
    for mode, results in checked["fitted"].items():
        for row in results:
            candidate = row["routes"]["forward"]
            old = original[mode][row["index"]]["arms"]
            for arm, can_use in row["checked"].items():
                if not can_use:
                    continue
                new = candidate[arm]
                if old[arm]["status"] == "complete":
                    assert consistent(old[arm], new)
                    if new["count"]:
                        assert new["selected"] == old[arm]["selected"]
                    checked_common += 1
                else:
                    old[arm] = new
                    additions.append([mode, row["index"], arm])
    selection = BULK / "native_legal_combined.json"
    save(selection, {"fitted": original})
    graded = holdout(selection)
    result = decision(graded)
    prediction = audit_prediction(original, graded)
    return {"closed_caps": additions, "checked_existing_cells": checked_common,
            "decision": result, "independent_prediction_replay": prediction}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("qualify", "fit", "combine"))
    phase = parser.parse_args().phase
    begin = utc()
    if phase == "qualify":
        data = qualify()
    elif phase == "fit":
        data = {"fitted": fit_cases()}
    else:
        data = combined()
    data.update(utc_started=begin, utc_finished=utc())
    save(RESULTS / f"native_legal_{phase}.json", data)
    if phase != "fit":
        print(data, flush=True)


if __name__ == "__main__":
    main()
