"""Exhaustive tiny physical controls and an independently enumerated obstruction."""

import argparse
import json
import random
from itertools import permutations, product
from time import monotonic, process_time

from graph import Graph, RESULTS, components, projected_coloring, run_graph, split_runs
from lift import collect_factors, make_bridges, path_colors, replay_physical_maps
from native import compile_solver, solve_many

WORDS = tuple(word for width in (1, 2, 3) for word in product((1, 2), repeat=width))
ORACLE_WORDS = (
    ((1, 1, 1), (1, 1, 1)),
    ((1, 2, 1), (1, 2, 1)),
    ((1, 2, 1), (2, 1, 2)),
    ((1, 1, 2), (2, 2, 1)),
)


def pattern(values):
    names = {}
    return tuple(names.setdefault(value, len(names)) for value in values)


def physical_outputs(word, ops, reset):
    deck = reset
    result = []
    for label in word:
        deck = tuple(deck[i] for i in ops[label - 1])
        result.append(deck[0])
    return tuple(result)


def tiny_case(word_pair, output, limit):
    left, right = word_pair
    observed = ((left, (None, *output[:len(left)])), (right, (None, *output[len(left):])))
    graph, _ = run_graph(observed, range(limit))
    return graph


def exhaust_permutations(limit, normalize=True):
    perms = tuple(permutations(range(limit)))
    legal = {(left, right): set() for left, right in product(WORDS, repeat=2)}
    for first, second in product(perms, repeat=2):
        reset_choices = (perms[0], tuple(range(1, limit)) + (0,))
        traces = {word: tuple(physical_outputs(word, (first, second), r) for r in reset_choices)
                  for word in WORDS}
        for (left, right), distinct in legal.items():
            for a, b in product(traces[left], traces[right]):
                distinct.add(pattern(a + b) if normalize else a + b)
    return legal, len(perms) ** 2 * len(WORDS) ** 2 * 4


def oracle_patterns(word_pair, limit):
    """Simulate forward moves, then independently rename the second body's cards."""
    layouts = tuple(permutations(range(limit)))

    def trace(word, forward):
        position_by_card = list(range(limit))
        outputs = []
        for op in word:
            position_by_card = [forward[op - 1][p] for p in position_by_card]
            outputs.append(position_by_card.index(0))
        return tuple(outputs)

    literal = {}
    for moves in product(layouts, repeat=2):
        a = trace(word_pair[0], moves)
        b = trace(word_pair[1], moves)
        literal.setdefault(a, set()).add(b)
    return {pattern(a + tuple(reset[b] for b in seq))
            for a, traces in literal.items() for seq in traces for reset in layouts}


def partitions(size, limit, prefix=(0,)):
    if len(prefix) == size:
        yield prefix
        return
    for c in range(min(limit, max(prefix) + 2)):
        yield from partitions(size, limit, (*prefix, c))


def mixed_cycle_graph():
    edges = (
        (1, 1, 2), (2, 1, 1), (3, 1, 4), (4, 1, 5), (5, 1, 3),
        (1, 2, 6), (2, 2, 7), (3, 3, 6), (4, 3, 7), (5, 3, 8),
        (0, 4, 1), (0, 5, 3),
    )
    return Graph(tuple(range(9)), (6, 7, 8), 0, edges)


def mixed_cycle_control():
    graph = mixed_cycle_graph()
    edges = graph.edges
    colors, projection = projected_coloring(graph)
    assert projection["all_colors"] == 3 and projection["first_entry_transition_conflicts"] > 0
    assert colors[1] != colors[2] and len({colors[x] for x in (3, 4, 5)}) == 3
    expected = []
    for limit in (3, 4, 5):
        total = accepted = 0
        pairs = [(a, b, x, y) for a, label, b in edges for x, g, y in edges if label == g]
        for site_colors in partitions(6, limit):
            total += 1
            c = (*site_colors, 0, 1, 2)
            accepted += all((c[a] == c[x]) == (c[b] == c[y]) for a, b, x, y in pairs)
        expected.append({"limit": limit, "partitions": total, "witnesses": accepted})
    assert [row["witnesses"] for row in expected[:2]] == [0, 0]
    assert expected[-1]["witnesses"] > 0
    native = solve_many([(graph, k, {}) for k in (3, 4, 5)], "exact", 3, 1, 19300)
    assert [receipt["status"] for _, receipt in native] == ["EMPTY", "EMPTY", "SAT"]
    damaged = native[-1][0].copy()
    damaged[2] = damaged[1]
    try:
        graph.check(damaged, 5)
    except AssertionError:
        rejected = True
    else:
        rejected = False
    assert rejected
    return {"projection": projection, "enumeration": expected, "native": [r for _, r in native],
            "arcs": edges, "rejected_corrupt_witness": rejected}


def bridge_checks():
    rng = random.Random(19304)
    layouts = {
        "leading": ((3, 1, 2, 1), (1, 2, 2)),
        "consecutive": ((1, 3, 4, 2, 1), (1, 2, 2)),
        "trailing": ((1, 2, 1, 3), (2, 1, 2)),
        "absent": ((1, 2, 1, 1), (1, 2, 2)),
    }
    stats = {}
    for shape, words in layouts.items():
        observations = cuts = largest = 0
        labels = sorted(set().union(*words))
        for limit in (3, 4):
            for _ in range(16):
                ops = {g: rng.sample(range(limit), limit) for g in labels}
                resets = [rng.sample(range(limit), limit) for _ in words]
                rows = tuple(physical_outputs(w, {g - 1: op for g, op in ops.items()}, r)
                             for w, r in zip(words, resets))
                cards = tuple(sorted(set().union(*rows)))
                full_graph, _ = run_graph(tuple((w, (None, *r)) for w, r in zip(words, rows)), cards)
                assert full_graph is not None
                runs = split_runs(words, rows)
                factor_data = []
                cases = []
                running_resets = {}
                for p, (word, reset) in enumerate(zip(words, resets)):
                    deck = reset
                    running_resets[p, 0] = deck
                    for t, g in enumerate(word, 1):
                        deck = [deck[j] for j in ops[g]]
                        running_resets[p, t] = deck
                for group in components(runs):
                    suite = [runs[i] for i in group]
                    for run in suite:
                        deck = running_resets[run.panel, run.cut]
                        if run.observed[0] is not None:
                            assert deck[0] == run.observed[0]
                        assert physical_outputs(run.word, {g - 1: o for g, o in ops.items()}, deck) == run.observed[1:]
                    graph, base = run_graph(tuple((r.word, r.observed) for r in suite), cards)
                    assert graph is not None
                    cases.append((graph, limit, {}))
                    factor_data.append((suite, graph, base))
                combined = solve_many(cases, "exact", 3, 1, 19304)
                assert all(colors is not None for colors, _ in combined)
                largest = max(largest, *(len(g.vertices) for g, _, _ in cases))
                shared, resets_by_run = collect_factors(
                    [(*a, c) for a, (c, _) in zip(factor_data, combined)], limit)
                operations, replaced, count = make_bridges(words, rows, cards, shared, resets_by_run, limit)
                cuts += count
                observations += replay_physical_maps(words, rows, cards, operations, replaced)
                positions = path_colors(words, rows, cards, operations, replaced)
                assert len(positions) == sum(t + 1 for w in words for t in range(1, len(w) + 1))
        stats[shape] = {"cases": 32, "bridges": cuts, "observations": observations, "largest_factor": largest}
    return stats


def literal_audit():
    wall = monotonic()
    start = process_time()
    initial = json.loads((RESULTS / "controls.json").read_text())
    counts = {}
    for limit in (3, 4):
        legal, original = exhaust_permutations(limit, normalize=False)
        canonical = sum(len({pattern(obs) for obs in choices}) for choices in legal.values())
        assert canonical == initial["exhaustive"][str(limit)]["deduplicated_legal"]
        replayed = 0
        native_cpu = 0
        for pair, observations in legal.items():
            cases = [(tiny_case(pair, obs, limit), limit, {}) for obs in sorted(observations)]
            assert all(graph is not None for graph, _, _ in cases)
            results = solve_many(cases, "exact", 3, 1, 19300)
            assert all(receipt["status"] == "SAT" for _, receipt in results)
            replayed += len(results)
            native_cpu += sum(receipt["native_cpu"] for _, receipt in results)
        counts[limit] = {"physical_cases": original, "distinct_literal_outputs": replayed,
                         "globally_renamed_patterns": canonical, "native_cpu": native_cpu}
        print(limit, counts[limit], flush=True)
    receipt = {"literal_audit": counts, "python_cpu_seconds": process_time() - start,
               "elapsed_seconds": monotonic() - wall}
    (RESULTS / "literal_controls.json").write_text(json.dumps(receipt, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--requalify", action="store_true")
    parser.add_argument("--literal-audit", action="store_true")
    args = parser.parse_args()
    start = monotonic()
    cpu = process_time()
    compile_solver()
    if args.literal_audit:
        literal_audit()
        return
    stats = {}
    for limit in (3, 4):
        batch, expected, screened = [], [], 0
        positives, original = exhaust_permutations(limit)
        assert all(positives.values())
        for word_pair, sets in positives.items():
            for obs in sorted(sets):
                graph = tiny_case(word_pair, obs, limit)
                assert graph is not None
                batch.append((graph, limit, {}))
                expected.append("SAT")
        additional = [0, 0]
        for word_pair in ORACLE_WORDS:
            truth = oracle_patterns(word_pair, limit)
            universe = tuple(partitions(6, limit))
            assert positives[word_pair] <= truth <= set(universe)
            additional[0] += len(truth)
            additional[1] += len(universe) - len(truth)
            for obs in universe:
                graph = tiny_case(word_pair, obs, limit)
                wanted = "SAT" if obs in truth else "EMPTY"
                if graph is None:
                    assert wanted == "EMPTY"
                    screened += 1
                    continue
                batch.append((graph, limit, {}))
                expected.append(wanted)
        actual = solve_many(batch, "exact", 3, 1, 19300)
        assert expected == [r["status"] for _, r in actual]
        stats[limit] = {"physical_cases": original,
                        "deduplicated_legal": sum(map(len, positives.values())),
                        "oracle_word_pairs": ORACLE_WORDS, "oracle_legal": additional[0],
                        "oracle_impossible": additional[1], "fold_detected": screened,
                        "native_tests": len(batch), "native_exact_empty": expected.count("EMPTY"),
                        "native_cpu": sum(r["native_cpu"] for _, r in actual)}
        print(limit, stats[limit], flush=True)
    mixed = mixed_cycle_control()
    bridges = bridge_checks()
    payload = {"exhaustive": stats, "mixed_cycle": mixed, "bridge_checks": bridges,
               "python_cpu_seconds": process_time() - cpu, "elapsed_seconds": monotonic() - start}
    filename = "controls_requalified.json" if args.requalify else "controls.json"
    (RESULTS / filename).write_text(json.dumps(payload, indent=2) + "\n")
    print("mixed cycles", mixed["enumeration"], "bridge checks", bridges, flush=True)


if __name__ == "__main__":
    main()
