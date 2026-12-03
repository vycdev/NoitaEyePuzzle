"""Replay selective exclusions, literal sections, and fixed-top conflicts."""

import argparse
import json
from itertools import combinations, product

from audit import MODES, PARTNER, RECIPES, RUN_WIDTH, TARGET, checked_catalogue, graph_label, load_rows
from catalogues import Pattern, name
from recurrence import certificate, check_tiny, per_pattern_common_top, scan
from relations import checked_graph, describe_difference, describe_path, linked_runs, ordered_pair

LOCAL_WITNESS = (((6, 67), (7, 70)), ((6, 90), (7, 93)))
WRONG_CELL = (6, 69)


def extra_controls():
    strips = ((9, 1, 5, 6, 7, 8, 8), (8, 1, 5, 0, 7, 8, 8), (7, 1, 3, 4, 7, 2, 8))
    graphs = checked_graph(strips, (), "all", literal=True)
    literal_edges = sorted(graphs[0].edges)
    assert literal_edges == [((0, col), (1, col)) for col in (1, 2, 4, 5, 6)]
    for a, b in literal_edges:
        path = describe_path(strips, graphs, a, b)
        assert path["provenance"] == [[["literal_section", a[1], None]]]

    strips = ((8, 8, 8, 1, 8, 7), (10, 11, 3, 4, 3, 4), (13, 13, 13, 6, 13, 6))
    direct = Pattern("AA", ((0, 1), (2, 1)))
    a_b = Pattern("A.A", ((0, 2), (1, 2)))
    b_c = Pattern("ABAB", ((1, 2), (2, 2)))
    patterns = (direct, a_b, b_c)
    one = ("AA", (0, 1), 1)
    two = ("A.A", (0, 2), 0)
    partial = checked_graph(strips, patterns, "all", mask=frozenset((one,)))
    full = checked_graph(strips, patterns, "all", mask=frozenset((one, two)))
    middle = describe_path(strips, partial, (0, 2), (2, 2))
    cut = describe_path(strips, full, (0, 2), (2, 2))
    assert middle["path"] == ["E1:2", "W1:2", "E2:2"]
    assert cut["path"] == []
    return {
        "literal_edges_through_interruptions_and_terminal_end": [
            [name(a), name(b)] for a, b in literal_edges
        ],
        "one_membership_omitted": middle,
        "both_memberships_omitted": cut,
        "small_return_oracle": check_tiny(),
    }


def memberships(patterns, target):
    return [
        (pattern.signature, occurrence, target[1] - occurrence[1])
        for pattern in patterns
        for occurrence in pattern.starts
        if occurrence[0] == target[0] and target[1] - occurrence[1] in pattern.core
    ]


def local_report(rows, graphs):
    graph = graphs[0]
    linked, runs = linked_runs(rows, graph, TARGET, PARTNER, RUN_WIDTH)
    paths = [
        describe_path(rows, graphs, (TARGET[0], TARGET[1] + col), (PARTNER[0], PARTNER[1] + col))
        for col in range(RUN_WIDTH)
    ]
    assert [bool(record["path"]) for record in paths] == linked
    return {
        "connected_columns": [col for col, keep in enumerate(linked) if keep],
        "e4_68_component": list(map(name, graph.components[graph.labels[TARGET]])),
        "literal_edges_at_e4_68": [
            name(peer) for peer in sorted(graph.adjacency[TARGET])
            if any(label in ("", "literal_section") for label, _ in graph.edges[ordered_pair(TARGET, peer)])
        ],
        "paths": paths,
        "runs": runs,
    }


def subset_screen(rows, patterns, base, key):
    candidates = memberships(patterns, TARGET)
    subsets = [frozenset(mask) for size in range(len(candidates) + 1)
               for mask in combinations(range(len(candidates)), size)]
    reports = {}
    for scope, prefix in product(("all", "anchor"), (False, True)):
        cases = []
        disconnected = []
        for mask in subsets:
            omitted = frozenset(candidates[i] for i in mask)
            graphs = checked_graph(rows, patterns, scope, prefix=prefix, mask=omitted)
            if len(mask) in (0, len(candidates)):
                label = graph_label(key, scope, bool(mask), prefix)
                assert graphs[0].edges == base[label][0].edges
            found = describe_path(rows, graphs, TARGET, PARTNER)
            if not found["path"]:
                disconnected.append(mask)
            cases.append({"mask": sorted(mask), **found})
        minimal = [sorted(mask) for mask in disconnected if not any(other < mask for other in disconnected)]
        reports[f"{scope}.{'prefix' if prefix else 'no_prefix'}"] = {
            "cases": cases, "inclusion_minimal_disconnect_masks": minimal,
            "third_occurrence_masks": [r["mask"] for r in cases if len(r["path"]) > 2],
        }
    return {
        "candidates": [[pat, name(occ), offset] for pat, occ, offset in candidates],
        "settings": reports,
    }


def compare_cut(rows, base, modified, before, after):
    lost = before - after
    assert not (after - before)

    def first(witnesses, graphs):
        return certificate(rows, graphs, *min(witnesses)) if witnesses else None

    return {
        "lost_observation_pairs": len(lost), "surviving_observation_pairs": len(after),
        "first_lost": first(lost, base), "first_surviving": first(after, modified),
        "local_23_operation_obstruction": "lost" if LOCAL_WITNESS in lost else "unchanged",
    }


def run_followup(controls):
    rows = load_rows()
    all_patterns = {key: checked_catalogue(rows, recipe)[0] for key, recipe in RECIPES.items()}
    base = {}
    wrong = {}
    masks = {}
    for key, patterns in all_patterns.items():
        for scope, omit, prefix in MODES:
            label = graph_label(key, scope, omit, prefix)
            base[label] = checked_graph(rows, patterns, scope, TARGET if omit else None, prefix)
            if omit:
                other = checked_graph(rows, patterns, scope, WRONG_CELL, prefix)
                wrong[label] = local_report(rows, other)
        masks[key] = subset_screen(rows, patterns, base, key)

    literal_results = {}
    for omit in (False, True):
        label = "constructive_100_2.all." + ("unlink" if omit else "intact") + ".literal_sections"
        patterns = all_patterns["constructive_100_2"]
        graphs = checked_graph(rows, patterns, "all", TARGET if omit else None, literal=True)
        base[label] = graphs
        previous = graph_label("constructive_100_2", "all", omit, False)
        literal_results[label] = {
            "local": local_report(rows, graphs),
            "compared_with_no_extra_links": describe_difference(rows, base[previous], graphs),
        }

    all_checks = {}
    for label, graphs in base.items():
        report, all_witnesses, common_witnesses = scan(rows, graphs)
        report["local_23_operation_obstruction"] = LOCAL_WITNESS in all_witnesses
        all_checks[label] = report, all_witnesses, common_witnesses

    cut_checks = {}
    for label in base:
        if ".unlink." not in label:
            continue
        intact = label.replace(".unlink.", ".intact.")
        cut_checks[label] = compare_cut(
            rows, base[intact], base[label], all_checks[intact][1], all_checks[label][1]
        )

    january = per_pattern_common_top(
        rows, all_patterns["january_50_5"], base[graph_label("january_50_5", "all", False, False)]
    )
    january["distinct_common_top_observation_pairs"] = len({
        (tuple(case["earlier"]), tuple(case["later"])) for case in january["conflicts"]
    })
    return {
        "controls": controls,
        "partial_unlink": masks, "wrong_index_unlink": wrong,
        "literal_sections": literal_results,
        "recurrence": {key: report for key, (report, _, _) in all_checks.items()},
        "recurrence_changes_after_exception": cut_checks,
        "january_per_pattern_common_top": january,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls-only", action="store_true")
    args = parser.parse_args()
    controls = extra_controls()
    result = {"controls": controls} if args.controls_only else run_followup(controls)
    print(json.dumps(result, separators=(",", ":"), ensure_ascii=True))


if __name__ == "__main__":
    main()
