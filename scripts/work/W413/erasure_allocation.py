"""Combine independently checked local erasure bounds by integer allocation."""

from collections import Counter
from itertools import combinations, combinations_with_replacement
import json
import os
from pathlib import Path
from random import Random
from runpy import run_path
import subprocess
from time import perf_counter, process_time

ERASURE = run_path(str(Path(__file__).with_name("erasures.py")))
BULK, NOTE, RESULTS, WIDTHS = (ERASURE[key] for key in ("BULK", "NOTE", "RESULTS", "WIDTHS"))
carriers, check_freeze, digest, now, save = (ERASURE[key] for key in ("carriers", "check_freeze", "digest", "now", "save"))
fits_budget, literal, pack_primary = (ERASURE[key] for key in ("fits_budget", "literal", "pack_primary"))
from feasibility import PERIOD, SIZE, starts

HERE = Path(__file__).resolve().parent
WIDTH = 28
BUDGETS = (4, 8)
CPU_CAP = 600
ROUTE_CAP = 20
NODE_CAP = 200_000
FLAGS = ("-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror")


class Cap(RuntimeError):
    pass


def allocate(unary, demands, budget, total_end, single=False):
    """Branch on an unsatisfied triple over integer erasure counts."""
    initial = process_time()
    limit = min(initial + ROUTE_CAP, total_end)
    counts, dead, visited, used = unary.copy(), set(), 0, set()

    def visit(left):
        nonlocal visited
        visited += 1
        if visited > NODE_CAP or process_time() >= limit:
            raise Cap
        key = tuple(counts)
        if key in dead:
            return None
        branch = None
        shortage = 0
        for a, b, c, requested in demands:
            needed = requested - counts[a] - counts[b] - counts[c]
            if needed > shortage:
                branch, shortage = (a, b, c, requested), needed
                if single:
                    break
        if branch is None:
            return key
        used.add(branch)
        if shortage > left:
            dead.add(key)
            return None
        a, b, c, _ = branch
        extension = 1 if single else shortage
        for u in range(extension, -1, -1):
            for v in range(extension - u, -1, -1):
                w = extension - u - v
                counts[a] += u
                counts[b] += v
                counts[c] += w
                hit = visit(left - extension)
                counts[a] -= u
                counts[b] -= v
                counts[c] -= w
                if hit is not None:
                    return hit
        dead.add(key)
        return None

    try:
        extra = budget - sum(unary)
        witness = visit(extra) if extra >= 0 else None
    except Cap:
        return {"decision": "cap", "nodes": visited}
    return {"decision": "survives" if witness is not None else "excluded", "nodes": visited,
            "allocation": witness, "used": sorted(used),
            "cpu_seconds": process_time() - initial}


def build(work):
    env = dict(os.environ, TMPDIR=str(work))
    obj, binpath = work / "erasure_bounds.o", work / "erasure_constraints"
    subprocess.run(["clang++", *FLAGS, "-Dmain=upstream_erasure_bounds", "-c",
                    str(HERE / "erasure_bounds.cpp"), "-o", str(obj)], env=env, check=True)
    subprocess.run(["clang++", *FLAGS, str(HERE / "erasure_constraints.cpp"), str(obj), "-o", str(binpath)],
                   env=env, check=True)
    return binpath


def read_bounds(path):
    results = []
    with path.open() as stream:
        for record in stream:
            key, *values = record.split()
            if key == "done":
                assert int(values[0]) == len(results)
                return results, float(values[-1])
            if key == "case":
                assert int(values[0]) == len(results)
                unary = list(map(int, next(stream).split()))
                assert len(unary) == PERIOD
                results.append((unary, []))
            else:
                results[-1][1].append(tuple(map(int, (key, *values))))
    raise ValueError("the bounds stream lacks a completion record")


def corrupt(wire, origins, phase, count, rng):
    altered = [row.copy() for row in wire]
    possible = [(p, i) for p, row in enumerate(wire) for i in range(1, len(row)) if (i - 1 + origins[p]) % PERIOD == phase]
    for p, i in rng.sample(possible, count):
        row = altered[p]
        banned = set(row[max(0, i - 1):i + 2])
        row[i] = rng.choice([g for g in range(SIZE) if g not in banned])
    assert all(g != h for row in altered for g, h in zip(row, row[1:]))
    return altered


def packets_from_inputs(search):
    raw, csv, _ = carriers()
    caps = sorted({row["mask"] for row in search["eyes"] if row["status"] in ("cap", "replay_cap")})
    data = {}
    for mask in caps:
        origin = starts(mask, 9)
        alternate = [17 * int(bit) for bit in f"0{mask:08b}"]
        assert origin == alternate
        data[str(mask)] = {"bits": pack_primary(raw, origin), "sets": literal(csv, alternate)}
    prior = json.loads((RESULTS / "controls.json").read_text())
    path = BULK / "controls.json"
    assert prior["qualified"] and digest(path) == prior["generated_sha256"]
    rng = Random("W413|allocation|concentrated-control")
    for case in json.loads(path.read_text()):
        assert case["status"] == "complete"
        origin = starts(case["true_mask"], 9)
        phase = rng.randrange(PERIOD)
        for dose in BUDGETS:
            altered = corrupt(case["wires"]["paired"], origin, phase, dose, rng)
            tag = f"synthetic-{case['language']}-{case['index']}-{dose}"
            counts = [0] * PERIOD
            counts[phase] = dose
            data[tag] = {"bits": pack_primary(altered, origin), "sets": literal(altered, origin), "known_erased": counts}
    for data_row in data.values():
        assert data_row["bits"] == [sum(1 << x for x in col) for col in data_row["sets"]]
    return data


def write_input(path, data):
    with path.open("x", encoding="utf-8") as file:
        print(len(data), file=file)
        for item in data.values():
            print(WIDTH, file=file)
            for column in item["bits"]:
                print(column & ((1 << 64) - 1), column >> 64, file=file)


def verify_bound(row, demand):
    a, b, c, minimum = demand
    columns = [row[p] for p in (a, b, c)]
    assert fits_budget(columns, SIZE, WIDTH, minimum)
    assert not fits_budget(columns, SIZE, WIDTH, minimum - 1)


def verify_allocation(row, allocation, budget, end):
    assert len(allocation) == PERIOD and sum(allocation) <= budget
    assert all(total >= max(0, len(col) - WIDTH) for total, col in zip(allocation, row))
    for a, b, c in combinations(range(PERIOD), 3):
        if process_time() >= end:
            return False
        assert fits_budget([row[a], row[b], row[c]], SIZE, WIDTH, allocation[a] + allocation[b] + allocation[c])
    return True


def test_tiny(end):
    rng = Random("W413|integer-allocation|tiny")
    detected = Counter()
    for _ in range(144):
        n = rng.randrange(3, 7)
        budget = rng.randrange(5)
        unary = [rng.randrange(2) for _ in range(n)]
        demands = [(a, b, c, rng.randrange(5)) for a, b, c in combinations(range(n), 3) if rng.getrandbits(1)]
        exact = False
        for extra in combinations_with_replacement(range(n), budget):
            trial = Counter(extra)
            if all(trial[p] >= count for p, count in enumerate(unary)) and all(trial[a] + trial[b] + trial[c] >= cost
                                                                               for a, b, c, cost in demands):
                exact = True
                break
        for view in (demands, list(reversed(demands))):
            for single in (True, False):
                answer = allocate(unary, view, budget, end, single=single)
                assert answer["decision"] == ("survives" if exact else "excluded")
        detected["survives" if exact else "excluded"] += 1
    assert detected["survives"] and detected["excluded"]
    return detected


def main():
    before, initial_cpu = perf_counter(), process_time()
    check_freeze()
    upstream = RESULTS / "erasures_exact.json"
    source = json.loads(upstream.read_text())
    work = BULK / "allocation"
    work.mkdir(parents=True, exist_ok=True)
    exe = build(work)
    fixed = NOTE.read_text().split("### Follow-up J", 1)[1].split("\n## ", 1)[0].strip()
    src = ("erasure_allocation.py", "erasure_constraints.cpp", "erasure_bounds.cpp", "erasures.py")
    save(RESULTS / "erasure_allocation_freeze.json", {"utc": now(), "protocol": "### Follow-up J" + fixed,
         "source": {name: digest(HERE / name) for name in src}, "compiled_sha256": digest(exe),
         "primary_freeze_sha256": digest(RESULTS / "freeze.json"), "upstream_sha256": digest(upstream),
         "cpu_cap": CPU_CAP, "compile_flags": FLAGS})
    data = packets_from_inputs(source)
    raw_input, raw_output = work / "triple_input.txt", work / "triple_bounds.txt"
    write_input(raw_input, data)
    with raw_input.open() as inp, raw_output.open("x") as out:
        subprocess.run([str(exe), str(CPU_CAP)], stdin=inp, stdout=out, check=True)
    emitted, engine_cpu = read_bounds(raw_output)
    collected = dict(zip(data, emitted))
    search_end = initial_cpu + CPU_CAP
    oracle = test_tiny(search_end)
    controls = []
    for key, row in data.items():
        if "known_erased" not in row:
            continue
        if key not in collected:
            controls.append({"id": key, "status": "bound_cap"})
            continue
        unary, demands = collected[key]
        allocation = row["known_erased"]
        assert all(given >= minimum for given, minimum in zip(allocation, unary))
        assert all(allocation[a] + allocation[b] + allocation[c] >= threshold for a, b, c, threshold in demands)
        checked = verify_allocation(row["sets"], allocation, sum(allocation), search_end)
        controls.append({"id": key, "status": "survives" if checked else "replay_cap"})
    assert len(controls) == 16 and all(d["status"] == "survives" for d in controls)
    attempts = []
    for check in source["eyes"]:
        if check["budget"] not in BUDGETS or check["status"] not in ("cap", "replay_cap"):
            continue
        key = str(check["mask"])
        report = {"budget": check["budget"], "mask": check["mask"], "sets": data[key]["sets"]}
        if key not in collected:
            report["status"] = "bound_cap"
        else:
            unary, demands = collected[key]
            assert unary == [max(0, len(col) - WIDTH) for col in report["sets"]]
            result = allocate(unary, demands, report["budget"], search_end)
            report.update(engine=result, unary=unary, status=result["decision"])
        attempts.append(report)
    replay_cpu = process_time()
    replay_end = replay_cpu + CPU_CAP
    for report in attempts:
        row = report.pop("sets")
        if report["status"] == "survives":
            if not verify_allocation(row, report["engine"]["allocation"], report["budget"], replay_end):
                report["status"] = "replay_cap"
            continue
        if report["status"] != "excluded":
            continue
        bounds = report["engine"]["used"]
        for demand in bounds:
            if process_time() >= replay_end:
                report["status"] = "replay_cap"
                break
            verify_bound(row, demand)
        if report["status"] == "replay_cap":
            continue
        verdict = allocate(report["unary"], list(reversed(bounds)), report["budget"], replay_end, single=True)
        assert verdict["decision"] != "survives"
        report.update(status="excluded" if verdict["decision"] == "excluded" else "replay_cap", replay=verdict)
    outcomes = {n: Counter(row["status"] for row in attempts if row["budget"] == n) for n in BUDGETS}
    prior = {int(n): sum(count for key, count in status.items() if key.startswith("exclude"))
             for n, status in source["eye_counts"].items()}
    assert all(prior[n] + sum(outcomes[n].values()) == 256 for n in BUDGETS)
    result = {"eye_attempts": attempts, "summary": outcomes, "upstream_exclusions": prior, "controls": controls,
              "tiny": oracle, "bounds_engine_cpu_seconds": engine_cpu, "replay_cpu_seconds": process_time() - replay_cpu,
              "wall_seconds": perf_counter() - before, "bound_sha256": digest(raw_output),
              "bound_bytes": raw_output.stat().st_size, "input_sha256": digest(raw_input)}
    save(RESULTS / "erasure_allocation.json", result)
    print({"new": outcomes, "already_excluded": prior, "wall_seconds": result["wall_seconds"]}, flush=True)


if __name__ == "__main__":
    main()
