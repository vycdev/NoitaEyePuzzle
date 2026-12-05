"""Qualify and decide the two native row-pair reset laws."""

from collections import Counter
from dataclasses import astuple
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import random
import resource
import subprocess
import sys
import time

from allocation import Capacity, exact, hall, menu
from physical import (
    HOLD, LAWS, NAMES, PARTITION, PINS, ROOT, coordinate_replay, demand_inverse,
    demand_literal, emit, hex_digest, invert_physical, read_eyes, require, sites_used,
    verify_witness,
)

HERE = Path(__file__).resolve().parent
RESULTS = ROOT / "results/work/W348"
SCRATCH = ROOT / "generated/work_W348"
CAP, LIMIT = 30, 1350
SEED = 34820261205
sys.path.insert(0, str(ROOT / "scripts/work/W315"))


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def cpu():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time() + children.ru_utime + children.ru_stime


def write(path, value):
    encoded = json.dumps(value, separators=(",", ":"), sort_keys=True, allow_nan=False) + "\n"
    if path.parent == RESULTS:
        require(len(encoded.encode()) < 2 ** 20, "Receipt exceeds 1 MiB")
    pending = SCRATCH / f"{path.name}.tmp"
    pending.write_text(encoded)
    pending.replace(path)


def pins():
    sources = [*sorted(HERE.glob("*.py"))]
    for relative in (
        "scripts/work/W293/framing.py", "scripts/work/W271/geometry.py",
        "scripts/work/W315/native.py", "scripts/work/W315/catalog.cpp",
        "scripts/work/W315/audit.cpp", "scripts/work/W315/pairs.cpp",
        "scripts/work/W315/matching.hpp",
    ):
        sources.append(ROOT / relative)
    return {str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest() for path in sources}


def cycles_for(order, partition):
    cycles = []
    start = 0
    for size in partition:
        cycles.append(list(order[start:start + size]))
        start += size
    return cycles


def paired_demands(first, second, law, hold, size):
    left = demand_literal(first, law, hold, size)
    right = demand_inverse(second, law, hold, size)
    require(left == right, f"Literal and inverse-phase tapes differ ({law})")
    return left


def brute_physical(wire, law, hold, partition):
    labels = set(range(sum(partition) + 1)) - {hold}
    optimum, checked = None, 0
    short_count = len(partition) - 2
    for ordered in permutations(sorted(labels)):
        cycles = cycles_for(ordered, partition)
        if any(cycle[0] != min(cycle) for cycle in cycles):
            continue
        if cycles[:short_count] != sorted(cycles[:short_count]):
            continue
        checked += 1
        tape = invert_physical(wire, cycles, law, hold)
        if tape is not None:
            count = sum(sites_used(tape, cycles))
            optimum = count if optimum is None else min(optimum, count)
    return optimum, checked


def decided(wire, primary, second, traces, law, hold, partition, cap, deadline):
    p, q = partition[-2:]
    capacity = Capacity(primary, p, q)
    cases = menu(cap, len(partition) - 2, p, q)
    active, screened = capacity.screen(cases)
    unopened = list(active)
    tested, witness, catalogs, recipes = [], None, [], {}
    if active:
        active, tested, witness, catalogs, recipes = exact(
            primary, second, active, capacity, SCRATCH, deadline
        )
    tested.extend(screened)
    require(set(cases) == set(active) | {item for item, _, _ in tested}
            and len(cases) == len(active) + len(tested), "Gap or duplication in allocation coverage")
    checked = verify_witness(wire, traces, witness, law, hold, cap) if witness is not None else None
    status = "FEASIBLE" if checked else "UNKNOWN" if active else "EXCLUDED"
    return {
        "status": status, "cap": cap, "menu": len(cases),
        "screened": len(screened), "open_after_necessary_conditions": len(unopened),
        "counts": dict(Counter(reason for _, reason, _ in tested)),
        "coverage": [[astuple(item), reason, proof] for item, reason, proof in sorted(tested)],
        "open_allocations": [astuple(item) for item in active],
        "catalogs": catalogs, "witness": checked,
        "anchor_evidence": {f"{p}_{k}": value for (p, k), value in capacity.anchor_rows.items()},
    }, recipes


def tiny_controls(rng, law):
    rows = []
    for case in range(8):
        partition = (2, 2, 3) if case % 2 == 0 else (2, 3, 4)
        hold = sum(partition)
        order = list(range(hold))
        rng.shuffle(order)
        cycles = cycles_for(order, partition)
        tape = tuple(tuple(tuple(rng.choice(order[:case % (hold - 1) + 2]) for _ in range(length))
                          for length in (4 + case % 3, 1 + case % 4, 3))
                     for _ in range(2))
        wire = emit(tape, cycles, law, hold)
        optimum, permutations_checked = brute_physical(wire, law, hold, partition)
        demands, traces, blockers = paired_demands(wire, wire, law, hold, hold + 1)
        require(not blockers and optimum is not None, "Known tiny tape had no physical replay")
        decisions = []
        for cap in range(hold + 1):
            test, _ = decided(wire, demands, demands, traces, law, hold, partition, cap,
                              time.process_time() + 10)
            expected = "FEASIBLE" if cap >= optimum else "EXCLUDED"
            require(test["status"] == expected, f"Tiny optimum differs at case {case}, cap {cap}")
            decisions.append({
                "cap": cap, "status": test["status"], "cases": test["menu"], "routes": test["counts"],
            })
        rows.append({"case": case, "partition": partition, "minimum": optimum,
                     "permutations": permutations_checked, "decisions": decisions})
    return rows


def full_controls(rng, law):
    controls = []
    for case in range(4):
        order = [label for label in range(83) if label != HOLD]
        rng.shuffle(order)
        cycles = cycles_for(order, PARTITION)
        recipe = (1, 2, 2, 1, 2, 9 + case, 10 - case)
        bank = [site for cycle, count in zip(cycles, recipe, strict=True)
                for site in rng.sample(cycle, count)]
        tape = []
        for panel in range(9):
            stream = rng.sample(bank, len(bank))
            rows = []
            lengths = (20 + panel % 5, 23 + case, 26 - panel % 4, 19 + case % 2, 7 + panel % 3)
            for count in lengths:
                selectors = [stream.pop() if stream else rng.choice(bank) for _ in range(count)]
                rows.append(tuple(selectors))
            tape.append(tuple(rows))
        tape = tuple(tape)
        wire = emit(tape, cycles, law, HOLD)
        from allocation import Allocation

        p_left, q_right = recipe[-2:]
        allocation = Allocation(p_left, q_right, 0, 2, 3)
        demands, traces, blockers = paired_demands(wire, wire, law, HOLD, 83)
        independent = demand_inverse(wire, law, HOLD, 83)[0]
        require(not blockers and invert_physical(wire, cycles, law, HOLD) == tape,
                "Legal full-size packet failed its supplied-key inverse")
        literal = verify_witness(wire, traces, cycles, law, HOLD, CAP)
        require(literal["sites_by_cycle"] == recipe, "Planted bank was not fully exercised")
        capacity = Capacity(demands, 35, 37)
        active, _ = capacity.screen([allocation])
        require(active == [allocation], "Width or anchor filter rejected a supplied full-size pack")
        require(demands == independent, "Full-size control demands disagree")
        controls.append({
            "case": case, "cap": sum(recipe), "sites_by_cycle": recipe, "events": literal["events"],
            "selector_sha256": literal["selector_sha256"], "row_lengths": [[len(row) for row in panel] for panel in tape],
            "odd_seams": sum(len(row) % 2 for panel in tape for row in panel[:-1]),
            "even_seams": sum(len(row) % 2 == 0 for panel in tape for row in panel[:-1]),
        })
    return controls


def controls():
    import native

    start, wall = cpu(), time.monotonic()
    start_utc = utc()
    native.BULK = SCRATCH
    native.Native(build=True)
    require(len(menu(30, 5, 35, 37)) == 546, "Main menu has the wrong size")
    rng = random.Random(SEED)
    laws = {}
    for law in LAWS:
        before = cpu()
        laws[law] = {"tiny": tiny_controls(rng, law), "plants": full_controls(rng, law)}
        laws[law]["cpu_seconds"] = cpu() - before
    orders = cycles_for([i for i in range(83) if i != HOLD], PARTITION)
    on_66 = (((1, 2), (66, 3)),)
    on_carry = (((1, 2), (2, 3)),)
    for wire, invalid, valid, glyph in ((on_66, "full", "clock", HOLD), (on_carry, "clock", "full", 2)):
        _, _, blockers = paired_demands(wire, wire, invalid, HOLD, 83)
        require(blockers == [(0, 1, 0, glyph)] and invert_physical(wire, orders, invalid, HOLD) is None,
                "Deliberately impossible seam was not rejected")
        selectors = invert_physical(wire, orders, valid, HOLD)
        require(selectors is not None and emit(selectors, orders, valid, HOLD) == wire,
                "Reset-law contrast failed on seam foil")
    require(hall([{1}, {1}, {2}], (0, 1)) == 1, "Valid Hall foil failed")
    try:
        hall([{1}, {1}, {2}], (0, 2))
    except ValueError:
        pass
    else:
        raise ValueError("A false Hall certificate passed")

    receipt = {"seed": SEED, "start_utc": start_utc, "finish_utc": utc(),
               "cpu_seconds": cpu() - start, "wall_seconds": time.monotonic() - wall,
               "sources": pins(), "laws": laws, "hold_seam_foils": 2, "rejected_hall_mutations": 1}
    write(RESULTS / "qualification.json", receipt)
    print(json.dumps({k: v for k, v in receipt.items() if k not in ("sources", "laws")}), flush=True)


def eye_test():
    qualification = json.loads((RESULTS / "qualification.json").read_text())
    require(pins() == qualification["sources"], "Solver changed after synthetic qualification")
    framing_start = cpu()
    first, second, coordinates = read_eyes()
    framing_cpu = cpu() - framing_start
    for law in LAWS:
        law_start, target_start = cpu(), time.process_time()
        start_utc = utc()
        demands, traces, conflicts = paired_demands(first, second, law, HOLD, 83)
        existing_charge = qualification["cpu_seconds"] + framing_cpu
        deadline = target_start + LIMIT - existing_charge - 10
        if conflicts:
            checks = []
            for panel, pair, tick, glyph in conflicts:
                offset = sum(map(len, first[panel][:pair])) + tick
                record = coordinates[panel][offset]
                check = {k: record[k] for k in ("index", "row_pair", "type", "coordinates", "digits", "value")}
                require(check["row_pair"] == pair and check["value"] == glyph, "Wrong conflict coordinate")
                checks.append({"panel": NAMES[panel], "tick": tick, **check})
            case = {"status": "EXCLUDED", "menu": 546, "counts": {"held_card": 546},
                    "conflicts": checks, "open_allocations": []}
            recipes = {}
        else:
            other, _, _ = demand_inverse(second, law, HOLD, 83)
            case, recipes = decided(first, demands, other, traces, law, HOLD, PARTITION, CAP, deadline)
            if case["witness"]:
                wire = emit(invert_physical(first, case["witness"]["cycle_orders"], law, HOLD),
                            case["witness"]["cycle_orders"], law, HOLD)
                coordinate_replay(coordinates, wire)
        if recipes:
            write(SCRATCH / f"{law}_catalog_recipes.json", recipes)
        case.update({
            "law": law, "cap": CAP, "start_utc": start_utc, "finish_utc": utc(),
            "row_lengths": [[len(row) for row in panel] for panel in first],
            "events": sum(len(row) for panel in first for row in panel),
            "camera_data_sha256": PINS, "framing_cpu_seconds": framing_cpu,
            "qualification_cpu_seconds": qualification["cpu_seconds"],
            "target_cpu_seconds": cpu() - law_start, "aggregate_cpu_limit": LIMIT,
            "normalized_demand_sha256": hex_digest({label: sorted(ticks) for label, ticks in demands.items()}),
            "demand_parity_histogram": dict(Counter("".join(map(str, sorted({t % 2 for t in s})))
                                                    for s in demands.values())),
            "archived_body_only_interval": [57, 61],
        })
        require(case["target_cpu_seconds"] + existing_charge <= LIMIT, "Aggregate CPU limit exceeded")
        write(RESULTS / f"{law}.json", case)
        print(json.dumps({k: case[k] for k in ("law", "status", "menu", "counts", "target_cpu_seconds")}), flush=True)


def main():
    command = sys.argv[1]
    if command == "controls":
        controls()
    elif command == "eyes":
        eye_test()
    else:
        raise ValueError("Expected controls or eyes")


if __name__ == "__main__":
    main()
