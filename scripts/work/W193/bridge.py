"""Rebuild a 68-site witness by run factors and transfer it across catalogues."""

import argparse
import json
from math import floor
from time import monotonic

from graph import RECIPES, RESULTS, action_words, components, csv_rows, eye_graph, independent_catalogue
from graph import projected_coloring, replay_eye, replay_incidence, run_graph, split_runs, w160
from lift import compare_to_original_paths, make_bridges, partial_maps, quotient_from_maps
from lift import replay_physical_maps
from minimum import w4_bound
from native import solve
from qualify import physical_outputs
from run import fix_top, save, total_cpu

STRONG = "constructive_100_2"


def fill_block(partial, left, right):
    left, right = set(left), set(right)
    assert partial.keys() <= left and set(partial.values()) <= right
    unused_left = sorted(left - partial.keys())
    unused_right = sorted(right - set(partial.values()))
    assert len(unused_left) == len(unused_right)
    return {**partial, **dict(zip(unused_left, unused_right))}


def pack_factors(factors, rows, cards, active, width):
    names = {card: i for i, card in enumerate(cards)}
    inside = set(range(active))
    outside = set(range(active, width))
    block = []
    for row in rows:
        seen = {names[card] for card in row}
        assert len(seen) <= active
        fill = sorted(set(range(width)) - seen)[:active - len(seen)]
        block.append(seen | set(fill))
    actions = {}
    resets = {}
    for runs, graph, reset_base, colors in factors:
        assert colors[graph.top] == 0
        assert [colors[v] for v in graph.glyphs] == list(range(len(cards)))
        graph.check(colors, width)
        maps = partial_maps(graph, colors)
        for g, partial in maps.items():
            if g < reset_base:
                assert g not in actions
                complete = fill_block(partial, inside, inside)
                actions[g] = [complete[x] for x in range(active)] + list(range(active, width))
        for local, run in enumerate(runs):
            image = block[run.panel]
            assert len(image) == active
            seen = maps.get(reset_base + local, {})
            reset = fill_block(seen, inside, image)
            reset.update(fill_block({}, outside, set(range(width)) - image))
            resets[run.panel, run.cut] = [reset[x] for x in range(width)]
    return actions, resets, block


def solve_factors(words, rows, cards, active, available):
    runs = split_runs(words, rows)
    groups = components(runs)
    factors = []
    receipts = []
    trivial = 0
    for i, group in enumerate(groups):
        copies = [runs[j] for j in group]
        graph, base = run_graph(tuple((r.word, r.observed) for r in copies), cards)
        assert graph is not None
        shared_cells = sum(len(r.word) for r in copies)
        if shared_cells == 0:
            assert len(copies) == 1 and len(graph.edges) <= 1
            colors = {graph.top: 0, **{v: j for j, v in enumerate(graph.glyphs)}}
            trivial += 1
        else:
            hints, projection = projected_coloring(graph)
            if projection["physical_colors"] <= active and projection["first_entry_transition_conflicts"] == 0:
                colors = fix_top(graph, hints)
                solve_info = {"status": "SAT", "method": "direct projection"}
            else:
                duration = min(35, floor(available()))
                if duration <= 0:
                    return None, {"status": "UNKNOWN", "completed_factors": len(factors)}
                colors, solve_info = solve(graph, active, hints, "greedy", duration, 72,
                                           19385 + i, hard_limit=duration + 1)
            receipts.append({"index": i, "shared_cells": shared_cells, "runs": len(copies),
                             "vertices": len(graph.vertices), "edges": len(graph.edges),
                             "search": solve_info})
            if colors is None:
                return None, {"status": "UNKNOWN", "last_factor": receipts[-1],
                              "completed_factors": len(factors)}
        factors.append((copies, graph, base, colors))
    return factors, {"status": "SAT", "runs": len(runs), "factors": len(groups),
                     "empty_factors": trivial, "nonempty": receipts,
                     "private_cells": sum(run.cut > 0 for run in runs)}


def check_active(operations, resets, blocks, active):
    assert all(set(permutation[:active]) == set(range(active)) for permutation in operations.values())
    assert all(set(reset[:active]) == set(named) for reset, named in zip(resets, blocks))


def controls():
    words = ((1, 2, 3, 1, 2), (2, 1, 4, 2, 1))
    operations = [[1, 2, 0, 3], [1, 2, 0, 3], [1, 0, 2, 3], [2, 1, 0, 3]]
    resets = [[0, 1, 2, 3], [1, 2, 3, 0]]
    rows = tuple(physical_outputs(word, operations, reset) for word, reset in zip(words, resets))
    assert {frozenset(row) for row in rows} == {frozenset({0, 1, 2}), frozenset({1, 2, 3})}
    cards = tuple(range(4))
    factors, stats = solve_factors(words, rows, cards, 3, lambda: 8)
    assert factors is not None
    shared, reset, block = pack_factors(factors, rows, cards, 3, 4)
    lifted, initial, cuts = make_bridges(words, rows, cards, shared, reset, 4)
    check_active(lifted, initial, block, 3)
    readings = replay_physical_maps(words, rows, cards, lifted, initial)
    save("bridge_capacity_control.json", {"active": 3, "full_inventory": 4,
                                         "cuts": cuts, "readings": readings, "factors": stats})


def previous_cpu(key):
    stages = ("", "_minimum", "_switches", "_combined")
    return sum(json.loads((RESULTS / f"{key}{stage}.json").read_text())["cpu_seconds"]
               for stage in stages)


def construct():
    start = total_cpu()
    wall = monotonic()
    prior = previous_cpu(STRONG)
    cap = min(180, 900 - prior)
    csv = csv_rows()
    graph, words, rows, fold, trie, back, info = eye_graph(w160.load_rows(), csv, RECIPES[STRONG])
    cards = sorted(set().union(*rows))
    factors, stats = solve_factors(words, rows, cards, 68, lambda: cap - 30 - (total_cpu() - start))
    payload = {"catalogue": STRONG, "status": stats["status"], "reduction": stats}
    if factors is not None:
        shared, reset, block = pack_factors(factors, rows, cards, 68, 83)
        actions, initial, cuts = make_bridges(words, rows, cards, shared, reset, 83)
        check_active(actions, initial, block, 68)
        colors, lift = quotient_from_maps(graph, fold, words, rows, cards, actions, initial, 83)
        assert w4_bound(graph, colors, trie, back, words, rows)[0] == 68
        assert compare_to_original_paths(graph, colors, trie, back, words, rows) == info["original_edges"]
        replay_eye(graph, colors, trie, back)
        _, positions, _, roots, _ = trie
        payload.update({"actions": words, "path_witness": [colors[back[roots[positions[ref]]]]
                                                          for ref in sorted(positions)],
                        "lift": {**lift, "bridges": cuts}})
    payload.update({"cpu_seconds": total_cpu() - start, "elapsed_seconds": monotonic() - wall})
    assert payload["cpu_seconds"] < cap
    save(f"{STRONG}_bridge.json", payload)
    print(STRONG, "run factors", stats, flush=True)


def transfer(key):
    start = total_cpu()
    wall = monotonic()
    prior = previous_cpu(key)
    source = json.loads((RESULTS / f"{STRONG}_bridge.json").read_text())
    assert source["status"] == "SAT"
    csv = csv_rows()
    graph, words, rows, _, trie, back, info = eye_graph(w160.load_rows(), csv, RECIPES[key])
    strong_patterns, _, _ = independent_catalogue(csv, RECIPES[STRONG])
    strong_incidence = replay_incidence(csv, strong_patterns, "all", w160.TARGET, False)
    strong_words = action_words(csv, strong_incidence.labels)
    assert [list(word) for word in strong_words] == source["actions"]
    refinement = {}
    labels = [(weak, strong) for line1, line2 in zip(words, strong_words) for weak, strong in zip(line1, line2)]
    differences = sum(refinement.setdefault(a, b) != b for a, b in labels)
    nested = differences == 0
    record = {"catalogue": key, "nested_in_constructive": nested,
              "checked_cells": len(labels), "refinement_conflicts": differences}
    if nested:
        _, positions, _, roots, _ = trie
        assignment = {graph.top: 0}
        assert len(source["path_witness"]) == len(positions)
        for color, ref in zip(source["path_witness"], sorted(positions)):
            node = back[roots[positions[ref]]]
            assert assignment.setdefault(node, color) == color
        assert compare_to_original_paths(graph, assignment, trie, back, words, rows) == info["original_edges"]
        assert w4_bound(graph, assignment, trie, back, words, rows)[0] == 68
        glyphs = set(graph.glyphs)
        assert {c for v, c in assignment.items() if v not in glyphs} == set(range(68))
        edges, incidences = replay_eye(graph, assignment, trie, back)
        record.update({"site_colors": 68, "replayed_edges": edges, "replayed_incidences": incidences,
                       "weaker_generators": len(refinement), "constructive_generators": len(set(refinement.values()))})
    record.update({"cpu_seconds": total_cpu() - start, "elapsed_seconds": monotonic() - wall})
    assert record["cpu_seconds"] < min(80, 900 - prior)
    save(f"{key}_bridge.json", record)
    print(key, "transfer", record, flush=True)


def verify_path_receipt():
    """Replay the serialized bridge witness directly on CSV, without folding."""
    csv = csv_rows()
    receipt = json.loads((RESULTS / f"{STRONG}_bridge.json").read_text())
    assert receipt["status"] == "SAT"
    records = {}
    for key, recipe in RECIPES.items():
        start = total_cpu()
        patterns, _, _ = independent_catalogue(csv, recipe)
        incidence = replay_incidence(csv, patterns, "all", w160.TARGET, False)
        words = action_words(csv, incidence.labels)
        if key == STRONG:
            assert [list(word) for word in words] == receipt["actions"]
        reset_base = max(g for word in words for g in word) + 1
        forward = {}
        inverse = {}
        card_colors = {}
        all_sites = {0}
        w4_sources = set()
        offset = 0

        def verify(a, g, b):
            assert forward.setdefault((g, a), b) == b
            assert inverse.setdefault((g, b), a) == a

        for panel, (word, framed) in enumerate(zip(words, csv)):
            for t, glyph in enumerate(framed[1:], 1):
                path = receipt["path_witness"][offset:offset + t + 1]
                offset += t + 1
                assert len(path) == t + 1
                endpoint = path[0]
                assert type(endpoint) is int and 0 <= endpoint < 83
                assert card_colors.setdefault(glyph, endpoint) == endpoint
                assert all(type(site) is int and 0 <= site < 68 for site in path[1:])
                all_sites.update(path[1:])
                current = 0
                for position in range(t, 0, -1):
                    target = path[position]
                    verify(current, word[position - 1], target)
                    current = target
                verify(current, reset_base + panel, endpoint)
                if panel == 7:
                    w4_sources.add(current)
        assert offset == len(receipt["path_witness"]) == 60729
        assert len(card_colors) == len(set(card_colors.values())) == 83
        assert all_sites == w4_sources == set(range(68))
        elapsed = total_cpu() - start
        bridge = json.loads((RESULTS / f"{key}_bridge.json").read_text())
        assert previous_cpu(key) + bridge["cpu_seconds"] + elapsed < 900
        records[key] = {"path_incidences": offset, "site_colors": len(all_sites),
                        "glyph_colors": len(card_colors), "pinned_w4_sources": len(w4_sources),
                        "forward_rows": len(forward), "inverse_rows": len(inverse),
                        "cpu_seconds": elapsed}
    save("raw_replay.json", records)
    print("verified raw path receipt", records, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=(*RECIPES, "controls", "verify"))
    args = parser.parse_args()
    if args.case == "controls":
        controls()
    elif args.case == "verify":
        verify_path_receipt()
    else:
        check = json.loads((RESULTS / "bridge_capacity_control.json").read_text())
        assert check["active"] == 3 and check["full_inventory"] == 4
        if args.case == STRONG:
            construct()
        else:
            transfer(args.case)


if __name__ == "__main__":
    main()
