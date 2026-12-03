"""Screen one W193 catalogue and retain only replayed cardinality witnesses."""

import argparse
import json
import resource
from math import floor
from time import monotonic, process_time

from graph import RECIPES, RESULTS, components, csv_rows, eye_graph, projected_coloring
from graph import replay_eye, run_graph, split_runs, w160
from lift import compare_to_original_paths, lift_full
from native import solve


def total_cpu():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def save(name, value):
    encoded = json.dumps(value, separators=(",", ":"), allow_nan=False) + "\n"
    assert len(encoded.encode("utf-8")) < 1024 ** 2
    (RESULTS / name).write_text(encoded, encoding="utf-8")


def fix_top(graph, colors):
    top = colors[graph.top]
    glyphs = set(graph.glyphs)
    return {v: (0 if c == top else top if c == 0 else c)
            for v, c in colors.items() if v not in glyphs} | {
                v: colors[v] for v in graph.glyphs}


def screen(graph, limit, seconds, attempts, seed, hard_limit=None):
    hint, projection = projected_coloring(graph)
    if projection["all_colors"] <= limit and projection["first_entry_transition_conflicts"] == 0:
        colors = fix_top(graph, hint)
        graph.check(colors, limit)
        result = {"status": "SAT", "method": "direct projection replay", "native_cpu": 0}
    elif seconds <= 0:
        colors = None
        result = {"status": "UNKNOWN", "method": "allocation expired"}
    else:
        colors, result = solve(graph, limit, hint, "greedy", seconds, attempts, seed, hard_limit)
        result["method"] = "signed closure"
    stats = {"vertices": len(graph.vertices), "edges": len(graph.edges),
             "active_generators": len({g for _, g, _ in graph.edges}),
             "projection": projection, "coupled": result}
    if colors is not None:
        glyphs = set(graph.glyphs)
        stats["site_colors"] = len({c for v, c in colors.items() if v not in glyphs})
    return colors, stats


def reduce_graph(words, rows, limit, start):
    runs = split_runs(words, rows)
    cards = sorted(set().union(*rows))
    groups = components(runs)
    count = len(groups)
    data = []
    receipts = []
    largest = []
    for i, group in enumerate(groups):
        copies = [runs[j] for j in group]
        graph, reset_base = run_graph(tuple((r.word, r.observed) for r in copies), cards)
        assert graph is not None
        shared_cells = sum(len(r.word) for r in copies)
        largest.append(shared_cells)
        remaining = max(0, floor(805 - (total_cpu() - start)))
        seconds = min(140, remaining)
        colors, stats = screen(graph, limit, seconds, 216, 19310 + i, hard_limit=seconds + 1)
        stats.update({"factor": i, "shared_cells": shared_cells, "runs": len(copies)})
        if shared_cells:
            receipts.append(stats)
            print(f"factor {i}: {len(copies)} runs, {shared_cells} shared cells, "
                  f"{len(graph.vertices)} vertices, {stats['coupled']['status']}", flush=True)
        if colors is not None:
            data.append((copies, graph, reset_base, colors))
    assert len(groups) == len(data) + sum(r["coupled"]["status"] != "SAT" for r in receipts)
    return data, {"runs": len(runs), "factors": count, "degenerate_factors": largest.count(0),
                  "shared_cells": sum(largest), "largest_factor": max(largest),
                  "private_cells": sum(map(len, words)) - sum(largest),
                  "all_factors_solved": len(data) == count, "nontrivial": receipts}


def run_arm(key):
    wall = monotonic()
    start = total_cpu()
    framed = w160.load_rows()
    independently = csv_rows()
    assert framed == independently
    graph, words, rows, fold, trie, back, recipe_info = eye_graph(framed, independently, RECIPES[key])
    subset = graph.induced()
    colors, stage_a = screen(subset, 83, 12, 72, 19301, hard_limit=14)
    witnesses = {}
    if colors is not None:
        stage_a["independent_replay"] = replay_eye(subset, colors, trie, back)
        witnesses["induced"] = [colors[v] for v in subset.vertices]
    print(key, "subset", stage_a, flush=True)

    colors, stage_b = screen(graph, 83, 24, 72, 19302, hard_limit=26)
    print(key, "direct full", stage_b, flush=True)
    reduction = None
    if colors is None:
        factors, reduction = reduce_graph(words, rows, 83, start)
        if reduction["all_factors_solved"]:
            colors, reduction["lift"] = lift_full(graph, fold, words, rows, factors, 83)
    verifier = None
    if colors is not None:
        count, paths = replay_eye(graph, colors, trie, back)
        originals = compare_to_original_paths(graph, colors, trie, back, words, rows)
        assert originals == paths == recipe_info["original_edges"]
        glyphs = set(graph.glyphs)
        verifier = {"folded_edges": count, "original_incidences": originals,
                    "used_colors": len(set(colors.values())),
                    "site_colors": len({c for v, c in colors.items() if v not in glyphs})}
        witnesses["full"] = [colors[v] for v in graph.vertices]
    payload = {"catalogue": key, "status": "SAT" if verifier else "UNKNOWN",
               "recipe": recipe_info, "induced": stage_a, "full_direct": stage_b,
               "reduction": reduction, "full_verifier": verifier, "witnesses": witnesses,
               "cpu_seconds": total_cpu() - start, "elapsed_seconds": monotonic() - wall}
    assert payload["cpu_seconds"] < 900
    save(f"{key}.json", payload)
    print(key, "result", payload["status"], payload["full_verifier"], payload["cpu_seconds"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalogue", choices=RECIPES)
    key = parser.parse_args().catalogue
    qualification = json.loads((RESULTS / "controls.json").read_text())
    assert qualification["mixed_cycle"]["rejected_corrupt_witness"]
    assert set(qualification["exhaustive"]) == {"3", "4"}
    run_arm(key)


if __name__ == "__main__":
    main()
