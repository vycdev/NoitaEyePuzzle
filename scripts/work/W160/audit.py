"""Run and independently verify the W160 catalogue graph crosswalk."""

import argparse
import csv
import json
import sys
from itertools import combinations, product
from pathlib import Path

from catalogues import NAMES, RECIPES, Pattern, Recipe, catalogue, independent_catalogue, name
from relations import checked_graph, describe_difference, describe_path, linked_runs

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import corpus

TARGET = (6, 68)
PARTNER = (7, 71)
THIRD = (8, 69)
RUN_WIDTH = 23
MODES = tuple(product(("all", "anchor"), (False, True), (False, True)))
HISTORICAL_COUNTS = {"patterns": 18, "instances": 39, "all_groups": 100, "anchor_groups": 42}


def load_rows():
    physical = corpus.load()
    csv_rows = {long_name: [] for long_name in corpus.NAMES}
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            pos = int(row["index"])
            digits = row["digits_base5"]
            card = int(row["value"])
            assert pos == len(csv_rows[row["message"]])
            assert len(digits) == 3 and all(digit in "01234" for digit in digits)
            assert int(digits, 5) == card
            csv_rows[row["message"]].append((pos, int(row["row_pair"]), row["type"], digits, card))

    rows = []
    for long_name in corpus.NAMES:
        panel = physical[long_name]
        triangles = corpus.triangles(panel["rows"])
        assert triangles == panel["trigrams"]
        ordered = tuple(t["value"] for t in triangles)
        assert tuple(panel["values"]) == ordered
        assert len(triangles) == len(csv_rows[long_name])
        for t, observed in zip(triangles, csv_rows[long_name]):
            digits = "".join(map(str, t["digits"]))
            assert observed == (t["index"], t["row_pair"], t["type"], digits, t["value"])
        rows.append(ordered)
    framed = tuple(rows)
    body = tuple(row[1:] for row in framed)
    assert sum(map(len, framed)) == 1036
    assert sum(map(len, body)) == 1027
    assert len({row[0] for row in framed}) == len(framed)
    assert {row[0] for row in body} == {66}
    assert [len(row) for row in csv_rows.values()] == list(map(len, framed))
    return framed


def panel_pair(rows, left, right, width):
    a, i = left
    b, j = right
    assert i + width <= len(rows[a]) and j + width <= len(rows[b])
    zipped = tuple(zip(rows[a][i:i + width], rows[b][j:j + width]))
    assert len(zipped) == width
    forward = dict(zipped)
    reverse = dict((y, x) for x, y in zipped)
    assert all(forward[x] == y and reverse[y] == x for x, y in zipped)
    return {
        "framed_starts": [name(left), name(right)], "body_starts": [i - 1, j - 1],
        "width": width, "distinct_values": len(forward), "literal_matches": sum(a == b for a, b in zipped),
    }


def run_controls():
    simple = ((1, 2, 1, 9), (3, 4, 3, 8), (5, 6, 5, 7))
    two = (Pattern("A.A", ((0, 0), (1, 0))),)
    three = (Pattern("A.A", ((0, 0), (1, 0), (2, 0))),)
    a, b, c = (0, 0), (1, 0), (2, 0)
    full = checked_graph(simple, two, "all")
    anchor = checked_graph(simple, two, "anchor")
    outcomes = {}

    def path(rows, graphs, left, right):
        record = describe_path(rows, graphs, left, right)
        return record["path"]

    def expect(label, observed, expected):
        assert observed == expected, (label, observed, expected)
        outcomes[label] = observed

    expect("internal_dot_is_all_only",
           [path(simple, g, (0, 1), (1, 1)) for g in (full, anchor)],
           [["E1:1", "W1:1"], []])
    expect("same_letter_different_columns",
           path(simple, anchor, a, (0, 2)), [])
    cut = checked_graph(simple, two, "all", a)
    expect("aligned_cell_removed",
           [path(simple, g, a, b) for g in (full, cut)], [["E1:0", "W1:0"], []])
    outside = checked_graph(simple, two, "all", (0, 3))
    expect("out_of_window_omission", outside[0].edges == full[0].edges, True)
    peer_cut = checked_graph(simple, three, "all", a)
    expect("clique_peers_remain",
           [path(simple, peer_cut, a, b), path(simple, peer_cut, b, c)],
           [[], ["W1:0", "E2:0"]])

    overlap = ((8, 8, 8, 1, 8, 7), (10, 11, 3, 4, 3, 4), (13, 13, 13, 6, 13, 6))
    direct = Pattern("AA", ((0, 1), (2, 1)))
    a_b = Pattern("A.A", ((0, 2), (1, 2)))
    b_c = Pattern("ABAB", ((1, 2), (2, 2)))
    intact = checked_graph(overlap, (direct, a_b, b_c), "all")
    indirect = checked_graph(overlap, (a_b, b_c), "all")
    all_cuts = checked_graph(overlap, (direct, a_b, b_c), "all", (0, 2))
    expect("third_occurrence_restores_a_dropped_direct_link",
           [path(overlap, g, (0, 2), (2, 2)) for g in (intact, indirect)],
           [["E1:2", "E2:2"], ["E1:2", "W1:2", "E2:2"]])
    expect("all_overlapping_offsets_lose_the_cell",
           [path(overlap, all_cuts, (0, 2), off) for off in ((1, 2), (2, 2))], [[], []])
    neighbor_cut = checked_graph(simple, two, "all", (0, 1))
    expect("adjacent_index_does_not_remove_target",
           [path(simple, neighbor_cut, a, b), path(simple, neighbor_cut, (0, 1), (1, 1))],
           [["E1:0", "W1:0"], []])

    prefix_rows = ((9, 1, 2, 1), (8, 1, 3, 1))
    prefix_patterns = (Pattern("A.A", ((0, 1), (1, 1))),)
    no_prefix = checked_graph(prefix_rows, prefix_patterns, "all", (0, 1))
    with_prefix = checked_graph(prefix_rows, prefix_patterns, "all", (0, 1), prefix=True)
    expect("prefix_independently_restores",
           [path(prefix_rows, g, (0, 1), (1, 1)) for g in (no_prefix, with_prefix)],
           [[], ["E1:1", "W1:1"]])
    after_mismatch = checked_graph(prefix_rows, prefix_patterns, "all", (0, 3), prefix=True)
    expect("prefix_stops_at_first_mismatch",
           path(prefix_rows, after_mismatch, (0, 3), (1, 3)), [])
    extension = (Pattern("A.A.", ((0, 0), (1, 0))),)
    trimmed = checked_graph(simple, extension, "all")
    expect("outer_dot_excluded", path(simple, trimmed, (0, 3), (1, 3)), [])
    redundant = checked_graph(simple, two + extension, "all")
    expect("duplicate_provenance_preserves_edge",
           [len(redundant[0].edges[a, b]), len(trimmed[0].edges[a, b])], [2, 1])
    assert len(outcomes) == 12
    return outcomes


def checked_catalogue(rows, recipe):
    patterns, stats = catalogue(rows, recipe)
    replay, replay_stats, removed = independent_catalogue(rows, recipe)
    assert patterns == replay
    assert set(stats["removed_signatures"]) == removed
    for key, count in replay_stats.items():
        assert stats[key] == count, (key, stats[key], count)
    return patterns, stats


def covering_occurrences(rows, patterns):
    return [
        {"signature": pattern.signature, "original_start": name((panel, start)),
         "original_body_start": start - 1, "column": TARGET[1] - start,
         "linked_in_core": TARGET[1] - start in pattern.core,
         "same_column_framed": [name((p, s + TARGET[1] - start)) for p, s in pattern.starts],
         "same_column_values": [rows[p][s + TARGET[1] - start] for p, s in pattern.starts]}
        for pattern in patterns
        for panel, start in pattern.starts
        if panel == TARGET[0] and start <= TARGET[1] < start + len(pattern.signature)
    ]


def group_count(graph):
    return sum(len(group) > 1 for group in graph.components.values())


def graph_label(catalogue_key, scope, omit, prefix):
    return ".".join((catalogue_key, scope, "unlink" if omit else "intact", "prefix" if prefix else "no_prefix"))


def graph_report(rows, graphs, mode):
    graph, replay = graphs
    _, omit, prefix = mode
    linked, runs = linked_runs(rows, graph, TARGET, PARTNER, RUN_WIDTH)
    pairs = [((TARGET[0], TARGET[1] + col), (PARTNER[0], PARTNER[1] + col)) for col in range(RUN_WIDTH)]
    assert linked == [replay.labels[a] == replay.labels[b] for a, b in pairs]
    target_label = graph.labels[TARGET]
    return {
        "nontrivial_components": group_count(graph),
        "direct_edges": len(graph.edges), "closed_pairs": len(graph.pairs),
        "e4_68_component": list(map(name, graph.components[target_label])),
        "e4_68_neighbors": list(map(name, sorted(graph.adjacency[TARGET]))),
        "third_occurrence_paths": {
            "e4_e5": describe_path(rows, graphs, TARGET, THIRD),
            "w4_e5": describe_path(rows, graphs, PARTNER, THIRD),
        },
        "23_column_paths": [describe_path(rows, graphs, a, b) for a, b in pairs],
        "linked_runs": runs, "all_23_linked": all(linked),
        "restored_case": omit and prefix and bool(graph.adjacency[TARGET]),
    }


def compare_all(rows, graphs):
    specs = []
    for key_a, key_b in combinations(RECIPES, 2):
        for mode in MODES:
            specs.append(("catalogues", graph_label(key_a, *mode), graph_label(key_b, *mode)))
    for key in RECIPES:
        for omit, prefix in product((False, True), repeat=2):
            specs.append(("scope", graph_label(key, "all", omit, prefix), graph_label(key, "anchor", omit, prefix)))
        for scope, prefix in product(("all", "anchor"), (False, True)):
            specs.append(("unlink", graph_label(key, scope, False, prefix), graph_label(key, scope, True, prefix)))
        for scope, omit in product(("all", "anchor"), (False, True)):
            specs.append(("prefix", graph_label(key, scope, omit, False), graph_label(key, scope, omit, True)))
    return [
        {"comparison": comparison, "left": left, "right": right,
         **describe_difference(rows, graphs[left], graphs[right])}
        for comparison, left, right in specs
    ]


def run_eye(controls):
    rows = load_rows()
    catalogues = {}
    graphs = {}
    reports = {}
    for key, recipe in RECIPES.items():
        patterns, stats = checked_catalogue(rows, recipe)
        catalogues[key] = {
            "recipe": vars(recipe), **stats,
            "covering_e4_framed_68": covering_occurrences(rows, patterns),
            "patterns_and_occurrences": [
                {"signature": p.signature, "framed_starts": list(map(name, p.starts)),
                 "body_starts": [s - 1 if s else None for _, s in p.starts], "core": [p.core.start, p.core.stop]}
                for p in patterns
            ],
        }
        for mode in MODES:
            scope, omit, prefix = mode
            label = graph_label(key, *mode)
            graphs[label] = checked_graph(rows, patterns, scope, TARGET if omit else None, prefix)
            reports[label] = graph_report(rows, graphs[label], mode)

    january = "january_50_5"
    old = {
        "patterns": catalogues[january]["patterns"], "instances": catalogues[january]["instances"],
        "all_groups": reports[graph_label(january, "all", False, False)]["nontrivial_components"],
        "anchor_groups": reports[graph_label(january, "anchor", False, False)]["nontrivial_components"],
    }
    # The constructive minimum-three target and September use the same
    # enumeration recipe, checked independently by both generation routes.
    site15 = Recipe(100, 3, False, True)
    assert site15 == RECIPES["september_100_3"]
    a, i = TARGET
    b, j = PARTNER
    return {
        "controls": controls,
        "framing": {
            "framed_lengths": dict(zip(NAMES, map(len, rows))),
            "framed_size": sum(map(len, rows)), "body_size": sum(len(row) - 1 for row in rows),
            "frame_markers": dict(zip(NAMES, (row[0] for row in rows))),
            "common_body_start": rows[0][1],
            "preceding_tops": [rows[a][i - 1], rows[b][j - 1]],
            "last_pair_cards": [rows[a][i + RUN_WIDTH - 1], rows[b][j + RUN_WIDTH - 1]],
            "e4_68_card": rows[a][i], "e4_body_68_card": rows[a][i + 1],
            "p09_e4_w4": panel_pair(rows, TARGET, PARTNER, 34),
            "p12_e4_e5": panel_pair(rows, TARGET, THIRD, 30),
            "p09_p12_w4_e5_overlap": panel_pair(rows, PARTNER, THIRD, 30),
        },
        "january_reported_counts": HISTORICAL_COUNTS, "january_rebuilt_counts": old,
        "january_counts_match": old == HISTORICAL_COUNTS,
        "site15_recipe": vars(site15),
        "catalogues": catalogues,
        "graphs": reports,
        "comparisons": compare_all(rows, graphs),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls-only", action="store_true")
    args = parser.parse_args()
    controls = run_controls()
    receipt = {"controls": controls} if args.controls_only else run_eye(controls)
    print(json.dumps(receipt, separators=(",", ":"), ensure_ascii=True))


if __name__ == "__main__":
    main()
