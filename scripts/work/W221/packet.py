"""Can full nine-body synthetic packets satisfy the frozen two-pair criterion?"""

import json
from collections import Counter, defaultdict
from itertools import combinations
from time import perf_counter

import audit
import clock
import geometry
import screen

MOD = 83


def all_options(available, sites):
    keys = sorted((row, offset, order) for item in available for row, offset in [item["site"]]
                  for order, outcome in item["pairs"].items() if outcome == "qualifies")
    for left, right in combinations(keys, 2):
        bodies = {panel for key in (left, right) for panel, _ in sites[key[:2]].legs}
        if len(bodies) == 4:
            yield left, right


def constraints(source, sites, bodies, selection, common):
    raw_nodes = defaultdict(set)
    chart_nodes = defaultdict(set)
    edges = []
    for row, offset, order in selection:
        for (panel, t), version in zip(sites[row, offset].legs, order):
            text = source[version]
            namespace = "global" if common else panel
            for rel, letter in enumerate(text.full, text.start):
                raw = (namespace, bodies[panel][t + rel])
                chart = (panel + "_letter", letter)
                raw_nodes[namespace].add(raw)
                chart_nodes[panel].add(chart)
                edges.append((chart, raw, rel))
    nodes = set().union(*raw_nodes.values(), *chart_nodes.values())
    unequal = [(a, 0, b, 0, reason) for groups, reason in ((raw_nodes, "raw_collision"), (chart_nodes, "letter_collision"))
               for group in groups.values() for a, b in combinations(sorted(group), 2)]
    return sorted(nodes), edges, unequal


def extend_permutation(panel, names, common):
    namespace = "global" if common else panel
    partial = {value: glyph for (group, value), glyph in names.items() if group == namespace}
    if 66 in partial:
        rotation = 66 - partial[66]
    else:
        unused = min(set(range(MOD)) - set(partial.values()))
        rotation = 66 - unused
    partial = {value: (glyph + rotation) % MOD for value, glyph in partial.items()}
    partial[66] = 66
    remaining = sorted(set(range(MOD)) - set(partial.values()))
    permutation = dict(partial)
    permutation.update(zip(sorted(set(range(MOD)) - set(partial)), remaining))
    assert set(permutation) == set(permutation.values()) == set(range(MOD))
    return permutation, rotation


def normalized_carrier(bodies, names, common):
    permutations = {panel: extend_permutation(panel, names, common) for panel in bodies}
    if common:
        values = list(permutations.values())
        assert all(value == values[0] for value in values)
    carriers = {panel: tuple(permutations[panel][0][glyph] for glyph in values) for panel, values in bodies.items()}
    return carriers, permutations


def physical_replay(carriers, physical):
    witnessed = {}
    for panel, values in carriers.items():
        frame = physical[panel]
        new_values = (frame[0][2],) + values
        assert len(new_values) == len(frame)
        grid = {}
        for raw, (coordinates, _, _) in zip(new_values, frame):
            for cell, digit in zip(coordinates, audit.base5(raw)):
                assert cell not in grid
                grid[cell] = digit
        assert len(grid) == 3 * len(frame)
        read_by_cell = [(coordinates, tuple(grid[c] for c in coordinates), glyph)
                        for (coordinates, _, _), glyph in zip(frame, new_values)]
        assert tuple(a * 25 + b * 5 + c for _, (a, b, c), _ in read_by_cell) == new_values
        witnessed[panel] = read_by_cell
    return witnessed


def check_witness(source, sites, selection, carriers, witnessed, names, permutations):
    count = 0
    for row, offset, order in selection:
        for (panel, t), version in zip(sites[row, offset].legs, order):
            rotation = permutations[panel][1]
            passage = source[version]
            chart = {letter: (names[panel + "_letter", letter] + rotation) % MOD for letter in set(passage.full)}
            inverse = {glyph: letter for letter, glyph in chart.items()}
            assert len(chart) == len(inverse)
            replayed = []
            for rel in range(passage.start, passage.stop):
                glyph = carriers[panel][t + rel]
                assert audit.base5(glyph) == witnessed[panel][t + rel + audit.TRIM][1]
                replayed.append(inverse[(glyph - rel) % MOD])
                count += 1
            assert "".join(replayed) == passage.full
    return count


def grade_packet(source, words, menu, sites, rows, selection, bodies, physical, names, common):
    carriers, permutations = normalized_carrier(bodies, names, common)
    for panel, carrier in carriers.items():
        assert carrier[0] == 66 and len(carrier) == len(bodies[panel])
        assert audit.canonical(carrier) == audit.canonical(bodies[panel])
        assert all(a != b for a, b in zip(carrier, carrier[1:]))
    for legs in rows.values():
        left, right = [audit.canonical(carriers[panel][a:b]) for panel, a, b in legs]
        assert left == right

    physical_cells = physical_replay(carriers, physical)
    true_cells = check_witness(source, sites, selection, carriers, physical_cells, names, permutations)
    grades = grade_menu(source, words, menu, selection, carriers, physical_cells)
    grades["supplied_physical_cells"] = true_cells
    grades["permutations"] = {panel: [rp[r] for r in range(MOD)] for panel, (rp, _) in permutations.items()}
    return grades


def grade_menu(source, words, menu, selection, carriers, physical_cells):
    receipt = screen.menu(source, menu, carriers, details=True)
    assert receipt["score"] >= 2
    candidate_keys = {(key[0], key[1], key[2]) for key in selection}
    checks = Counter()
    qualified = []
    for saved in receipt["details"]:
        site = saved["site"]
        forecasts = audit.replay_certificate(words, site["legs"], carriers, physical_cells,
                                              saved["arm"], saved, checks)
        for order, decision in forecasts.items():
            if decision["qualified"]:
                qualified.append(site["legs"])
                candidate_keys.discard((site["identifier"], site["offset"], order))
    assert not candidate_keys and audit.direct_statistics(qualified) == receipt["score"]
    shuffled = screen.source_controls(source, menu, carriers, receipt["score"])
    independent_null_count = audit.audit_source_null(words, receipt["details"], carriers, shuffled)
    numerator, denominator = shuffled["inclusive_tail"]
    return {"selection": selection, "score": receipt["score"], "tail": [numerator, denominator],
            "qualified_original_rule": numerator / denominator <= 0.05,
            "audit": checks, "null_assignments_replayed": independent_null_count,
            "null_score_histogram": Counter(shuffled["scores"])}


def main():
    started = perf_counter()
    rows, bodies, physical = audit.load_frames()
    source, _ = screen.load_sources({})
    words = audit.source_words(audit.load_json(audit.OUT / "primary.json"))
    menu = tuple(clock.atlas_sites(rows, False))
    sites = {(site.identifier, site.offset): site for site in menu}
    local = audit.load_json(audit.OUT / "geometry.json")["arms"]["original"]["details"]
    corpus_options = tuple(all_options(local, sites))
    result = {"candidate_combinations": len(corpus_options), "arms": {}}
    for common in (True, False):
        evaluations, positives, outcomes = [], [], Counter()
        for selection in corpus_options:
            nodes, edges, unequal = constraints(source, sites, bodies, selection, common)
            status, names, branches = geometry.solve(nodes, edges, unequal, MOD, geometry.BRANCH_CAP)
            outcomes[status] += 1
            evaluations.append({"selection": selection, "status": status, "branches": branches})
            if status == "feasible" and len(positives) < 8:
                positives.append(grade_packet(source, words, menu, sites, rows, selection, bodies, physical, names, common))
        result["arms"]["global" if common else "per_body"] = dict(outcomes=outcomes, cases=evaluations, graded=positives)
    result["seconds"] = perf_counter() - started
    (audit.OUT / "packet.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print(json.dumps({arm: {"outcomes": v["outcomes"], "positive_tails": [p["tail"] for p in v["graded"]]}
                      for arm, v in result["arms"].items()}, indent=2))


if __name__ == "__main__":
    main()
