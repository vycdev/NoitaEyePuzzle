"""Fixed W152 transport-feasibility protocol, physical replay, and controls."""

import argparse
import hashlib
import itertools
import json
import random
import resource
import subprocess
import sys
import time
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RESULTS = ROOT / "results/work/W152"
GENERATED = ROOT / "generated/work_W152"
PRIOR = ROOT / "results/work/W131"
sys.path.insert(0, str(HERE.parent / "W131"))

from screen import IDS, PAIRS, P, arrow_menu, fields, read_eye, support_controls
from overlap import affine_composition, audit_triangle, place_plant, positions, triangles
from triangle import test as triangle_test

TINY_SEED = 202612031521
OVERLAP_SEED = 202612031522
UNCLOSED_PAIRS = ((10, 14), (10, 17), (14, 17))
FAMILIES = ("AGL", "QR")
EXCLUDED = set("ICX")
FIRST_CAP = 20_000
CPU_CAP = 2_400


def cpu_seconds():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time() + children.ru_utime + children.ru_stime


def read_json(path):
    return json.loads(path.read_text())


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name, value):
    path = RESULTS / (name + ".json")
    payload = (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()
    assert len(payload) < 1024**2, (path, len(payload))
    path.write_bytes(payload)


def chart_complete(partial, alphabet):
    p = len(alphabet)
    missing = sorted(set(alphabet) - partial.keys())
    unused = sorted(set(range(p)) - set(partial.values()))
    total = {**partial, **dict(zip(missing, unused))}
    assert sorted(total) == list(alphabet) and sorted(total.values()) == list(range(p))
    return total


def replay(alphabet, chart, slopes, shifts, rows):
    p = len(alphabet)
    assert sorted(chart) == list(alphabet) and sorted(chart.values()) == list(range(p))
    assert len(slopes) == len(shifts) == len(rows)
    checked = 0
    for a, b, row in zip(slopes, shifts, rows):
        assert 0 < a < p and 0 <= b < p
        for source, target in row:
            assert chart[target] == (a * chart[source] + b) % p
            checked += 1
    return checked


def menu(p, family="AGL"):
    return tuple(itertools.product(fields(p, family), repeat=2))


@dataclass(frozen=True)
class Case:
    name: str
    alphabet: tuple
    arrows: tuple
    rows: tuple
    physical: tuple
    slopes: tuple = ()
    mode: str = "all"

    @property
    def eligible(self):
        return self.slopes or menu(len(self.alphabet))

    def encode(self):
        yield (self.name, len(self.alphabet), self.mode, len(self.slopes))
        yield self.alphabet
        for arrows in self.arrows:
            yield (len(arrows), *itertools.chain.from_iterable(arrows))
        yield from self.slopes


def registered_case(name, alphabet, rows, physical, pair, premise, slopes=(), mode="all"):
    kept = []
    for passage in pair:
        counts = Counter(rows[passage])
        kept.append({a for a, count in counts.items() if premise == "W" or count >= 2})
    selected = tuple(tuple(a for a in rows[i] if a in allow) for i, allow in zip(pair, kept))
    replay_rows = tuple(tuple(a for a in physical[i] if a in allow) for i, allow in zip(pair, kept))
    assert selected == replay_rows
    return Case(name, alphabet, tuple(tuple(dict.fromkeys(r)) for r in selected),
                selected, replay_rows, slopes, mode)


class Native:
    def __init__(self, prior_cpu):
        self.begun = time.monotonic()
        self.start_cpu = cpu_seconds()
        self.prior_cpu = prior_cpu

    @property
    def cpu(self):
        return self.prior_cpu + cpu_seconds() - self.start_cpu

    def run(self, cases, route, cap=FIRST_CAP, allowance=CPU_CAP):
        cases = tuple(cases)
        by_name = {case.name: case for case in cases}
        menus = {case.name: case.eligible for case in cases}
        assert len(by_name) == len(cases)
        packet = "\n".join(" ".join(map(str, row)) for case in cases for row in case.encode())
        effective = max(0, min(allowance, CPU_CAP - self.cpu - 4))
        command = [str(GENERATED / "packing"), route, str(effective), str(cap)]
        done = subprocess.run(command, input=packet, text=True, capture_output=True, check=True)
        results = {case.name: {"witnesses": [], "route": route} for case in cases}
        for line in done.stdout.splitlines():
            kind, name, *rest = line.split()
            result, case = results[name], by_name[name]
            slopes = menus[name]
            if kind == "C":
                nodes, intercepts, packable, runtime, trace = rest
                assert len(trace) == len(slopes)
                result.update(nodes=int(nodes), intercepts=int(intercepts), packable=int(packable),
                              cpu_seconds=float(runtime), trace=trace, counts=dict(Counter(trace)))
                assert [i for i, status in enumerate(trace) if status == "S"] == [
                    w["cell_index"] for w in result["witnesses"]]
                continue
            assert kind == "W"
            index, b0, b1, *chart = map(int, rest)
            partial = dict(zip(chart[::2], chart[1::2]))
            assert len(partial) * 2 == len(chart) and len(set(partial.values())) == len(partial)
            full = chart_complete(partial, case.alphabet)
            checked = replay(case.alphabet, full, slopes[index], (b0, b1), case.rows)
            independent = replay(case.alphabet, full, slopes[index], (b0, b1), case.physical)
            assert checked == independent
            result["witnesses"].append({
                "cell_index": index, "slopes": slopes[index], "intercepts": [b0, b1],
                "rows_replayed": independent, "chart": full, "constrained_labels": len(partial),
            })
        assert all("trace" in record for record in results.values())
        return results

    def checkpoint(self):
        return {"aggregate_cpu_seconds": round(self.cpu, 6), "cpu_ceiling": CPU_CAP,
                "wall_seconds_this_invocation": round(time.monotonic() - self.begun, 6)}


def f5_cases():
    rng = random.Random(TINY_SEED)
    values = tuple(range(5))
    for index in range(128):
        if index < 16:
            labels = [rng.sample(values, rng.randrange(6)) for _ in range(2)]
            maps = tuple(tuple((x, x) for x in group) for group in labels)
            stratum = "self_or_empty"
        elif index < 64:
            sizes = tuple(rng.randrange(6) for _ in range(2))
            maps = tuple(tuple(zip(rng.sample(values, size), rng.sample(values, size))) for size in sizes)
            stratum = "partial_bijections"
        else:
            chart = rng.sample(values, len(values))
            inverse = {x: i for i, x in enumerate(chart)}
            images = []
            for _ in range(2):
                a, b = rng.randrange(1, 5), rng.randrange(5)
                images.append([inverse[(a * x + b) % 5] for x in chart])
            stratum = "affine"
            if index >= 96:
                x, y = rng.sample(values, 2)
                images[1][x], images[1][y] = images[1][y], images[1][x]
                stratum = "transposed"
            maps = tuple(tuple((x, image[x]) for x in rng.sample(values, rng.randrange(2, 6)))
                         for image in images)
        yield Case(f"tiny.{index}", values, maps, maps, maps), stratum


def f5_oracle(case):
    options = set()
    for chart in itertools.permutations(case.alphabet):
        slopes = []
        for arrows in case.arrows:
            slopes.append([a for a in range(1, 5)
                           if len({(chart[y] - a * chart[x]) % 5 for x, y in arrows}) <= 1])
        options.update(itertools.product(*slopes))
    return options


def tiny_control(native):
    generated = dict((case.name, (case, stratum)) for case, stratum in f5_cases())
    cases = tuple(case for case, _ in generated.values())
    oracle = {case.name: f5_oracle(case) for case in cases}
    counters = {}
    for route in ("primary", "cover"):
        observed = native.run(cases, route, allowance=25)
        counters[route] = Counter()
        for name, result in observed.items():
            case, stratum = generated[name]
            for slopes, status in zip(case.eligible, result["trace"]):
                assert status in EXCLUDED or status == "S", (name, slopes, route, status)
                assert (status == "S") == (slopes in oracle[name]), (name, slopes, route, status)
                counters[route][stratum, status] += 1
    return {"packets": 128, "cells_per_route": 128 * 16, "bijections_per_packet": 120,
            "seed": TINY_SEED, "totals": {route: {f"{s}.{v}": n for (s, v), n in counts.items()}
                                         for route, counts in counters.items()}}


def audit_priors(alphabet, rows, physical):
    history = read_json(PRIOR / "main.json")
    assert history["input"]["rows"] == {
        str(i): [list(edge) for edge in packet] for i, packet in rows.items()
    }
    prior_witnesses = {}
    for pair in PAIRS[:3]:
        key = f"eye.{pair[0]}.{pair[1]}.W"
        case = registered_case(key, alphabet, rows, physical, pair, "W")
        witness = history["eye"][key]["witnesses"]["QR"]
        chart = chart_complete({int(k): v for k, v in witness["chart"].items()}, alphabet)
        assert all(pow(a, 41, P) == 1 for a in witness["slopes"])
        n = replay(alphabet, chart, witness["slopes"], witness["intercepts"], case.rows)
        assert n == replay(alphabet, chart, witness["slopes"], witness["intercepts"], case.physical)
        prior_witnesses[key] = {"slopes": witness["slopes"], "aligned_cells_replayed": n}

    repeat = read_json(PRIOR / "joint_repeat_witness.json")
    chart = {int(k): v for k, v in repeat["full_chart"].items()}
    kept = [{edge for edge, n in Counter(rows[i]).items() if n >= 2} for i in IDS]
    repeat_evidence = tuple(tuple(a for a in rows[i] if a in keep) for i, keep in zip(IDS, kept))
    repeat_physical = tuple(tuple(a for a in physical[i] if a in keep) for i, keep in zip(IDS, kept))
    n = replay(alphabet, chart, (1, 1, 1, 1), (2, 6, 4, 1), repeat_evidence)
    assert n == replay(alphabet, chart, (1, 1, 1, 1), (2, 6, 4, 1), repeat_physical)

    old_certificate = read_json(PRIOR / "triangle.json")["minimum_proof"]
    chosen = tuple((offset, i, tuple(edge)) for offset, i, edge in old_certificate["certificate_arrows"])
    assert len(chosen) == old_certificate["minimum_singletons"] == 4
    proof, evidence = triangle_test(rows, physical, chosen)
    assert json.loads(json.dumps(proof)) == old_certificate["certificate"]
    positioned = {i: dict(positions) for i, positions in evidence.items()}
    for offset, i, arrow in chosen:
        assert positioned[i][offset] == rows[i][offset] == physical[i][offset] == arrow
    maps = {i: dict(positions.values()) for i, positions in positioned.items()}
    for source in (40, 60):
        assert maps[14][maps[8][source]] == maps[10][source]
    assert maps[14][maps[8][26]] == 73 and maps[10][26] == 54

    return history, {"old_pair_witnesses": prior_witnesses, "joint_R_cells": n,
                     "three_map_certificate": {"added": chosen, "agreement_starts": [40, 60],
                                               "conflict_start": 26, "outputs": [73, 54]},
                     "historical_sha256": {name: sha256(PRIOR / name)
                                           for name in ("main.json", "joint_repeat_witness.json",
                                                        "triangle.json")}}


def fresh_packets(alphabet):
    rng = random.Random(OVERLAP_SEED)
    windows = positions()
    overlaps = triangles(windows)
    for index in range(8):
        family = "QR" if index < 4 else "AGL"
        coordinates = rng.sample(range(P), P)
        inverse = {x: i for i, x in enumerate(coordinates)}
        truth = {i: (rng.choice(fields(P, family)), rng.randrange(P)) for i in (8, 14, 17)}
        truth[10] = affine_composition(truth[14], truth[8])
        maps = [tuple(inverse[(truth[i][0] * x + truth[i][1]) % P] for x in coordinates) for i in IDS]
        placed, components = place_plant(windows, maps, rng)
        packet = {i: tuple((alphabet[placed[x]], alphabet[placed[y]]) for x, y in w)
                  for i, w in zip(IDS, windows)}
        assert audit_triangle(tuple(packet.values()), overlaps, windows) == {
            pos: alphabet[label] for pos, label in placed.items()
        }
        chart = dict(zip(alphabet, coordinates))
        yield f"fresh{index}", packet, truth, chart, components


def supplied_controls(native, alphabet, rows, history):
    old_names = {name for name, result in history["supplied_controls"].items()
                 if name.endswith(".W") and result["routes"] == ["U", "U"]}
    old_cases, fresh_cases, truth_audits = [], [], {}
    for name, packet, truth, chart in support_controls(alphabet, rows):
        if not truth:
            continue
        for pair in PAIRS:
            key = f"{name}.{pair[0]}.{pair[1]}.W"
            if key not in old_names:
                continue
            slopes, shifts = zip(*(truth[i] for i in pair))
            assert list(slopes) == history["supplied_controls"][key]["slopes"]
            case = registered_case(key, alphabet, packet, packet, pair, "W", (slopes,))
            old_cases.append(case)
            truth_audits[key] = replay(alphabet, chart, slopes, shifts, case.physical)
    assert {case.name for case in old_cases} == old_names

    fresh_packets_info = {}
    for name, packet, truth, chart, components in fresh_packets(alphabet):
        _, singles = arrow_menu(packet, (8, 10, 14))
        joint, _ = triangle_test(packet, packet, singles)
        assert joint["status"] != "excluded"
        fresh_packets_info[name] = {"physical_components": components, "truth": truth,
                                    "joint_check": joint["status"]}
        for pair in PAIRS:
            slopes, shifts = zip(*(truth[i] for i in pair))
            for premise in ("R", "W"):
                key = f"{name}.{pair[0]}.{pair[1]}.{premise}"
                case = registered_case(key, alphabet, packet, packet, pair, premise, (slopes,))
                fresh_cases.append(case)
                truth_audits[key] = replay(alphabet, chart, slopes, shifts, case.physical)

    groups = {"old_capped_W": old_cases, "fresh_overlap": fresh_cases}
    control_info = {"supplied_truth_rows": truth_audits, "fresh_packets": fresh_packets_info,
                    "seed": OVERLAP_SEED, "outcomes": {}}
    control_witnesses = {}
    for name, cases in groups.items():
        control_info["outcomes"][name] = {}
        for route in ("primary", "cover"):
            results = native.run(cases, route, allowance=170)
            for record in results.values():
                assert record["trace"] not in EXCLUDED, (name, route, record)
            outcomes = {key: {k: v for k, v in record.items() if k != "witnesses"}
                        for key, record in results.items()}
            summary = Counter(v["trace"] for v in results.values())
            control_info["outcomes"][name][route] = {"counts": summary, "cases": outcomes}
            control_witnesses[f"{name}.{route}"] = {k: v["witnesses"] for k, v in results.items()
                                                     if v["witnesses"]}
            print(f"{name} {route}: {dict(summary)} at {native.cpu:.2f} CPU s", flush=True)
    save("control_witnesses", control_witnesses)
    return control_info


def dispositions(trace, slopes, family):
    square_values = set(fields(P, "QR"))
    eligible = [status for status, pair in zip(trace, slopes)
                if family == "AGL" or set(pair) <= square_values]
    if "S" in eligible:
        return "compatible"
    if all(status in EXCLUDED for status in eligible):
        return "exhausted"
    return "UNKNOWN"


def solve_eyes(native, alphabet, rows, physical):
    detail = {}
    for pair in UNCLOSED_PAIRS:
        name = f"eye.{pair[0]}.{pair[1]}.W"
        case = registered_case(name, alphabet, rows, physical, pair, "W", mode="exist")
        allowance = min(180, max(0, (CPU_CAP - native.cpu - 300) / 3))
        base = native.run((case,), "primary", allowance=allowance)[name]
        status = list(base["trace"])
        witnesses = list(base["witnesses"])
        slopes = case.eligible
        attempts = [{"kind": "primary initial", **base}]
        for multiplier in (10, 100):
            open_families = {family for family in FAMILIES
                             if dispositions(status, slopes, family) == "UNKNOWN"}
            if not open_families:
                break
            squares = set(fields(P, "QR"))
            pending = [i for i, cell in enumerate(status) if cell in "UN"
                       and ("AGL" in open_families or set(slopes[i]) <= squares)]
            primary_budget = max(0, CPU_CAP - native.cpu - 300)
            if not pending or primary_budget < 30:
                break
            selected = tuple(slopes[i] for i in pending)
            retry = registered_case(name, alphabet, rows, physical, pair, "W", selected, "exist")
            revised = native.run((retry,), "primary", cap=FIRST_CAP * multiplier,
                                 allowance=min(140, primary_budget))[name]
            for i, value in zip(pending, revised["trace"]):
                status[i] = value
            for witness in revised["witnesses"]:
                witness["full_menu_cell_index"] = pending[witness["cell_index"]]
            witnesses.extend(revised["witnesses"])
            attempts.append({"kind": f"primary retry {multiplier}", "selected_indices": pending,
                             **revised})
        verdict = {}
        for family in FAMILIES:
            state = dispositions(status, slopes, family)
            if state == "exhausted":
                check = registered_case(name, alphabet, rows, physical, pair, "W", menu(P, family))
                checked = native.run((check,), "cover", cap=FIRST_CAP * 10, allowance=300)[name]
                attempts.append({"kind": f"independent {family} exhaustion replay", **checked})
                assert "S" not in checked["trace"], (name, family, "route disagreement")
                state = "excluded" if set(checked["trace"]) <= EXCLUDED else "UNKNOWN"
            verdict[family] = state
        detail[name] = {"verdict": verdict, "attempts": attempts, "combined_trace": "".join(status),
                        "counts": dict(Counter(status)), "witnesses": witnesses}
        save("eyes", {"pairs": detail, **native.checkpoint()})
        print(f"{name}: {verdict} {dict(Counter(status))} at {native.cpu:.2f} CPU s", flush=True)
    return detail


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior-cpu", type=float, default=0)
    args = parser.parse_args()
    native = Native(args.prior_cpu)
    tiny = tiny_control(native)
    save("tiny", {**tiny, **native.checkpoint()})
    print(f"F5: {tiny['cells_per_route']} matched cells per route", flush=True)

    alphabet, rows, physical, input_audit = read_eye()
    history, prior = audit_priors(alphabet, rows, physical)
    save("provenance", {"input": input_audit, "prior": prior, **native.checkpoint()})
    print("Physical extraction and W131 witnesses and obstruction replayed", flush=True)

    controls = supplied_controls(native, alphabet, rows, history)
    save("controls", {**controls, **native.checkpoint()})
    solve_eyes(native, alphabet, rows, physical)


if __name__ == "__main__":
    main()
