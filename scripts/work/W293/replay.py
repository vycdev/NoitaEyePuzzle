"""Replay the bulk Hall certificates without matching; exercise the complement branch."""

import csv
import ctypes
from importlib.util import module_from_spec, spec_from_file_location
import io
import json
from pathlib import Path
import random
import subprocess
import time
from types import SimpleNamespace

from engine import COMMON_TYPES, Engine, INT, MASK_POINTER, U64, check_record, file_pin
from framing import (BULK, CEILING, FRAME_PIN, FRONTIER, HOLD, PERIOD, RESULTS,
                     csv_frame, frames, pin_prefix, receipts, w251)
from replay48 import must_reject, replay_sites

spec = spec_from_file_location("w293_primary", Path(__file__).with_name("run.py"))
primary = module_from_spec(spec)
spec.loader.exec_module(primary)

LENGTHS = (97, 101, 116, 100, 135, 122, 117, 118)
SEED = 29320261204


def proof_only():
    begun = primary.cpu()
    archive = receipts()
    result_path = RESULTS / "decision.json"
    saved = json.loads(result_path.read_bytes())
    if (saved["status"] != "FLOOR_49" or saved["frame_sha256"] != FRAME_PIN
            or saved["ceiling_allocation"] != [10, 19, 19] or len(saved["traversals"]) != 2):
        raise ValueError("Wrong saved decision for standalone replay")
    local = Path(__file__).parent
    for name in ("check_cover.cpp", "engine.py", "framing.py", "run.py"):
        if file_pin(local / name) != saved["local_source_pins"][name]:
            raise ValueError(f"Original proof replay source changed: {name}")
    left, right, pins = frames()
    if (pins != saved["eye_input_sha256"]
            or pin_prefix(left[0], *archive) != saved["frontier"]
            or pin_prefix(right[0], *archive) != saved["frontier"]):
        raise ValueError("Standalone replay disagrees with normalized inputs or prefixes")

    source = local / "check_cover.cpp"
    binary = BULK / "standalone_checker.dylib"
    subprocess.run(["c++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror",
                    "-dynamiclib", str(source), "-o", str(binary)], check=True)
    check = ctypes.CDLL(str(binary)).check_cover
    check.argtypes = [*COMMON_TYPES, INT, U64, ctypes.c_double, MASK_POINTER, ctypes.c_char_p]
    check.restype = INT
    checked = []
    deadline = time.process_time() + 120 - (primary.cpu() - begun)
    for mode, record in enumerate(saved["traversals"]):
        models = primary.proof_models(left, right, mode, PERIOD)
        if record["status"] != "EXHAUSTED" or [row["anchor_rank"] for row in record["anchors"]] != FRONTIER:
            raise ValueError("Standalone input does not cover the archived frontier")
        total = 0
        for row in record["anchors"]:
            rank = row["anchor_rank"]
            name = f"center_{mode}_{rank:02d}.bin"
            path = BULK / name
            if (row["status"] != "EXHAUSTED" or row["native_code"] != 0
                    or row["proof"] != {"path": name, **file_pin(path)}
                    or row["rejected_supports"] != row["support_menu"]):
                raise ValueError(f"Terminal proof or digest changed at {rank}")
            check_record(SimpleNamespace(check=check), models, mode, CEILING, row, path, deadline)
            total += row["support_menu"]
        if total != saved["menu_per_direction"]:
            raise ValueError("Standalone proof menu differs")
        checked.append({"mode": record["mode"], "anchors": FRONTIER, "supports": total,
                        "verified_against": list(models)})
    elapsed = primary.cpu() - begun
    if elapsed > 120:
        raise TimeoutError("Standalone checker exceeded 120 aggregate CPU seconds")
    return {"cpu_seconds": elapsed, "decision_pin": file_pin(result_path), "directions": checked}


def synthetic_csv(panels):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream)
    writer.writerow(("message", "index", "digits_base5", "value"))
    for name, panel in zip(w251.PANELS, panels, strict=True):
        for index, value in enumerate([50, HOLD, *panel]):
            writer.writerow((name, index, f"{value // 25}{value // 5 % 5}{value % 5}", value))
    return stream.getvalue().encode()


def plant(case):
    rng = random.Random(f"{SEED}:{case}")
    wide = case >= 2
    labels = [card for card in range(83) if card != HOLD]
    rng.shuffle(labels)
    cycles = [labels[:35], labels[35:72], *primary.pairs(labels[72:])]
    capacities = (19, 20 if wide else 19, 2, 2, 2, 2, 2)
    supported = [set(rng.sample(range(len(cycle)), cap))
                 for cycle, cap in zip(cycles, capacities, strict=True)]
    residual_positions = list(range(11 if wide else 1))
    selectors = [[None] * length for length in LENGTHS]
    events = [(panel, tick) for panel, length in enumerate(LENGTHS) for tick in range(length)]

    def choose(group, coord, condition):
        free = [(panel, tick) for panel, tick in events
                if selectors[panel][tick] is None and condition(tick)]
        if not free:
            raise ValueError("Fixed plant has no legal position for a required demand")
        panel, tick = rng.choice(free)
        selectors[panel][tick] = cycles[group][coord(tick)]

    for group, positions in ((1, residual_positions), (0, [0])):
        period = len(cycles[group])
        for origin in positions:
            for address in sorted(supported[group]):
                choose(group, lambda tick: address, lambda tick: (origin + tick) % period == address)
    for group, cycle in enumerate(cycles):
        for origin in range(len(cycle)):
            choose(group, lambda tick: (origin + tick) % len(cycle),
                   lambda tick: tick % 2 and (origin + tick) % len(cycle) in supported[group])

    all_sites = [cycle[address] for cycle, coords in zip(cycles, supported, strict=True)
                 for address in sorted(coords)]
    for panel, tick in events:
        if selectors[panel][tick] is None:
            selectors[panel][tick] = rng.choice(all_sites)
    if {site for panel in selectors for site in panel} != set(all_sites):
        raise ValueError("Full-size supplied control did not exercise each required site")

    locations = {site: (cycle, i) for cycle in cycles for i, site in enumerate(cycle)}
    traces = [[cycle[(offset - tick) % len(cycle)] for tick, site in enumerate(panel)
               for cycle, offset in (locations[site],)] for panel in selectors]
    panels, counts = w251.physical_emit(cycles, traces, HOLD, capacities)
    other, other_counts = replay_sites(cycles, selectors, HOLD, capacities, panels)
    demands, literal = w251.literal_trace(panels, HOLD, 83)
    left = (demands, literal, panels)
    right = csv_frame(synthetic_csv(other))
    if (left != right or literal != traces or counts != other_counts or counts != list(capacities)
            or not all(any(t % 2 for t in values) for values in demands.values())):
        raise ValueError("Full-size plant does not reproduce its independent demand tape")
    blocked = [label for label in labels[35:] if len({t % 37 for t in demands[label]}) > 19]
    if (wide and (len(blocked) < 11 or any(cycles[1][origin] not in blocked
                                          for origin in residual_positions))) or (not wide and blocked):
        raise ValueError("Full-size planted capacity control has the wrong label census")
    swapped = cycles.copy()
    swapped[1] = [cycles[1][1], cycles[1][0], *cycles[1][2:]]
    wrong = must_reject(lambda: replay_sites(swapped, selectors, HOLD, capacities, panels))
    return left, right, cycles[0], sizes_record(counts, len(blocked), wrong)


def sizes_record(counts, blocked, wrong):
    return {"planted_sites": counts, "residual_labels_over_ceiling": blocked,
            "mutated_origin_rejected": wrong}


def complement_controls():
    before = primary.cpu()
    engine = Engine()
    rows = []
    for case in range(4):
        left, right, order, manifest = plant(case)
        result = primary.complete(engine, left, right, {"order": order}, 20.0, f"synthetic_{case}")
        expected = "FEASIBLE_48" if case < 2 else "NO_COMPLEMENT_FOR_MEMBERSHIP"
        if result["status"] != expected:
            raise ValueError(f"Supplied full-size complement control {case} produced {result['status']}")
        rows.append({"case": case, **manifest, "completion": result})
    consumed = primary.cpu() - before
    if consumed > 150:
        raise TimeoutError("Full-size controls exceeded 150 aggregate CPU seconds")
    return {"seed": SEED, "suffix_lengths": LENGTHS, "cases": rows, "cpu_seconds": consumed}


def main():
    before, wall = primary.cpu(), time.monotonic()
    report = {"utc_started": primary.utc(), "proof_only": proof_only(),
              "synthetic": complement_controls(), "result": "VERIFIED"}
    report.update(utc_finished=primary.utc(), source_pin=file_pin(Path(__file__)),
                  cpu_seconds=primary.cpu() - before, elapsed_seconds=time.monotonic() - wall)
    primary.write_receipt("standalone_replay", report)
    print("verified", report["cpu_seconds"], flush=True)


if __name__ == "__main__":
    main()
