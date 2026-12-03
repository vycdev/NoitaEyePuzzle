"""Cross-check the source inputs, views, and row-local pair coverage."""

import itertools
import json
import time
from collections import Counter
from pathlib import Path
from typing import NamedTuple

import audit_projection as core

GROUPINGS = ("pinned", "restored")
VIEWS = ("combined", "flip_up", "flip_down", "up_only", "down_only")
PINNED_VIEWS = ("combined", "flip_up", "up_only", "down_only")
OPPOSITE = (0, 3, 4, 1, 2)


class Code(NamedTuple):
    index: int
    direction: str
    value: int


def includes(view, direction):
    return not view.endswith("_only") or view == direction + "_only"


def complete_source_groups(rows):
    groups = list(core.source_groups(rows))
    for upper in range(0, len(rows), 2):
        width = len(rows[upper])
        if width % 3 == 2:
            col = width - 2
            groups.append(core.Group(upper // 2, "up", ((upper, col), (upper, col + 1), (upper + 1, col))))
    return sorted(groups, key=lambda group: (group.row_pair,
                                             min(col for _, col in group.coordinates),
                                             group.direction == "down"))


def project_views(rows, eye_map, code_map, ray_codes):
    grid = core.row_grid(rows)
    triangles = core.corpus.triangles(rows)
    retained, _ = core.geometry_groups(triangles)
    negated_codes = {code: code_map[-x, -y] for (x, y), code in code_map.items()}
    assert negated_codes[16] == 8
    assert all(negated_codes[negated] == code for code, negated in negated_codes.items())

    groups_options = (list(core.source_groups(rows)), complete_source_groups(rows))
    canonical_options = (retained, triangles)
    projections = {}
    for grouping, groups, canonical in zip(GROUPINGS, groups_options, canonical_options):
        assert len(groups) == len(canonical)
        for group, triangle in zip(groups, canonical):
            assert group.coordinates == core.geometry_coordinates(triangle)
        for view in VIEWS:
            frame = [[] for _ in rows[::2]]
            for group, triangle in zip(groups, canonical):
                if not includes(view, group.direction):
                    continue
                flip = view == "flip_" + group.direction
                source_code = core.project_source(group.digits(grid), eye_map, code_map)
                if flip:
                    source_code = negated_codes[source_code]
                digits = tuple(OPPOSITE[digit] if flip else digit for digit in triangle["digits"])
                assert source_code == core.project_integer(digits, ray_codes)
                frame[group.row_pair].append(Code(triangle["index"], group.direction, source_code))
            projections[grouping, view] = frame
    return projections


def summarize(projected, grouping, view):
    rows = projected[grouping, view]
    values = [token.value for row in rows for token in row]
    counts = dict(sorted(Counter(values).items()))
    odd_rows = [{"row_pair": index, "code_count": len(row),
                 "unpaired_trigram": row[-1].index, "unpaired_code": row[-1].value}
                for index, row in enumerate(rows) if len(row) % 2]
    restored_count = sum(map(len, projected["restored", view]))
    total_cells = 3 * sum(map(len, projected["restored", "combined"]))
    return {"codes": len(values), "code_histogram": counts, "code16": counts.get(16, 0),
            "cells_covered": 3 * len(values), "full_panel_cells": total_cells,
            "missing_expected_cells": 3 * (restored_count - len(values)),
            "odd_rows": odd_rows, "decimal_pairs": sum(len(row) // 2 for row in rows)}


def decimal_output(rows):
    printed_rows = []
    supplied_pairs = 0
    for row in rows:
        pairs, _ = core.pairs_and_tail([token.value for token in row])
        printed = []
        for left, right in pairs:
            value = core.decimal_pair(left, right)
            assert value == left * (100 if right >= 10 else 10) + right
            if 32 <= value <= 126:
                printed.append(chr(value))
        supplied_pairs += len(pairs)
        printed_rows.append("".join(printed))
    return printed_rows, supplied_pairs


def bundled_rows(name):
    name = name.upper() + ".txt"
    path = core.GENERATED / name
    rows = [[int(digit) for digit in line.strip()]
            for line in path.read_text(encoding="utf-8").splitlines()]
    assert all(value in range(5) for row in rows for value in row)
    return rows, {"filename": name, "bytes": path.stat().st_size, "sha256": core.sha256(path)}


def first_difference(archive, bundled):
    for row_index, (left_row, right_row) in enumerate(itertools.zip_longest(archive, bundled)):
        for col, (left, right) in enumerate(itertools.zip_longest(left_row or [], right_row or [])):
            if left != right:
                return {"row": row_index, "col": col, "archive": left, "bundled": right}
    if len(archive) != len(bundled):
        return {"row_counts": [len(archive), len(bundled)]}
    return None


def summary_table(projected):
    return {f"{grouping}/{view}": summarize(projected, grouping, view)
            for grouping, view in itertools.product(GROUPINGS, VIEWS)}


def verify_primary(panel, baseline):
    result = panel["pinned/combined"]
    assert result["codes"] == baseline["projected_trigrams"]
    assert result["cells_covered"] == baseline["projected_cells"]
    assert result["missing_expected_cells"] == baseline["physical_cells"] - baseline["projected_cells"]
    assert result["code_histogram"] == {int(code): count for code, count in baseline["code_histogram"].items()}


def main():
    start = time.perf_counter()
    maps = (*core.read_source_tables(), core.integer_ray_codes())
    messages = core.corpus.load()
    baseline_path = core.RESULTS / "projection.json"
    baseline = json.loads(baseline_path.read_text(encoding="utf-8"))["panels"]
    report = {}
    decimal_diagnostics = []
    for name, original in zip(core.corpus.NAMES, baseline):
        panel = core.panel_name(name)
        rows = messages[name]["rows"]
        bundled, input_receipt = bundled_rows(name)
        input_receipt["first_difference"] = first_difference(rows, bundled)
        projections = project_views(rows, *maps)
        outcomes = summary_table(projections)
        verify_primary(outcomes, original)
        entry = {"bundled_input": input_receipt, "archived_views": outcomes}
        if input_receipt["first_difference"] is not None:
            try:
                core.corpus.triangles(bundled)
            except ValueError as error:
                entry["bundled_geometry_error"] = str(error)
            else:
                entry["bundled_views"] = summary_table(project_views(bundled, *maps))
        report[panel] = entry
        for view in PINNED_VIEWS:
            printed_rows, supplied = decimal_output(projections["pinned", view])
            assert supplied == outcomes[f"pinned/{view}"]["decimal_pairs"]
            outcomes[f"pinned/{view}"]["printable_decimal_pairs"] = sum(map(len, printed_rows))
            decimal_diagnostics.append(f"{panel} {view}\n" + "\n".join(map(repr, printed_rows)))

    output = core.GENERATED / "decimal_views.txt"
    output.write_text("\n\n".join(decimal_diagnostics) + "\n", encoding="utf-8")
    summary = {"panels": report, "diagnostics": {"bytes": output.stat().st_size, "sha256": core.sha256(output)},
               "runtime_seconds": round(time.perf_counter() - start, 6)}
    (core.RESULTS / "views.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print("Bundled rows differ in", sum(entry["bundled_input"]["first_difference"] is not None
                                    for entry in report.values()), "panels")
    print("Grouping/view: support, code 16, cells covered, expected omitted cells, odd rows:")
    for key in next(iter(report.values()))["archived_views"]:
        records = [entry["archived_views"][key] for entry in report.values()]
        support = {code for record in records for code in record["code_histogram"]}
        print(key, len(support), sum(record["code16"] for record in records),
              sum(record["cells_covered"] for record in records),
              sum(record["missing_expected_cells"] for record in records),
              sum(len(record["odd_rows"]) for record in records))
    print(f"View audit passed in {summary['runtime_seconds']:.6f}s")


if __name__ == "__main__":
    main()
