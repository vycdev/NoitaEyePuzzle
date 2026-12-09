"""Rebuild and color the conflicts, and qualify the coupled chart directions."""

import argparse
from collections import defaultdict
from itertools import combinations
from random import Random
from time import process_time

from bank import (CAP, GENERATED, PRIME, RESULTS, SEED, Columns, chart_seed, conflict_graph,
                  difference, glyph_pairs, independent_projection, load, projected, save, value)
from frontier_replay import link_set
from physical_links import replay_closure, restored
from qualify_bank import plant
from run_bank import input_to_native, ledger, read_parameters, setup_case


def color(adjacency):
    remaining = set(range(len(adjacency)))
    masks = [0] * len(adjacency)
    degrees = [bin(bits).count("1") for bits in adjacency]
    colors = {}
    while remaining:
        at = max(remaining, key=lambda a: (bin(masks[a]).count("1"), degrees[a], -a))
        hue = 0
        while masks[at] >> hue & 1:
            hue += 1
        colors[at] = hue
        remaining.remove(at)
        neighbors = adjacency[at]
        while neighbors:
            bit = neighbors & -neighbors
            other = bit.bit_length() - 1
            masks[other] |= 1 << hue
            neighbors ^= bit
    return colors


def shared_variables(glyphs):
    panels = defaultdict(set)
    for (p, _), row in glyphs.items():
        for variable in row:
            panels[variable].add(p)
    return {v for v, scope in panels.items() if len(scope) > 1}


def control_input():
    audit, selection, _ = plant(Random(SEED + 1000), 29)
    menu = Columns(audit.rows, audit.columns, ())
    _, glyphs, actions, _, _ = projected(menu, set(audit.columns), PRIME, process_time() + 15)
    seed = chart_seed(menu, selection["witness"], actions, PRIME)
    input_to_native("control", glyphs, actions, seed)
    # A direction varying the two parameters in opposite senses preserves
    # their sum. Both individual variables also have a private observation.
    overlap = {(panel, site): {0: site, 1: site} if site else {}
               for panel in range(9) for site in range(11)}
    overlap[0, 11] = {0: 1}
    overlap[1, 11] = {1: 1}
    shifts = {i: {0: i, 1: i} for i in range(1, 11)}
    input_to_native("control2", overlap, shifts, {0: 1, 1: 5})


def chart_input(ordinal):
    lines = (GENERATED / f"case{ordinal}.txt").read_text().splitlines()
    lines[1] = (GENERATED / f"chart{ordinal}.txt").read_text().splitlines()[-1].strip()
    (GENERATED / f"start{ordinal}.txt").write_text("\n".join(lines) + "\n")


def companion_report():
    began = process_time()
    cases = []
    search_cpu = 0.0
    for row in ledger():
        ordinal = row["ordinal"]
        menu, audit, mask, kept, archived = setup_case(ordinal)
        primary = projected(menu, kept, PRIME, process_time() + 20)
        words, glyphs, actions, _, _ = primary
        independent = independent_projection(menu, audit, kept, PRIME, primary, process_time() + 20)
        _, ig, ia = independent

        before = process_time()
        reps, edges, _ = conflict_graph(glyphs, actions, PRIME)
        search_cpu += process_time() - before

        other_reps, other_edges, _ = conflict_graph(ig, ia, PRIME)
        assert reps == other_reps and edges == other_edges
        indices = {tuple(sorted(ia[action].items())): i for i, action in enumerate(reps)}
        labels = audit.labels(kept)
        restoration_checks = []
        added = 0
        for left, right in sorted(link_set(audit, ()) - link_set(audit, mask)):
            candidates = restored(audit, kept, mask, (left, right))
            if not candidates:
                continue
            column = min(candidates)
            assert replay_closure(audit, kept, set(audit.columns[column]), (left, right))
            a, b = [indices[tuple(sorted(ia[labels[cell]].items()))] for cell in (left, right)]
            assert a != b
            new = not (other_edges[a] >> b & 1)
            restoration_checks.append((left, right, column, new))
            if new:
                other_edges[a] |= 1 << b
                other_edges[b] |= 1 << a
                added += 1
        before = process_time()
        colors = color(other_edges)
        search_cpu += process_time() - before
        checked = 0
        for i, j in combinations(range(len(edges)), 2):
            if other_edges[i] >> j & 1:
                assert colors[i] != colors[j]
                checked += 1
        assert checked == row["conflict_edges"] + added
        shared = shared_variables(glyphs)
        certified = {action for action, expression in actions.items() if expression.keys() <= shared}
        core_pairs = sum(difference(glyphs[a], glyphs[b], PRIME).keys() <= shared
                         for a, b in glyph_pairs(glyphs))
        counts = {"archived": len({d for a, d in archived["action_scalars"] if a in certified})}
        for label in ("chart", "coupled"):
            result_path = RESULTS / f"{label}{ordinal}.json"
            if not result_path.exists():
                continue
            record = load(result_path)
            parameters = read_parameters(ordinal, GENERATED / f"{label}{ordinal}.txt")
            scalars = dict(record["witness"]["action_scalars"])
            physical_parameters = chart_seed(menu, record["witness"], actions, PRIME)
            assert all(physical_parameters[column] == v for column, v in parameters.items())
            full = set(scalars.values())
            required = {scalars[a] for a in certified}
            recomputed = {value(actions[a], parameters, PRIME) for a in certified}
            assert recomputed == required and len(full) == record["repertoire"]
            independently_seen = set()
            for p, (deck, physical, action_word) in enumerate(zip(
                    record["witness"]["reset_decks"], audit.rows, words)):
                locations = {glyph: k for k, glyph in enumerate(deck)}
                for t in range(1, len(physical)):
                    action = action_word[t]
                    if action in certified:
                        step = (locations[physical[t]] - locations[physical[t - 1]]) % PRIME
                        assert step == scalars[action]
                        independently_seen.add(step)
            assert independently_seen == required
            counts[label] = len(required)
        color_count = max(colors.values()) + 1
        cases.append({"ordinal": ordinal, "mask": mask, "colored_vertices": len(reps),
                      "colors": color_count, "pairwise_relaxation_passes": color_count <= CAP,
                      "edges_replayed": checked, "coloring": sorted((reps[k], c) for k, c in colors.items()),
                      "restoration_checks": restoration_checks, "added_edges": added,
                      "shared_only_actions": len(certified), "shared_only_subrepertoires": counts,
                      "shared_only_pairs": core_pairs})
        print(ordinal, "colored", color_count, "core", len(certified), counts, "restored",
              len(restoration_checks), "new", added, flush=True)
    save(RESULTS / "companions.json", {"cases": cases, "search_cpu": search_cpu,
                                     "replay_cpu": process_time() - began - search_cpu})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("control", "input", "report"))
    parser.add_argument("--ordinal", type=int)
    args = parser.parse_args()
    if args.stage == "control":
        control_input()
    elif args.stage == "input":
        chart_input(args.ordinal)
    else:
        companion_report()
