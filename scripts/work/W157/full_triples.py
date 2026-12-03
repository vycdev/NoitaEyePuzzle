"""Complete local triple constraints at the two remaining total-44 splits."""

import hashlib
from itertools import combinations
import json
from pathlib import Path
import random
import resource
import time

from blocks import BlockModel
from cliques import ProofSearch
from coupled import EYE_LENGTHS
import screen
from subsets import paired_orbits

CAP_CPU = 400
CELL_CPU = 180
MENU = ((15, 19), (19, 15))


def fits(orbit, triple, limit):
    a, b, c = triple
    first = orbit.bits[a]
    third = orbit.rotated[c]
    for s, placed in enumerate(orbit.rotated[b][1:], start=1):
        union = first | placed
        used = union.bit_count()
        if used > limit:
            continue
        if used + orbit.sizes[c] <= limit:
            return True
        for t, last in enumerate(third[1:], start=1):
            if t != s and (union | last).bit_count() <= limit:
                return True
    return False


def populate(model, budgets, deadline):
    counts = []
    for group, (ceiling, (orbit, _)) in enumerate(zip(budgets, model.orbits)):
        total, redundant, violations = 0, 0, 0
        for triple in combinations(range(model.n), 3):
            total += 1
            if total % 256 == 0 and time.process_time() >= deadline:
                raise TimeoutError("complete triple menu CPU")
            if max(orbit.sizes[x] for x in triple) > ceiling or any(
                orbit.pair_min[pair] > ceiling for pair in combinations(triple, 2)
            ):
                redundant += 1
                continue
            if not fits(orbit, triple, ceiling):
                model.extra.add(("triple", group, *triple))
                violations += 1
        counts.append({"examined": total, "redundant_by_single_or_pair": redundant,
                       "strict_triple_violations": violations})
    return counts


def solve(model, budgets, seconds=CELL_CPU):
    started = time.process_time()
    deadline = started + seconds
    try:
        seed = model.seed_blocks(budgets)
        complete = populate(model, budgets, deadline)
        remaining = deadline - time.process_time()
        if remaining <= 1:
            raise TimeoutError("no CPU time left for certificate")
        row = ProofSearch(model, budgets, seconds=remaining).solve()
        if row["status"] == "FEASIBLE_PAIR_CLOCK_PROJECTION":
            model.verify(row["witness"], budgets)
            row["status"] = "FEASIBLE_PROJECTION"
        row.update(seed=seed, complete=complete)
    except TimeoutError as error:
        row = {"budgets": budgets, "status": "UNKNOWN", "reason": str(error)}
    elapsed = time.process_time() - started
    if elapsed > seconds and row["status"] != "UNKNOWN":
        row = {"budgets": budgets, "status": "UNKNOWN", "reason": "CPU"}
    return {**row, "total_cpu_seconds": elapsed}


def controls():
    rng = random.Random(15720261208)
    count = 0
    for length in (4, 6, 8):
        for index in range(8):
            times = [{t for t in range(length * 2) if rng.randrange(3) == 0} for _ in range(6)]
            orbit, literal = paired_orbits(times, length)
            for triple in combinations(range(6), 3):
                for cap in range(length + 1):
                    if fits(orbit, triple, cap) != literal.triple_fits(triple, cap):
                        raise ValueError(f"Exact threshold mismatch at length {length}, case {index}")
                    count += 1
    model = BlockModel([{0, 1}] * 8, (3, 4))
    tiny = []
    cases = (((3, 3), "INFEASIBLE_PROJECTION"), ((3, 4), "FEASIBLE_PROJECTION"))
    for budgets, expected in cases:
        row = solve(model, budgets, seconds=8)
        if row["status"] != expected:
            raise ValueError("Complete triples lost a known control outcome")
        tiny.append(row)
    return {"exact_threshold_comparisons": count, "coupled_tiny": tiny}


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (CAP_CPU, CAP_CPU))
    started, wall = time.process_time(), time.monotonic()
    screen.write("full_triples_started", {
        "utc": screen.stamp(), "process_cpu_cap_seconds": CAP_CPU, "cell_cpu_cap_seconds": CELL_CPU,
        "menu": MENU, "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    })
    tiny = controls()
    frontier = json.loads((screen.OUTPUT / "joint_frontier.json").read_text())
    if (frontier["lower"], frontier["upper"]) != (44, 45) or {
        tuple(row["budgets"]) for row in frontier["rows"]
        if row["total"] == 44 and row["status"] == "UNKNOWN"
    } != set(MENU):
        raise ValueError("Exhaustive frontier assumptions differ from verified stage")
    normalized = json.loads((screen.OUTPUT / "primary.json").read_text())["normalization"]
    frames = {int(label): ticks for label, ticks in normalized["time_sets"].items()}
    labels = sorted(frames)
    model = BlockModel([frames[x] for x in labels], EYE_LENGTHS)
    rows = []
    for budgets in MENU:
        row = solve(model, budgets)
        if row.get("witness"):
            row["witness"] = [[labels[x] for x in group] for group in row["witness"]]
        rows.append(row)
        print(json.dumps({key: value for key, value in row.items() if key not in ("proof", "witness")}), flush=True)
    lower = 44 + all(row["status"] == "INFEASIBLE_PROJECTION" for row in rows)
    upper = 45 - any(row["status"] == "FEASIBLE_PROJECTION" for row in rows)
    result = {"utc": screen.stamp(), "tiny": tiny, "rows": rows, "lower": lower, "upper": upper,
              "cpu_seconds": time.process_time() - started, "wall_seconds": time.monotonic() - wall}
    compact = json.dumps(result, separators=(",", ":")) + "\n"
    if len(compact.encode()) >= 1024**2:
        raise ValueError("Complete triple checks exceed the compact receipt limit")
    with (screen.OUTPUT / "full_triples.json").open("x", encoding="utf-8") as file:
        file.write(compact)


if __name__ == "__main__":
    main()
