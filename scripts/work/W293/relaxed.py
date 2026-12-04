"""Census three necessary placement checks, with an independent route for each count."""

import ctypes
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
import random
import subprocess
import time

from engine import COMMON_TYPES, Demands, INT, MASK_POINTER, U64, file_pin
from framing import BULK, CEILING, FRAME_PIN, FRONTIER, PERIOD, RESULTS, frames, receipts

primary_spec = spec_from_file_location("w293_primary", Path(__file__).with_name("run.py"))
primary = module_from_spec(primary_spec)
primary_spec.loader.exec_module(primary)
cpu, proof_models, utc, write_receipt = primary.cpu, primary.proof_models, primary.utc, primary.write_receipt

SECONDS = 120.0
STAGES = ("no_empty_origin", "enough_distinct_labels", "hall_through_three")
SEED = "W293|relaxed-census|0"


def load():
    source = Path(__file__).with_suffix(".cpp")
    binary = BULK / "relaxed.dylib"
    subprocess.run(["c++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror",
                    "-dynamiclib", str(source), "-o", str(binary)], check=True)
    lib = ctypes.CDLL(str(binary))
    lib.relaxed_counts.argtypes = [*COMMON_TYPES, ctypes.c_double, MASK_POINTER]
    lib.relaxed_counts.restype = INT
    lib.relaxed_levels.argtypes = [INT, MASK_POINTER, ctypes.POINTER(INT)]
    lib.relaxed_levels.restype = None
    return lib


def neighborhoods(ticks, labels, anchor, support, period):
    return {origin: {label for label in labels[anchor + 1:]
                     if {(origin + tick) % period for tick in ticks[label]} <= support}
            for origin in range(1, period)}


def literal_level(graph):
    if not all(graph.values()):
        return 0
    rows = list(graph.values())
    if len(set.union(*rows)) < len(rows):
        return 1
    for size in (2, 3):
        if any(len(set.union(*subset)) < size for subset in combinations(rows, size)):
            return 2
    return 3


def brute_fits(domains, used=frozenset()):
    if not domains:
        return True
    return any(brute_fits(domains[1:], used | {label}) for label in domains[0] - used)


def matching_certificate(graph):
    owner = {}

    def augment(origin, seen):
        for label in sorted(graph[origin] - seen):
            if label in seen:
                continue
            seen.add(label)
            if label not in owner or augment(owner[label], seen):
                owner[label] = origin
                return True
        return False

    for origin in sorted(graph, key=lambda x: (len(graph[x]), x)):
        augment(origin, set())
    candidates = []
    for origin in set(graph) - set(owner.values()):
        reached = {origin}
        while True:
            adjacent = set.union(*(graph[row] for row in reached))
            if adjacent - owner.keys():
                raise ValueError("An augmenting path was missed")
            expanded = reached | {owner[label] for label in adjacent}
            if expanded == reached:
                break
            reached = expanded
        if len(adjacent) >= len(reached):
            raise ValueError("Proposed alternating Hall witness has no deficiency")
        candidates.append((sorted(reached), sorted(adjacent)))
    if not candidates:
        return len(owner), None
    hall, adjacent = min(candidates, key=lambda row: (len(row[0]), row[0]))
    return len(owner), {"origins": hall, "neighbors": adjacent}


def row_data(native, model, route, anchor, cap, deadline):
    remaining = deadline - cpu()
    if remaining <= 0:
        raise TimeoutError("Relaxation route reached 120 CPU seconds")
    output = (U64 * 7)()
    status = native.relaxed_counts(*model.params(anchor, cap, route), remaining, output)
    if status == -1:
        raise TimeoutError("Native relaxation census reached its CPU limit")
    if status != 0:
        raise ValueError("Invalid relaxation census input")
    if output[0] != model.support_menu(anchor, cap) or list(output[:4]) != sorted(output[:4], reverse=True):
        raise ValueError("Relaxation menus are incomplete or not nested")
    return list(output)


def qualification(native, route, deadline):
    rng = random.Random(SEED)
    thresholds = masks = fitted = 0
    for period in (7, 3):
        for _ in range(2):
            ticks = {label: set(rng.sample(range(period), rng.randint(1, min(period, 3))))
                     for label in range(period + 2)}
            model = Demands(ticks, period)
            for anchor in range(3):
                fixed = {tick % period for tick in ticks[model.labels[anchor]]}
                optional = set(range(period)) - fixed
                for cap in range(period + 1):
                    counts = [0] * 4
                    best = [0] * 3
                    for remainder in combinations(sorted(optional), cap - len(fixed)) if cap >= len(fixed) else ():
                        support = fixed | set(remainder)
                        graph = neighborhoods(ticks, model.labels, anchor, support, period)
                        level = literal_level(graph)
                        size, hall = matching_certificate(graph)
                        feasible = brute_fits(sorted(graph.values(), key=len))
                        if (size == period - 1) != feasible or (hall is None) != feasible:
                            raise ValueError("Exhaustive tiny matching disagrees with Hall certificate")
                        if feasible and level != 3:
                            raise ValueError("A local condition rejected a true tiny placement")
                        fitted += feasible
                        masks += 1
                        counts[0] += 1
                        for stage in range(level):
                            counts[stage + 1] += 1
                            best[stage] = max(best[stage], sum(1 << x for x in support))
                    if row_data(native, model, route, anchor, cap, deadline) != [*counts, *best]:
                        raise ValueError("Native relaxation census disagrees with tiny literal support census")
                    thresholds += 1
    pair = [1, 1, 6, 12]
    triple = [3, 3, 3, 28, 28]
    saturated = [1, 2, 4, 8, 16]
    for graph, expected in ((pair, 2), (triple, 2), (saturated, 3)):
        output = (INT * 2)()
        native.relaxed_levels(len(graph), (U64 * len(graph))(*graph), output)
        if list(output) != [expected, expected]:
            raise ValueError("Pair, triple or saturated Hall graph misclassified")
    return {"thresholds": thresholds, "literal_supports": masks, "full_matchings": fitted,
            "explicit_graphs": 3}


def check_example(models, anchor, stage, raw):
    support = {site for site in range(PERIOD) if raw & (1 << site)}
    evidence = []
    for model in models.values():
        residue = {tick % PERIOD for tick in model.ticks[model.labels[anchor]]}
        if len(support) != CEILING or not residue <= support:
            raise ValueError("Selected relaxed support violates the anchor")
        graph = neighborhoods(model.ticks, model.labels, anchor, support, PERIOD)
        level = literal_level(graph)
        size, hall = matching_certificate(graph)
        if level <= stage or hall is None:
            raise ValueError("Relaxed support fails its arm or fits the full placement")
        actual = set.union(*(graph[row] for row in hall["origins"]))
        if actual != set(hall["neighbors"]) or len(actual) >= len(hall["origins"]):
            raise ValueError("Relaxation example lacks a directly checked Hall obstruction")
        evidence.append({"relaxation_level": level, "matching_size": size,
                         "nonempty_origins": sum(bool(row) for row in graph.values()),
                         "viable_labels": len(set.union(*graph.values())), "hall": hall})
    if evidence[0] != evidence[1]:
        raise ValueError("JSON and CSV relaxation evidence disagree")
    return {"sites": sorted(support), **evidence[0]}


def main():
    before, wall = cpu(), time.monotonic()
    receipts()
    original = json.loads((RESULTS / "decision.json").read_bytes())
    if original["status"] != "FLOOR_49" or original["frame_sha256"] != FRAME_PIN:
        raise ValueError("Relaxation study requires the completed original floor")
    left, right, _ = frames()
    native = load()
    setup = cpu() - before
    comparisons = []
    report = {"utc_started": utc(), "routes": [], "reference": file_pin(RESULTS / "decision.json"),
              "source_pins": {Path(__file__).name: file_pin(Path(__file__)),
                              "relaxed.cpp": file_pin(Path(__file__).with_suffix(".cpp"))},
              "setup_cpu_seconds": setup, "frame_sha256": FRAME_PIN, "status": "COMPLETE"}
    for mode, name in enumerate(("half_mask_census", "descending_exclusion_tree")):
        started = cpu()
        deadline = started + SECONDS
        models = proof_models(left, right, mode, PERIOD)
        model = next(iter(models.values()))
        route = {"name": name, "anchors": [], "cpu_limit": SECONDS}
        report["routes"].append(route)
        try:
            route["controls"] = qualification(native, mode, deadline)
            for anchor in FRONTIER:
                output = row_data(native, model, mode, anchor, CEILING, deadline)
                row = {"rank": anchor, "label": model.labels[anchor], "menu": output[0],
                       "counts": dict(zip(STAGES, output[1:4], strict=True)),
                       "examples": {
                           arm: check_example(models, anchor, stage, output[4 + stage])
                           for stage, arm in enumerate(STAGES) if output[1 + stage]
                       }}
                route["anchors"].append(row)
                print(name, anchor, output[1:4], flush=True)
        except TimeoutError as error:
            report.update(status="UNKNOWN", reason=str(error))
        route["cpu_seconds"] = cpu() - started
        if route["cpu_seconds"] > SECONDS:
            report.update(status="UNKNOWN", reason="Relaxation route reached 120 CPU seconds")
        comparisons.append(route["anchors"])
    if report["status"] == "COMPLETE":
        if comparisons[0] != comparisons[1]:
            raise ValueError("Independent relaxation counts or supports differ")
        report["menu_per_route"] = sum(row["menu"] for row in comparisons[0])
        if report["menu_per_route"] != original["menu_per_direction"]:
            raise ValueError("Relaxation study used a different support menu")
        report["survivors"] = {arm: sum(row["counts"][arm] for row in comparisons[0]) for arm in STAGES}
    report.update(utc_finished=utc(), cpu_seconds=cpu() - before, elapsed_seconds=time.monotonic() - wall)
    write_receipt("relaxations", report)
    print(report["status"], report.get("survivors"), flush=True)


if __name__ == "__main__":
    main()
