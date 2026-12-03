"""Exact pairwise compatibility with common affine actions and two physical anchors."""

import argparse
import itertools
import subprocess
from collections import Counter
from dataclasses import dataclass, replace

from census import INDICES
from study import (
    CPU_CAP, EXCLUDED, FIRST_CAP, GENERATED, IDS, Native, P, PAIRS, RESULTS,
    chart_complete, f5_cases, fields, fresh_packets, read_eye, read_json,
    registered_case, replay, save,
)


@dataclass(frozen=True)
class Anchored:
    case: object
    anchors: tuple
    slopes: tuple
    shifts: tuple = ()

    @property
    def eligible(self):
        return self.shifts or tuple(itertools.product(range(len(self.case.alphabet)), repeat=2))

    def encode(self):
        case = self.case
        yield case.name, len(case.alphabet), len(self.shifts)
        yield case.alphabet
        yield (*self.anchors, *([-1] * (2 - len(self.anchors))), *self.slopes)
        for group in case.arrows:
            yield (len(group), *itertools.chain.from_iterable(group))
        yield from self.shifts


def check(native, cases, route, allowance=120, executable="anchored"):
    cases = tuple(cases)
    by_name = {group.case.name: group for group in cases}
    menus = {name: group.eligible for name, group in by_name.items()}
    packet = "\n".join(" ".join(map(str, row)) for group in cases for row in group.encode())
    remaining = max(0, min(allowance, CPU_CAP - native.cpu - 4))
    command = [str(GENERATED / executable), route, str(remaining), str(FIRST_CAP)]
    done = subprocess.run(command, input=packet, text=True, capture_output=True, check=True)
    parsed = {name: {"witnesses": {}} for name in by_name}
    for line in done.stdout.splitlines():
        kind, name, *rest = line.split()
        record, group = parsed[name], by_name[name]
        if kind == "C":
            nodes, runtime, trace = rest
            assert len(trace) == len(menus[name])
            assert set(record["witnesses"]) == {i for i, status in enumerate(trace) if status == "S"}
            record.update(nodes=int(nodes), runtime=float(runtime), trace=trace, counts=Counter(trace))
            continue
        assert kind == "W"
        i, *raw = map(int, rest)
        partial = dict(zip(raw[::2], raw[1::2]))
        assert 2 * len(partial) == len(raw) and len(set(partial.values())) == len(partial)
        chart = chart_complete(partial, group.case.alphabet)
        assert tuple(chart[a] for a in group.anchors) == tuple(range(len(group.anchors)))
        shifts = menus[name][i]
        n = replay(group.case.alphabet, chart, group.slopes, shifts, group.case.rows)
        assert n == replay(group.case.alphabet, chart, group.slopes, shifts, group.case.physical)
        record["witnesses"][i] = {"chart": chart, "slopes": group.slopes, "intercepts": shifts,
                                  "aligned_cells_replayed_per_input": n}
    assert all("trace" in record for record in parsed.values())
    return parsed


def fixed_f5(native):
    cases, expected = [], {}
    for case, _ in f5_cases():
        p = len(case.alphabet)
        charts = [coordinates for coordinates in itertools.permutations(range(p))
                  if coordinates[:2] == (0, 1)]
        assert len(charts) == 6
        for slopes in itertools.product(range(1, p), repeat=2):
            name = f"{case.name}.{slopes[0]}.{slopes[1]}"
            anchored = Anchored(replace(case, name=name), (0, 1), slopes)
            options = set()
            for chart in charts:
                intercepts = []
                for a, arrows in zip(slopes, case.arrows):
                    implied = {(chart[y] - a * chart[x]) % p for x, y in arrows}
                    intercepts.append(range(p) if not implied else implied if len(implied) == 1 else ())
                options.update(itertools.product(*intercepts))
            cases.append(anchored)
            expected[name] = options
    totals = {}
    for route in ("primary", "cover"):
        audit = check(native, cases, route, allowance=35)
        counts = Counter()
        for case in cases:
            name = case.case.name
            trace = audit[name]["trace"]
            assert set(trace) <= EXCLUDED | {"S"}
            assert {b for b, status in zip(case.eligible, trace) if status == "S"} == expected[name]
            counts.update(trace)
        totals[route] = counts
    return {"packets": 128, "cells_per_route": 128 * 16 * 25, "gauged_bijections": 6,
            "counts": totals}


def fixed_plants(native, alphabet, anchors):
    cases = []
    supplied = {}
    for name, packet, truth, chart, _ in fresh_packets(alphabet):
        zero, one = (chart[a] for a in anchors)
        scale = pow((one - zero) % P, -1, P)
        normal = {label: (value - zero) * scale % P for label, value in chart.items()}
        for pair in PAIRS:
            slopes, shifts = zip(*(truth[i] for i in pair))
            intercepts = tuple((b + (a - 1) * zero) * scale % P for a, b in zip(slopes, shifts))
            key = f"{name}.{pair[0]}.{pair[1]}"
            case = registered_case(key, alphabet, packet, packet, pair, "W")
            supplied[key] = {"physical_cells": replay(alphabet, normal, slopes, intercepts, case.physical),
                             "slopes": slopes, "intercepts": intercepts}
            cases.append(Anchored(case, anchors, slopes, (intercepts,)))
    totals = {}
    for route in ("primary", "cover"):
        audit = check(native, cases, route, allowance=35)
        totals[route] = Counter(record["trace"] for record in audit.values())
        assert not set(totals[route]) & EXCLUDED
    return {"truth": supplied, "totals": totals}


def selected_slopes():
    census = read_json(RESULTS / "census.json")
    traces = {pair: census["pairs"][f"{pair[0]}.{pair[1]}"]["combined"] for pair in PAIRS}
    passed = []
    for a8, a14, a17 in itertools.product(fields(P, "QR"), repeat=3):
        a10 = a14 * a8 % P
        slopes = dict(zip(IDS, (a8, a10, a14, a17)))
        if all(traces[pair][INDICES[slopes[pair[0]], slopes[pair[1]]]] == "S" for pair in PAIRS):
            passed.append(slopes)
    assert len(passed) == census["shared_composition_slopes"]["verified"]
    return passed[:8]


def decide_intercepts(slopes, pair_results):
    trace = tuple(pair_results[pair]["combined"] for pair in PAIRS)
    maps = tuple(pair_results[pair]["witnesses"] for pair in PAIRS)

    compatible = possible = 0
    first = None
    for b8, b14, b17 in itertools.product(range(P), repeat=3):
        b10 = (slopes[14] * b8 + b14) % P
        indices = b8 * P + b10, b8 * P + b14, b8 * P + b17, b10 * P + b14, b10 * P + b17, b14 * P + b17
        statuses = tuple(row[i] for row, i in zip(trace, indices))
        if "X" in statuses:
            continue
        possible += 1
        if set(statuses) != {"S"}:
            continue
        compatible += 1
        if first is None:
            first = {"intercepts": dict(zip(IDS, (b8, b10, b14, b17))),
                     "pair_witnesses": {f"{left}.{right}": ws[i]
                                        for (left, right), ws, i in zip(PAIRS, maps, indices)}}
    return {"menu": P**3, "verified": compatible, "possible_including_unknown": possible, "first": first}


def eye_anchor_scan(native, alphabet, rows, physical, anchors):
    readings = []
    for index, slopes in enumerate(selected_slopes()):
        cases = []
        for left, right in PAIRS:
            name = f"anchored.{index}.{left}.{right}"
            case = registered_case(name, alphabet, rows, physical, (left, right), "W")
            cases.append(Anchored(case, anchors, (slopes[left], slopes[right])))
        primary = check(native, cases, "primary")
        cover = check(native, cases, "cover")
        records = {}
        for pair, group in zip(PAIRS, cases):
            name = group.case.name
            x, y = primary[name], cover[name]
            combined = []
            for v, w in zip(x["trace"], y["trace"]):
                assert not (v == "S" and w in EXCLUDED) and not (w == "S" and v in EXCLUDED)
                if v == "S" or w == "S":
                    combined.append("S")
                elif v in EXCLUDED and w in EXCLUDED:
                    combined.append("X")
                else:
                    combined.append("U")
            records[pair] = {"combined": "".join(combined),
                             "witnesses": {**y["witnesses"], **x["witnesses"]},
                             "detail": [x["counts"], y["counts"]],
                             "traces": [x["trace"], y["trace"]],
                             "nodes": [x["nodes"], y["nodes"]],
                             "cpu": [x["runtime"], y["runtime"]]}
        choice = decide_intercepts(slopes, records)
        result = {"slopes": slopes, "anchor_pair": anchors, "common_intercepts": choice,
                  "pairs": {f"{left}.{right}": {key: value for key, value in records[left, right].items()
                                               if key != "witnesses"}
                            for left, right in PAIRS}}
        readings.append({"slopes": slopes, "verified": choice["verified"],
                         "possible": choice["possible_including_unknown"]})
        save(f"anchor_{index}", {**result, **native.checkpoint()})
        print(f"Anchors {anchors}, slopes {slopes}: {choice['verified']} verified, "
              f"{choice['possible_including_unknown']} possible at {native.cpu:.2f} CPU s", flush=True)
    save("anchors", {"anchor_pair": anchors, "tuples": readings, **native.checkpoint()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior-cpu", required=True, type=float)
    args = parser.parse_args()
    native = Native(args.prior_cpu)
    f5 = fixed_f5(native)
    alphabet, rows, physical, _ = read_eye()
    common_labels = set.intersection(*(set(itertools.chain.from_iterable(rows[i])) for i in IDS))
    anchors = tuple(sorted(common_labels)[:2])
    assert len(anchors) == 2
    positives = fixed_plants(native, alphabet, anchors)
    save("anchor_controls", {"F5": f5, "fresh_overlap": positives, **native.checkpoint()})
    print(f"Anchored F5 and F83 controls complete for {anchors}", flush=True)
    eye_anchor_scan(native, alphabet, rows, physical, anchors)


if __name__ == "__main__":
    main()
