"""Certified maximum consistent aligned subsets for the frozen maxim."""

import json
import random
import sys
from collections import Counter, defaultdict
from itertools import combinations
from time import perf_counter

from native_charts import (LAWS, PARTITIONS, Law, Window, all_windows, corrected, matches_by_pair,
                           phase_layout, physical_metadata, teach)
from screen import (DIAL, FIRST, OUT, SECOND, all_sites, draw_chart, emit, pairwise, physical_sites, read_inputs)

BASELINES = (Law("injective-flat", "one"), Law("injective-pulse", "one", pulse=1))
PREDICTIVE = (*BASELINES, *LAWS)
BUDGET = 4
MINIMUM = 8
TERMINAL = 7


def certified_matching(weights):
    """Max weight partial assignment by augmenting paths and a checked dual certificate."""
    if not weights or not weights[0]:
        return 0
    rows, columns = len(weights), max(len(weights), len(weights[0]))
    cost = [tuple(-value for value in row) + (0,) * (columns - len(row)) for row in weights]
    u = [0] * (rows + 1)
    v = [0] * (columns + 1)
    assigned_row = [0] * (columns + 1)
    predecessor = [0] * (columns + 1)
    for r in range(1, rows + 1):
        assigned_row[0] = r
        column = 0
        seen = [False] * (columns + 1)
        distances = [float("inf")] * (columns + 1)
        while True:
            seen[column] = True
            row = assigned_row[column]
            distance, next_column = float("inf"), 0
            for j in range(1, columns + 1):
                if seen[j]:
                    continue
                reduced = cost[row - 1][j - 1] - u[row] - v[j]
                if reduced < distances[j]:
                    distances[j] = reduced
                    predecessor[j] = column
                if distances[j] < distance:
                    distance, next_column = distances[j], j
            assert next_column > 0
            for j in range(columns + 1):
                if seen[j]:
                    u[assigned_row[j]] += distance
                    v[j] -= distance
                else:
                    distances[j] -= distance
            column = next_column
            if assigned_row[column] == 0:
                break
        while column:
            before = predecessor[column]
            assigned_row[column] = assigned_row[before]
            column = before

    # The second pass checks only the certificate, independently of the augmenting-path decisions.
    assignment = [(r, j) for j, r in enumerate(assigned_row[1:], 1) if r]
    assert sorted(r for r, _ in assignment) == list(range(1, rows + 1))
    assert all(v[j] <= 0 and (assigned_row[j] or v[j] == 0) for j in range(1, columns + 1))
    assert all(u[r] + v[j] <= c for r, row in enumerate(cost, 1) for j, c in enumerate(row, 1))
    assert all(cost[r - 1][j - 1] == u[r] + v[j] for r, j in assignment)
    optimum = sum(cost[r - 1][j - 1] for r, j in assignment)
    assert optimum == sum(u[1:]) + sum(v[1:])
    return -optimum


def minimum_omissions(text, cells, homophones):
    weights = defaultdict(Counter)
    for letter, (group, glyph) in zip(text, cells):
        weights[group][letter, glyph] += 1
    retained = 0
    for histogram in weights.values():
        letters = sorted({letter for letter, _ in histogram})
        glyphs = sorted({glyph for _, glyph in histogram})
        if homophones:
            retained += sum(max(histogram[letter, glyph] for letter in letters) for glyph in glyphs)
        else:
            retained += certified_matching([[histogram[letter, glyph] for glyph in glyphs] for letter in letters])
    return len(text) - retained


def opportunity(text, cells, cut):
    earlier = set(zip(text[:cut], cells[:cut]))
    return tuple(i for i in range(cut, len(text)) if (text[i], cells[i]) in earlier)


def conflicts(text, cells, homophones):
    return tuple((i, j) for i in range(len(text)) for j in range(i)
                 if cells[i][0] == cells[j][0] and
                 ((cells[i][1] == cells[j][1] and text[i] != text[j]) or
                  (not homophones and text[i] == text[j] and cells[i][1] != cells[j][1])))


def inverse_component_minimum(text, cells):
    """Independent inverse audit by grouping chart-equal vertices, then conflict degree."""
    groups = defaultdict(list)
    for i, corrected_pair in enumerate(cells):
        groups[corrected_pair].append(i)
    omitted = 0
    for members in groups.values():
        # Every component's remaining vertices must lie in one independent letter class.
        omitted += min(sum(text[j] != text[i] for j in members) for i in members)
    return omitted


def retained_transfer(text, cells, removed, cut):
    left = {(text[i], cells[i]) for i in range(cut) if i not in removed}
    return tuple(i for i in range(cut, len(text)) if i not in removed and (text[i], cells[i]) in left)


def branch_omissions(text, cells, homophones, cut, budget, min_credit, final_width):
    """Exact bounded search. Every remaining edge needs an omitted endpoint."""
    violations = conflicts(text, cells, homophones)
    terminal_start = len(text) - final_width
    work = [frozenset()]
    reviewed = set()
    while work:
        removed = work.pop()
        if removed in reviewed:
            continue
        reviewed.add(removed)
        predicted = retained_transfer(text, cells, removed, cut)
        if len(predicted) < min_credit or not any(i >= terminal_start for i in predicted):
            continue
        edge = next(((a, b) for a, b in violations if a not in removed and b not in removed), None)
        if edge is None:
            return tuple(sorted(removed)), predicted
        if len(removed) < budget:
            for i in edge:
                if i < terminal_start:
                    work.append(removed | {i})
    return None


def exhaustive_omissions(text, cells, homophones, cut, budget, min_credit, final_width):
    terminal_start = len(text) - final_width
    for count in range(budget + 1):
        for drop in combinations(range(terminal_start), count):
            keep = set(range(len(text))) - set(drop)
            stencil = "".join(text[i] for i in sorted(keep))
            observed = tuple(cells[i] for i in sorted(keep))
            if teach(stencil, observed, homophones) is None:
                continue
            matched = tuple(j for j in sorted(keep) if j >= cut and any(
                i < cut and text[i] == text[j] and cells[i] == cells[j] for i in keep))
            if len(matched) >= min_credit and any(j >= terminal_start for j in matched):
                return drop, matched
    return None


def exhaustive_minimum(text, cells, homophones):
    for count in range(len(text) + 1):
        for keep in combinations(range(len(text)), len(text) - count):
            if matches_by_pair("".join(text[i] for i in keep), tuple(cells[i] for i in keep), homophones):
                return count
    raise AssertionError("the empty matching is always feasible")


def verify_keep(text, cells, homophones, cut, removed, budget, min_credit, final_width):
    terminal_start = len(text) - final_width
    assert len(removed) <= budget and all(i < terminal_start for i in removed)
    observed = tuple(cell for i, cell in enumerate(cells) if i not in removed)
    stencil = "".join(token for i, token in enumerate(text) if i not in removed)
    assert teach(stencil, observed, homophones) is not None
    assert matches_by_pair(stencil, observed, homophones)
    predicted = retained_transfer(text, cells, removed, cut)
    assert len(predicted) >= min_credit and any(i >= terminal_start for i in predicted)
    return predicted


def tiny_checks(rng):
    summary = Counter()
    for trial in range(96):
        cut = 4 + trial % 3
        width = cut + 4 + (trial // 2) % 3
        homophones = trial % 2 == 0
        groups = 1 + (trial // 2) % 2
        text = "".join(rng.choices("ABCD", k=width))
        cells = tuple((group, ord(letter) - ord("A") if trial % 3 else rng.randrange(5))
                      for group, letter in zip(rng.choices(range(groups), k=width), text))
        if trial % 3 == 1:
            corrupt = rng.randrange(width)
            cells = cells[:corrupt] + ((cells[corrupt][0], rng.randrange(5)),) + cells[corrupt + 1:]
        expected = exhaustive_minimum(text, cells, homophones)
        assert expected == minimum_omissions(text, cells, homophones)
        if homophones:
            assert expected == inverse_component_minimum(text, cells)
        reference = exhaustive_omissions(text, cells, homophones, cut, 2, 2, 3)
        outcome = branch_omissions(text, cells, homophones, cut, 2, 2, 3)
        assert (reference is None) == (outcome is None)
        if outcome is not None:
            assert outcome[1] == verify_keep(text, cells, homophones, cut, outcome[0], 2, 2, 3)
        summary["pass"] += 1
        summary["with_retained_transfer"] += outcome is not None
        summary["had_conflicts"] += expected > 0
    return summary


def full_checks(rng):
    stencil = FIRST + SECOND
    cut = len(FIRST)
    targets = [SECOND.index(letter) for letter in "JDAFC"]
    records = []
    for homophones in (False, True):
        for shift in (0, 1):
            for i in range(24):
                edits = i % 5 if i < 12 else 5
                for _ in range(1000):
                    chart = draw_chart(stencil, rng)
                    left = list(emit(FIRST, chart))
                    if homophones:
                        left[11] = rng.choice(sorted(set(DIAL) - set(chart.values())))
                    right = list(emit(SECOND, chart, shift))
                    chosen = rng.sample(sorted(set(FIRST) - {"R"}), len(targets))
                    for target, letter in zip(targets[:edits], chosen):
                        right[target] = (chart[letter] + shift) % 83
                    if not any(a == b for a, b in pairwise(tuple(left) + tuple(right))):
                        break
                    if not homophones and [j for j, (a, b) in enumerate(pairwise(left + right)) if a == b] == [10]:
                        break
                else:
                    raise RuntimeError("could not draw an aligned control")
                normalized = tuple((None, value) for value in left) + tuple((None, (value - shift) % 83) for value in right)
                assigned = {cut + index for index in targets[:edits]}
                edge_set = set(conflicts(stencil, normalized, homophones))
                certificates = [(cut + target, FIRST.index(letter)) for target, letter in zip(targets[:edits], chosen)]
                assert set(certificates) <= edge_set
                assert len({index for pair in certificates for index in pair}) == 2 * edits
                expected = minimum_omissions(stencil, normalized, homophones)
                assert expected == edits
                if homophones:
                    assert expected == inverse_component_minimum(stencil, normalized)
                outcome = branch_omissions(stencil, normalized, homophones, cut, BUDGET, MINIMUM, TERMINAL)
                assert (outcome is not None) == (edits <= BUDGET)
                if outcome is not None:
                    verify_keep(stencil, normalized, homophones, cut, assigned, BUDGET, MINIMUM, TERMINAL)
                    verify_keep(stencil, normalized, homophones, cut, outcome[0], BUDGET, MINIMUM, TERMINAL)
                records.append({"homophones": homophones, "shift": shift, "minimum": expected,
                                "admitted": outcome is not None})
    return records


def describe(records):
    summary = {}
    for scope, rows in records.items():
        summary[scope] = {"placements": len(rows), "minimum_histogram": dict(Counter(row[0] for row in rows)),
                          "transfer_histogram": dict(Counter(row[1] for row in rows)),
                          "through_four": sum(row[0] <= BUDGET for row in rows),
                          "opportunity_floor_and_terminal": sum(row[1] >= MINIMUM and row[2] for row in rows),
                          "within_budget_and_opportunity": sum(row[0] <= BUDGET and row[1] >= MINIMUM and row[2]
                                                               for row in rows)}
    return summary


def main(start_utc):
    started = perf_counter()
    rng = random.Random("W402:aligned-omissions:v1")
    tiny = tiny_checks(rng)
    controls = full_checks(rng)
    eye, csv_eye, tags, lengths = read_inputs()
    faces, csv_faces, csv_rows = physical_metadata(lengths)
    sites = all_sites(tags, len(FIRST), len(SECOND))
    assert sites == physical_sites(lengths, len(FIRST), len(SECOND))
    native = {Window(site.panel, site.left_start, site.gap) for site in sites if site.left_start >= 2}
    registered = {Window(site.panel, site.left_start, site.gap) for site in sites if site.join < 2 and site.left_start >= 2}
    windows = all_windows(lengths)
    stencil, cut = FIRST + SECOND, len(FIRST)
    summaries, candidates = {}, []
    for law in (*PREDICTIVE, *PARTITIONS):
        records = {"all": [], "native": [], "registered": []}
        minima, maximums = [], []
        for window in windows:
            actual = window.take(eye)
            layout = phase_layout(law, window, tags, faces)
            first, second = [corrected(leg, phase) for leg, phase in zip(actual, layout)]
            csv_layout = phase_layout(law, window, csv_rows, csv_faces)
            reference = tuple((chart, (glyph + 83 - phase) % 83) for leg, groups in zip(window.take(csv_eye), csv_layout)
                              for glyph, (chart, phase) in zip(leg, groups))
            assert first + second == reference
            minimum = minimum_omissions(stencil, first + second, law.homophones)
            if law.homophones:
                assert minimum == inverse_component_minimum(stencil, reference)
            possible = opportunity(stencil, first + second, cut)
            assert possible == tuple(cut + j for j, (token, (chart, glyph)) in enumerate(zip(SECOND, reference[cut:]))
                                     if any(token == token2 and chart == chart2 and glyph == glyph2
                                            for token2, (chart2, glyph2) in zip(FIRST, reference[:cut])))
            terminal = any(i >= len(stencil) - TERMINAL for i in possible)
            value = (minimum, len(possible), terminal)
            records["all"].append(value)
            if window in native:
                records["native"].append(value)
            if window in registered:
                records["registered"].append(value)
            minima.append((minimum, window))
            maximums.append((len(possible), window))
            if law in PREDICTIVE and minimum <= BUDGET and len(possible) >= MINIMUM and terminal:
                outcome = branch_omissions(stencil, first + second, law.homophones, cut, BUDGET, MINIMUM, TERMINAL)
                independent = exhaustive_omissions(stencil, reference, law.homophones, cut, BUDGET, MINIMUM, TERMINAL)
                assert (outcome is None) == (independent is None)
                candidates.append({"law": law.name, **window.record(), "minimum": minimum,
                                   "transfer_ceiling": len(possible), "omissions_and_transfer": outcome})
        summary = describe(records)
        smallest, largest = min(value for value, _ in minima), max(value for value, _ in maximums)
        summary["minimizing_sites"] = [window.record() for value, window in minima if value == smallest]
        summary["transfer_ceiling_sites"] = [window.record() for value, window in maximums if value == largest]
        summaries[law.name] = summary
    payload = {"start_utc": start_utc, "runtime_seconds": perf_counter() - started,
               "aligned_budget": BUDGET, "menu_size": len(windows) * (len(PREDICTIVE) + len(PARTITIONS)),
               "tiny": tiny, "full_controls": controls, "eyes": summaries, "branch_candidates": candidates}
    (OUT / "aligned.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"runtime_seconds": payload["runtime_seconds"], "menu_size": payload["menu_size"],
                      "tiny": tiny, "branch_candidates": len(candidates), "eyes": {name: {
                          scope: [min(row["minimum_histogram"]), row["through_four"],
                                  max(row["transfer_histogram"]), row["within_budget_and_opportunity"]]
                          for scope, row in result.items() if scope in ("all", "native", "registered")}
                          for name, result in summaries.items()}}, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
