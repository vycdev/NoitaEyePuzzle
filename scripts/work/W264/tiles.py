"""Exact local-region cover with canonical block boundaries and independent checks."""

import json
from collections import defaultdict
from itertools import combinations
from time import perf_counter

from replay import load_literal, scan_lines, union_components
from screen import MAPS, RESULT, Panel, inputs, point, region_check, region_geometry, triangles

RULES = ("geometry", "forward", "reverse", "capacity")
CAP_SECONDS = 5
TOYS = (
    (("222", "222"), (True, True, True, True)),
    (("000", "000"), (True, False, False, True)),
    (("010", "101"), (True, False, False, False)),
    (("222222", "222222"), (True, True, True, True)),
    (("222000", "222000"), (True, False, False, True)),
    (("34000", "3000"), (True, True, False, True)),
    (("01000", "0000"), (True, False, True, True)),
    (("222", "222", "22", "2"), (True, False, False, False)),
)


def all_intervals(size):
    return combinations(range(size + 1), 2)


def inventory(panel):
    groups = defaultdict(dict)
    for (r, x), digit in panel.cells.items():
        groups[r // 2, x // 6][r, x] = digit
    rows = 1 + max(r for r, _ in groups)
    cols = 1 + max(c for _, c in groups)
    menus = {rule: [] for rule in RULES}
    rectangles = 0
    for top, stop in all_intervals(rows):
        for left, end in all_intervals(cols):
            contents = {(r, c): groups[r, c] for r in range(top, stop) for c in range(left, end)
                        if (r, c) in groups}
            if not contents:
                continue
            rr, cc = zip(*contents)
            if (min(rr), max(rr) + 1, min(cc), max(cc) + 1) != (top, stop, left, end):
                continue
            rectangles += 1
            pupils = {site: digit for atom in contents.values() for site, digit in atom.items()}
            tile = Panel(panel.name, pupils, panel.trigrams)
            geometry = region_geometry(tile)
            if not all(item["eligible"] and item["clue"] is not None for item in geometry):
                continue
            rect = top, stop, left, end
            menus["geometry"].append(rect)
            exact = region_check(tile, geometry)
            for label in MAPS:
                if all(check["matches"][label] for check in exact):
                    menus[label].append(rect)
            if all(has_capacity(pupils, item, panel.trigrams) for item in geometry):
                menus["capacity"].append(rect)
    return set(groups), rows, cols, menus, rectangles


def has_capacity(pupils, component, trigrams):
    members = set(component["pupils"])
    return any(len({pupils[site] for site in triangle}) == len(component["sizes"])
               for triangle in trigrams if members.issuperset(triangle))


def masks(rect, cols):
    top, stop, left, end = rect
    return sum(1 << (r * cols + c) for r in range(top, stop) for c in range(left, end))


def solve(occupied, cols, rects):
    started = perf_counter()
    target = sum(1 << (r * cols + c) for r, c in occupied)
    choices = {rect: masks(rect, cols) for rect in rects}
    by_atom = {atom: [rect for rect in rects if choices[rect] & (1 << (atom[0] * cols + atom[1]))]
               for atom in sorted(occupied)}
    uncovered = [atom for atom, options in by_atom.items() if not options]
    seen = set()

    def search(used):
        if perf_counter() - started > CAP_SECONDS:
            raise TimeoutError
        if used & target == target:
            return []
        if used in seen:
            return None
        seen.add(used)
        pending = [atom for atom in by_atom if not used & (1 << (atom[0] * cols + atom[1]))]
        options = min(([rect for rect in by_atom[atom] if not used & choices[rect]] for atom in pending),
                      key=len)
        for candidate in options:
            rest = search(used | choices[candidate])
            if rest is not None:
                return [candidate] + rest
        return None

    cover = None
    try:
        if not uncovered:
            cover = search(0)
        decision = "covered" if cover is not None else "impossible"
    except TimeoutError:
        decision = "UNKNOWN"
    return {"decision": decision, "cover": cover, "uncovered_atoms": uncovered,
            "states": len(seen), "seconds": perf_counter() - started}


def independently_inventory(pupils, canonical):
    atoms = {(r // 2, x // 6) for r, x in pupils}
    bands = sorted({r for r, _ in atoms})
    columns = sorted({c for _, c in atoms})
    menus = {rule: set() for rule in RULES}
    visited = 0
    for first in bands:
        for last in bands[bands.index(first):]:
            for left in columns:
                for right in columns[columns.index(left):]:
                    tile = {site for site in pupils if first <= site[0] // 2 <= last
                            and left <= site[1] // 6 <= right}
                    vertical_atoms = {r // 2 for r, _ in tile}
                    horizontal_atoms = {x // 6 for _, x in tile}
                    if not {first, last} <= vertical_atoms or not {left, right} <= horizontal_atoms:
                        continue
                    visited += 1
                    tests = dict.fromkeys(RULES, True)
                    for component in union_components(tile):
                        row_count = len({r for r, _ in component})
                        if len(component) < 6 or row_count < 2:
                            tests["geometry"] = False
                            break
                        member = set(component)
                        clues = [digits for _, coords, digits in canonical if member.issuperset(coords)]
                        if not clues:
                            tests["geometry"] = False
                            break
                        lengths = {length for _, length in scan_lines(member, 0) + scan_lines(member, 1)}
                        tests["forward"] &= lengths == {1 + d for d in clues[0]}
                        tests["reverse"] &= lengths == {5 - d for d in clues[0]}
                        tests["capacity"] &= any(len(set(clue)) == len(lengths) for clue in clues)
                    rect = first, last + 1, left, right + 1
                    if tests["geometry"]:
                        for label, valid in tests.items():
                            if valid:
                                menus[label].add(rect)
    return menus, visited


def grid(rect):
    top, stop, left, end = rect
    return {(r, c) for r in range(top, stop) for c in range(left, end)}


def check_solution(target, tiles, result):
    present = {rect: grid(rect) for rect in tiles}
    if result["decision"] == "covered":
        selected = [present[rect] for rect in result["cover"]]
        assert all(not a & b for a, b in combinations(selected, 2))
        assert target <= set.union(*selected)
        return "cover"
    if result["decision"] == "UNKNOWN":
        return "UNKNOWN"
    if result["uncovered_atoms"]:
        assert all(not any(atom in sites for sites in present.values()) for atom in result["uncovered_atoms"])
        return "missing_atom"

    # Independent exhaustive enumeration fixes the first remaining atom in coordinate order.
    start = perf_counter()

    def exists(remaining, used):
        if perf_counter() - start > CAP_SECONDS:
            raise TimeoutError
        if not remaining:
            return True
        atom = min(remaining)
        return any(exists(remaining - sites, used | sites) for sites in present.values()
                   if atom in sites and not sites & used)

    try:
        assert not exists(target, set())
    except TimeoutError:
        return "UNKNOWN"
    return "exhausted"


def audit(panel, pupils, canonical):
    occupied, rows, cols, available, count = inventory(panel)
    recovered, checked = independently_inventory(pupils, canonical)
    assert count == checked
    checks = {}
    for rule in RULES:
        assert set(available[rule]) == recovered[rule]
        decision = solve(occupied, cols, available[rule])
        decision["replay"] = check_solution(occupied, recovered[rule], decision)
        checks[rule] = {"valid_tiles": len(available[rule]), **decision}
    return {"occupied_atoms": len(occupied), "grid": (rows, cols), "rectangles": count, "rules": checks}


def controls():
    records = []
    for lines, expected in TOYS:
        rows = [list(map(int, line)) for line in lines]
        pupils = {point(r, c): d for r, line in enumerate(rows) for c, d in enumerate(line)}
        canonical = [(item["index"], tuple(point(r, c) for r, c in item["coordinates"]), item["digits"])
                     for item in triangles(rows)]
        panel = Panel("toy", pupils, tuple(coords for _, coords, _ in canonical))
        record = audit(panel, pupils, canonical)
        for rule, can_cover in zip(RULES, expected):
            assert record["rules"][rule]["decision"] == ("covered" if can_cover else "impossible")
        records.append({"lines": lines, "expected": expected, **record})
    return records


def main():
    started = perf_counter()
    planted = controls()
    pupils, canonical = load_literal()
    panels = {panel.name: audit(panel, pupils[panel.name], canonical[panel.name]) for panel in inputs()}
    totals = {rule: sum(record["rules"][rule]["decision"] == "covered" for record in panels.values())
              for rule in RULES}
    output = {"seconds": perf_counter() - started, "cap_seconds_per_search": CAP_SECONDS,
              "controls": planted, "panels": panels, "covers_per_rule": totals}
    (RESULT / "tiles.json").write_text(json.dumps(output, separators=(",", ":")) + "\n")
    print(json.dumps({"covers_per_rule": totals, "seconds": output["seconds"]}))


if __name__ == "__main__":
    main()
