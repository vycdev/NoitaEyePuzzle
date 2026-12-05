"""Repertoire certificates independent of how any pupil is assigned a wheel."""

import json
from pathlib import Path
from time import perf_counter, process_time

from . import repertoire, replay, row_resets, run


def allowed_emissions(alphabet, palette):
    head, tail = alphabet[:26], alphabet[26:]
    cyclic = [head[i:] + head[:i] + tail for i in range(len(head))]
    result = []
    for d in range(len(alphabet)):
        wheel_positions = repertoire.eligible_positions(alphabet, palette, d)
        allowed = {i for i in range(26, len(alphabet)) if wheel_positions[i]}
        if any(wheel_positions[:26]):
            allowed.update(range(26))
        brute = {
            alphabet.index(emitted)
            for wheel in cyclic
            for source, emitted in zip(alphabet, replay.turned(wheel, d))
            if source in palette
        }
        assert brute == allowed
        result.append(frozenset(allowed))
    return result


def scope(ranks, tables):
    counts = [sum(rank not in allowed for rank in ranks) for allowed in tables]
    return {"minimum_bad": min(counts), "compatible_shifts": sum(n == 0 for n in counts)}


def main():
    utc, t0, c0 = run.utc(), perf_counter(), process_time()
    tables = {name: allowed_emissions(run.ALPHABET, palette)
              for name, palette in repertoire.PALETTES.items()}
    geometry, chart = run.supplied_eye()
    chart_ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    original = json.loads((run.RESULTS / "repertoire.json").read_text(encoding="utf-8"))["bounds"]
    row_reset = json.loads((run.RESULTS / "row_resets.json").read_text(encoding="utf-8"))["bounds"]
    bounds = {}
    views = 0
    for mode, clear in (("canonical", False), ("clear66", True)):
        bounds[mode] = {}
        for name, panel in geometry.items():
            groups = row_resets.csv_groups(panel, chart, clear)
            rows = [tuple(rank for _, rank in group) for group in groups]
            body = tuple(chart_ranks[glyph] for glyph in panel[1][2 if clear else 1:])
            assert tuple(rank for row in rows for rank in row) == body
            bounds[mode][name] = {}
            for key, table in tables.items():
                whole = scope(body, table)
                separately = [scope(row, table) for row in rows]
                assert whole["minimum_bad"] <= original[mode][name][key]["minimum_bad"]
                separate_sum = sum(row["minimum_bad"] for row in separately)
                assert separate_sum <= row_reset[mode][name][key]["sum_row_pair_minimum_bad"]
                bounds[mode][name][key] = {
                    "whole": whole, "rows": separately, "rows_minimum_bad": separate_sum,
                    "incompatible_row_pairs": sum(not row["compatible_shifts"] for row in separately),
                }
                views += (1 + len(rows)) * len(table)
    result = {
        "start_utc": utc, "end_utc": run.utc(),
        "wall_seconds": perf_counter() - t0, "cpu_seconds": process_time() - c0,
        "code": run.pin(Path(__file__).resolve()),
        "independent_emission_table_cells": len(tables) * run.MODULUS**2,
        "views": views, "bounds": bounds,
    }
    run.write_json(run.RESULTS / "no_assignment.json", result)
    print(json.dumps({key: value for key, value in result.items() if key != "bounds"}))


if __name__ == "__main__":
    main()
