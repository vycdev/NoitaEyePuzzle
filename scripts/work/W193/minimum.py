"""Verify the disk receipts and test the minimum active physical-site palette."""

import argparse
import json
from math import floor
from time import monotonic

from graph import Graph, RECIPES, RESULTS, csv_rows, eye_graph, projected_coloring
from graph import replay_eye, w160
from lift import compare_to_original_paths
from native import solve
from run import save, total_cpu


def decode(graph, sequence):
    assert len(sequence) == len(graph.vertices)
    return dict(zip(graph.vertices, sequence))


def cardinality_controls():
    cases = []
    for right in (42, 43):
        periods = (41, right)
        first = tuple(range(1, 42))
        second = tuple(range(42, 42 + right))
        physical = (0, *first, *second)
        glyphs = tuple(range(len(physical), len(physical) + 83))
        arcs = []
        for i, cycle in enumerate((first, second)):
            arcs.extend((u, 1, v) for u, v in zip(cycle, cycle[1:] + cycle[:1]))
            named = glyphs[:41] if i == 0 else glyphs[-right:]
            arcs.extend((u, i + 2, v) for u, v in zip(cycle, named))
            arcs.append((0, i + 4, cycle[0]))
        graph = Graph((*physical, *glyphs), glyphs, 0, tuple(arcs))
        hint, projection = projected_coloring(graph)
        assert projection["physical_colors"] == right and projection["all_colors"] == 83
        outgoing = graph.oriented()
        moves = {u: outgoing[u][1] for u in physical if 1 in outgoing[u]}
        uncovered = set(moves)
        visited_periods = []
        while uncovered:
            start = min(uncovered)
            node = start
            orbit = []
            while node not in orbit:
                orbit.append(node)
                node = moves[node]
            assert node == start
            uncovered.difference_update(orbit)
            witnesses = [
                {outgoing[x][g] for x in orbit if g in outgoing[x]} for g in (2, 3)
            ]
            assert any(len(row) == len(orbit) and row <= set(glyphs) for row in witnesses)
            visited_periods.append(len(orbit))
        assert tuple(visited_periods) == periods and len(set(visited_periods)) == 2
        required = sum(visited_periods)
        receipt = {"cycle_lengths": visited_periods, "site_lower_bound": required,
                   "projection": projection, "vertices": len(graph.vertices),
                   "edges": len(graph.edges)}
        if required == 83:
            supplied = {v: i for i, v in enumerate((*first, *second))}
            supplied.update({0: 0, **{v: i for i, v in enumerate(glyphs)}})
            graph.check(supplied, 83)
            witness, stats = solve(graph, 83, hint, "greedy", 8, 72, 19368, hard_limit=10)
            assert witness is not None
            receipt["native_coupled"] = stats
        else:
            assert required == 84
            receipt["finite_exclusion"] = "distinct forced periods have disjoint orbits"
        cases.append(receipt)
    save("capacity_controls.json", {"controls": cases})


def w4_bound(graph, colors, trie, back, words, rows):
    panel = 7
    transitions, positions, glyphs, roots, _ = trie
    g = max(map(max, words)) + 1 + panel
    by_card = {}
    for observation, card in enumerate(rows[panel], 1):
        site = roots[positions[panel, observation, 1]]
        assert transitions[site, g] == roots[glyphs[card]]
        assert by_card.setdefault(card, back[site]) == back[site]
    assert len(by_card) == len(set(by_card.values())) == 68
    assert len({colors[site] for site in by_card.values()}) == 68
    assert set(by_card.values()).isdisjoint(graph.glyphs)
    a, b = tuple(by_card.values())[:2]
    return len(by_card), (a, b)


def rejection_checks(graph, colors, trie, back, words, rows, pair):
    duplicate_glyph = colors.copy()
    duplicate_glyph[graph.glyphs[1]] = duplicate_glyph[graph.glyphs[0]]
    try:
        replay_eye(graph, duplicate_glyph, trie, back)
    except AssertionError:
        result = {"collapsed_glyph": True}
    else:
        raise AssertionError("duplicated glyph passed replay")
    collapsed_site = colors.copy()
    a, b = pair
    collapsed_site[b] = collapsed_site[a]
    try:
        compare_to_original_paths(graph, collapsed_site, trie, back, words, rows)
    except AssertionError:
        result["collapsed_site"] = True
    else:
        raise AssertionError("different pre-reset sites were allowed to coincide")
    return result


def run_minimum(key):
    wall = monotonic()
    start = total_cpu()
    primary = json.loads((RESULTS / f"{key}.json").read_text())
    assert primary["status"] == "SAT"
    csv = csv_rows()
    graph, words, rows, _, trie, back, info = eye_graph(w160.load_rows(), csv, RECIPES[key])
    subset = graph.induced()
    subset_check = replay_eye(subset, decode(subset, primary["witnesses"]["induced"]), trie, back)
    baseline = decode(graph, primary["witnesses"]["full"])
    baseline_check = replay_eye(graph, baseline, trie, back)
    assert compare_to_original_paths(graph, baseline, trie, back, words, rows) == info["original_edges"]
    lower, pair = w4_bound(graph, baseline, trie, back, words, rows)
    damaged = rejection_checks(graph, baseline, trie, back, words, rows, pair)
    hints, projection = projected_coloring(graph)
    assert projection["physical_colors"] == lower
    spent = primary["cpu_seconds"] + total_cpu() - start
    ceiling = min(160, floor(805 - spent))
    assert ceiling > 0
    colors, native = solve(graph, lower, hints, "greedy", ceiling, 216, 19368, hard_limit=ceiling + 2)
    print(key, f"physical-site cap {lower}", native, flush=True)
    result = {"catalogue": key, "status": native["status"], "site_lower_bound": lower,
              "earlier_witness_replay": {"subset": subset_check, "full": baseline_check},
              "rejects_damaged_witnesses": damaged, "native": native}
    if colors is not None:
        glyphs = set(graph.glyphs)
        site_count = len({c for v, c in colors.items() if v not in glyphs})
        assert site_count == lower
        assert w4_bound(graph, colors, trie, back, words, rows)[0] == lower
        result["minimum_active_sites"] = site_count
        result["replay"] = replay_eye(graph, colors, trie, back)
        result["original_arcs"] = compare_to_original_paths(graph, colors, trie, back, words, rows)
        result["witness"] = [colors[v] for v in graph.vertices]
    result["cpu_seconds"] = total_cpu() - start
    result["elapsed_seconds"] = monotonic() - wall
    assert result["cpu_seconds"] + primary["cpu_seconds"] < 900
    save(f"{key}_minimum.json", result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=(*RECIPES, "controls"))
    args = parser.parse_args()
    if args.case == "controls":
        cardinality_controls()
    else:
        control = json.loads((RESULTS / "capacity_controls.json").read_text())
        assert [c["site_lower_bound"] for c in control["controls"]] == [83, 84]
        run_minimum(args.case)


if __name__ == "__main__":
    main()
