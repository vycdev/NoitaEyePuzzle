"""Full W slope census, independent negative audit, and shared-slope check."""

import argparse
import itertools
import json
from collections import Counter

from study import (
    Case, EXCLUDED, FAMILIES, FIRST_CAP, GENERATED, Native, P, PAIRS,
    fields, menu, read_eye, registered_case, save, sha256,
)

CELLS = menu(P)
INDICES = {slopes: i for i, slopes in enumerate(CELLS)}
BATCH = 128
PER_ROUTE_CALL_CPU = 32


def interval_controls(native):
    alphabet = tuple(range(P))
    cases = []
    expected = {}
    for m in range(2, 10):
        length = P - m
        path = tuple((x, x + 1) for x in range(length - 1))
        seats = tuple(range(length, P))
        for d in (m - 1, m):
            name = f"interval.{m}.{d}"
            relative = tuple((x, y) for x, y in itertools.permutations(seats, 2)
                             if (y - x) % P == d)
            maps = path, ((0, d), (length, length + 1))
            cases.append(Case(name, alphabet, maps, maps, maps, ((1, 1),)))
            expected[name] = {"m": m, "shift": d, "oracle_witnesses": relative,
                              "oracle_assignments_checked": m * (m - 1)}
    for route in ("primary", "cover"):
        observed = native.run(cases, route, allowance=30)
        for name, result in observed.items():
            expected_status = "S" if expected[name]["oracle_witnesses"] else "X"
            assert result["trace"] == expected_status, (name, route, result)
            assert result["packable"] and result["nodes"]
            expected[name][route] = result
    return expected


def common_slopes(resolved):
    squares = fields(P, "QR")
    compatible, potential, first = 0, 0, None
    for a8, a14, a17 in itertools.product(squares, repeat=3):
        a10 = a14 * a8 % P
        slopes = dict(zip((8, 10, 14, 17), (a8, a10, a14, a17)))
        cells = tuple(INDICES[slopes[left], slopes[right]] for left, right in PAIRS)
        verdicts = tuple(resolved[pair][index] for pair, index in zip(PAIRS, cells))
        if "X" in verdicts:
            continue
        potential += 1
        if set(verdicts) != {"S"}:
            continue
        compatible += 1
        if first is None:
            first = {"slopes": slopes, "cells": cells}
    return {"menu": len(squares)**3, "verified": compatible,
            "possible_including_unknown": potential, "first": first}


def summarize(native, records, witnesses, bulk_path):
    resolved = {pair: v["combined"] for pair, v in records.items()}
    tuples = common_slopes(resolved)
    if tuples["first"]:
        tuples["first"]["pair_witnesses"] = {
            f"{left}.{right}": witnesses[(left, right), i]
            for (left, right), i in zip(PAIRS, tuples["first"]["cells"])
        }
    summary = {}
    squares = set(fields(P, "QR"))
    for pair, record in records.items():
        name = f"{pair[0]}.{pair[1]}"
        summary[name] = {key: ("".join(value) if isinstance(value, list) else value)
                         for key, value in record.items()}
        summary[name]["counts"] = {
            family: Counter(status for status, slopes in zip(record["combined"], CELLS)
                            if family == "AGL" or set(slopes) <= squares)
            for family in FAMILIES
        }
    return {"pairs": summary, "shared_composition_slopes": tuples,
            "bulk": {"path": str(bulk_path.relative_to(GENERATED.parent.parent)),
                     "size": bulk_path.stat().st_size, "sha256": sha256(bulk_path)},
            **native.checkpoint()}


def run_census(native, alphabet, rows, physical):
    records = {pair: {"primary": ["N"] * len(CELLS), "cover": ["N"] * len(CELLS),
                      "combined": ["U"] * len(CELLS), "primary_cpu": 0.0, "cover_cpu": 0.0}
               for pair in PAIRS}
    witnesses = {}
    bulk_path = GENERATED / "w_series.jsonl"
    with bulk_path.open("w") as bulk:
        for iteration, start in enumerate(range(0, len(CELLS), BATCH)):
            selection = tuple(range(start, min(start + BATCH, len(CELLS))))
            for pair in PAIRS:
                if native.cpu > 2330:
                    break
                record = records[pair]
                name = f"eye.{pair[0]}.{pair[1]}.W"
                case = registered_case(name, alphabet, rows, physical, pair, "W",
                                       tuple(CELLS[i] for i in selection))
                result = native.run((case,), "primary", allowance=PER_ROUTE_CALL_CPU)[name]
                record["primary_cpu"] += result["cpu_seconds"]
                for i, status in zip(selection, result["trace"]):
                    record["primary"][i] = status
                for witness in result["witnesses"]:
                    i = selection[witness["cell_index"]]
                    record["combined"][i] = "S"
                    witnesses[pair, i] = {"full_menu_cell_index": i, **witness}
                    bulk.write(json.dumps({"pair": pair, **witnesses[pair, i]},
                                          separators=(",", ":")) + "\n")

                pending = tuple(i for i in selection if record["primary"][i] in EXCLUDED)
                if pending:
                    case = registered_case(name, alphabet, rows, physical, pair, "W",
                                           tuple(CELLS[i] for i in pending))
                    checked = native.run((case,), "cover", allowance=PER_ROUTE_CALL_CPU)[name]
                    assert not checked["witnesses"], (name, "independent route found a counterexample")
                    record["cover_cpu"] += checked["cpu_seconds"]
                    for i, status in zip(pending, checked["trace"]):
                        record["cover"][i] = status
                        if status in EXCLUDED:
                            record["combined"][i] = "X"
            if iteration % 8 == 0 or selection[-1] == len(CELLS) - 1 or native.cpu > 2330:
                bulk.flush()
                detail = summarize(native, records, witnesses, bulk_path)
                save("census", detail)
                columns = [dict(Counter(r["combined"])) for r in records.values()]
                print(f"Through slope cell {selection[-1] + 1}: {columns} at {native.cpu:.2f} CPU s",
                      flush=True)
            if native.cpu > 2330:
                break
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior-cpu", type=float, required=True)
    args = parser.parse_args()
    native = Native(args.prior_cpu)
    controls = interval_controls(native)
    save("interval_controls", {"cases": controls, **native.checkpoint()})
    print("Both routes agreed with all 16 interval controls", flush=True)
    alphabet, rows, physical, _ = read_eye()
    run_census(native, alphabet, rows, physical)


if __name__ == "__main__":
    main()
