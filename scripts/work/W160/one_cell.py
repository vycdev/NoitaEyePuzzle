"""Exhaust one-cell repairs of the declared fixed-top return screen."""

import argparse
import json
from collections import Counter
from itertools import product

from audit import RECIPES, checked_catalogue, graph_label, load_rows
from catalogues import Pattern, name
from recurrence import scan, shifted
from relations import LITERAL_SECTION, checked_graph, ordered_pair

EXTRA = {"", LITERAL_SECTION}


def witness_links(witness):
    (a, b), (a_end, b_end) = witness
    assert a_end[1] - a[1] == b_end[1] - b[1]
    return tuple((shifted(a, k), shifted(b, k)) for k in range(1, a_end[1] - a[1] + 1))


def deletable_path_cells(graph, a, b):
    chain = graph.route(a, b)
    assert len(chain) >= 2
    return {
        cell for left, right in zip(chain, chain[1:])
        if not any(k in EXTRA for k, _ in graph.edges[ordered_pair(left, right)])
        for cell in (left, right)
    }


def reachable_after_unlink(replay, a, b, omit):
    if replay.labels[omit] != replay.labels[a]:
        return True
    seen = {a}
    used_columns = set()
    queue = [a]
    while queue:
        cell = queue.pop()
        if cell == b:
            return True
        for key in replay.memberships.get(cell, ()):
            if key in used_columns or (cell == omit and key[0] not in EXTRA):
                continue
            used_columns.add(key)
            for neighbor in replay.columns[key]:
                if neighbor in seen or (neighbor == omit and key[0] not in EXTRA):
                    continue
                seen.add(neighbor)
                queue.append(neighbor)
    return False


def screen(rows, patterns, prefix=False, literal=False):
    base = checked_graph(rows, patterns, "all", prefix=prefix, literal=literal)
    summary, certificates, _ = scan(rows, base)
    required = {certificate: witness_links(certificate) for certificate in certificates}
    all_cells = set(base[0].labels)
    needed_by = [
        set().union(*(deletable_path_cells(base[0], a, b) for a, b in links))
        for links in required.values()
    ]
    candidates = all_cells.intersection(*needed_by)
    retained = {}
    repaired = []
    for omit in sorted(candidates):
        cut = checked_graph(rows, patterns, "all", omit, prefix, literal=literal)
        kept = {
            certificate for certificate, links in required.items()
            if all(cut[0].labels[a] == cut[0].labels[b] for a, b in links)
        }
        retained[omit] = kept
        if not kept:
            cut_summary, survivors, _ = scan(rows, cut)
            assert not survivors
            repaired.append({
                "cell": name(omit),
                "removed_edges": len(base[0].edges) - len(cut[0].edges),
                "removed_closed_pairs": len(base[0].pairs) - len(cut[0].pairs),
                "remaining_runs": cut_summary["maximal_runs"],
            })

    exhaustive = Counter()
    verified_repair_cells = []
    links = set().union(*required.values())
    for omit in sorted(all_cells):
        linked = {link for link in links if reachable_after_unlink(base[1], *link, omit)}
        kept = {certificate for certificate, demand in required.items() if linked.issuperset(demand)}
        exhaustive[len(kept)] += 1
        if not kept:
            verified_repair_cells.append(name(omit))
        if omit in retained:
            assert kept == retained[omit]
        else:
            assert kept
    assert [record["cell"] for record in repaired] == verified_repair_cells
    return {
        "cells_tested": len(all_cells), "baseline_conflicts": summary["distinct_return_conflicts"],
        "shortest_path_candidates": [
            {"cell": name(c), "surviving_observation_pairs": len(retained[c])} for c in sorted(candidates)
        ],
        "remaining_conflicts_histogram": dict(sorted(exhaustive.items())),
        "repairs": repaired,
    }


def run_controls():
    pattern = (Pattern("A..A", ((0, 1), (1, 1))),)
    rows = ((1, 2, 1, 3, 2), (4, 5, 6, 7, 5))
    plain = screen(rows, pattern)
    assert plain["baseline_conflicts"] == 1
    assert [r["cell"] for r in plain["repairs"]] == ["E1:1", "E1:2", "W1:1", "W1:2"]
    identical_body = ((1, 2, 1, 3, 2), (4, 2, 1, 3, 2))
    protected = screen(identical_body, pattern, prefix=True)
    assert protected["baseline_conflicts"] == 1
    assert not protected["repairs"]
    return {"pattern_only": plain, "prefix_protected": protected}


def run_eye(controls):
    rows = load_rows()
    all_patterns = {key: checked_catalogue(rows, recipe)[0] for key, recipe in RECIPES.items()}
    menu = {
        graph_label(key, "all", False, prefix): screen(rows, all_patterns[key], prefix=prefix)
        for key, prefix in product(RECIPES, (False, True))
    }
    menu["constructive_100_2.all.intact.literal_sections"] = screen(
        rows, all_patterns["constructive_100_2"], literal=True
    )
    common = set.intersection(*({record["cell"] for record in v["repairs"]} for v in menu.values()))
    return {"controls": controls, "eye": menu, "common_repairs": sorted(common)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls-only", action="store_true")
    args = parser.parse_args()
    controls = run_controls()
    receipt = {"controls": controls} if args.controls_only else run_eye(controls)
    print(json.dumps(receipt, separators=(",", ":"), ensure_ascii=True))


if __name__ == "__main__":
    main()
