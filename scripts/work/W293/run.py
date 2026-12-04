"""Qualify and complete the unfinished W271 center frontier."""

import argparse
import json
from pathlib import Path
import resource
import subprocess
import time

from engine import Demands, Engine, file_pin, run_anchor
from controls293 import qualify
from framing import (BULK, CEILING, FRAME_PIN, FRONTIER, PERIOD, RECEIPT_PINS,
                     RESULTS, ROOT, SOURCE_PINS, frames, physical, pin_prefix, receipts)

DIRECTION_SECONDS = 300.0
COMPLEMENT_SECONDS = 600.0
CAPS = (19, 19, 2, 2, 2, 2, 2)
MARGINAL = "MARGINAL_WITNESS"


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def cpu():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time() + children.ru_utime + children.ru_stime


def write_receipt(name, report):
    encoded = json.dumps(report, indent=2, allow_nan=False) + "\n"
    if len(encoded.encode()) >= 1_048_576:
        raise ValueError(f"Oversize receipt: {name}")
    pending = BULK / f"{name}.tmp"
    pending.write_text(encoded)
    pending.replace(RESULTS / f"{name}.json")


def traverse(engine, models, mode, start, budget, token):
    before, wall = time.process_time(), time.monotonic()
    cutoff = before + budget
    period = next(iter(models.values())).period
    last = len(next(iter(models.values())).labels) - period
    rows = []
    reserve = min(30.0, budget / 10)
    report = {"mode": ("origin_to_label", "label_to_origin")[mode], "cap_seconds": budget,
              "first_anchor": start, "anchors": rows, "status": "EXHAUSTED"}
    for rank in range(start, last + 1):
        try:
            path = BULK / f"{token}_{mode}_{rank:02d}.bin"
            row = run_anchor(engine, models, mode, rank, CEILING, path, cutoff, reserve)
        except TimeoutError as error:
            report.update(status="UNKNOWN", reason=str(error), next_anchor_rank=rank)
            break
        rows.append(row)
        print(token, mode, rank, row["status"], row["rejected_supports"], "/", row["support_menu"],
              flush=True)
        if row["status"] != "EXHAUSTED":
            report.update(status=row["status"], next_anchor_rank=rank)
            break
    report["cpu_seconds"] = time.process_time() - before
    report["elapsed_seconds"] = time.monotonic() - wall
    if report["cpu_seconds"] > budget:
        report.update(status="UNKNOWN", reason="aggregate direction cap reached")
    return report


def proof_models(left, right, mode, period, labels=None):
    models = {"json": Demands(left[0], period, labels), "csv": Demands(right[0], period, labels)}
    if models["json"].labels != models["csv"].labels or models["json"].bits != models["csv"].bits:
        raise ValueError("Independent frames give different solver inputs")
    if mode == 1:
        return {"csv": models["csv"], "json": models["json"]}
    return models


def pairs(labels):
    ordered = sorted(labels)
    if len(ordered) != 10:
        raise ValueError("Complement must leave exactly ten short-cycle labels")
    return [ordered[index:index + 2] for index in range(0, 10, 2)]


def complete(engine, left, right, candidate, budget, index):
    before = time.process_time()
    available = budget - 1
    long_cycle = candidate["order"]
    residual = set(left[0]).difference(long_cycle)
    arbitrary = sorted(residual)
    padded = [long_cycle, arbitrary[:37], *pairs(arbitrary[37:])]
    result = {
        "marginal_order": long_cycle,
        "residual_labels": arbitrary,
        "padded_replay": physical(padded, left, right, (19, 37, *CAPS[2:])),
        "traversals": [],
        "status": "UNKNOWN",
    }
    if result["padded_replay"]["site_counts"][0] != 19 or result["padded_replay"]["events"] != 906:
        raise ValueError("Marginal width or event count contradicts the inherited floor")
    for mode in (0, 1):
        if available < 1:
            break
        models = proof_models(left, right, mode, 37, residual)
        row = traverse(engine, models, mode, 0, available / 2, f"complement_{index}")
        result["traversals"].append(row)
        if row["status"] == MARGINAL:
            second = row["anchors"][-1]["order"]
            cycles = [long_cycle, second, *pairs(residual.difference(second))]
            witness = physical(cycles, left, right, CAPS)
            if witness["site_counts"] != list(CAPS) or witness["events"] != 906:
                raise ValueError("Global witness contradicts the frozen floor or frame")
            result.update(status="FEASIBLE_48", witness=witness)
            break
    states = [row["status"] for row in result["traversals"]]
    if states == ["EXHAUSTED", "EXHAUSTED"]:
        result["status"] = "NO_COMPLEMENT_FOR_MEMBERSHIP"
    if "EXHAUSTED" in states and MARGINAL in states:
        raise ValueError("Complement traversals disagree")
    result["cpu_seconds"] = time.process_time() - before
    if result["cpu_seconds"] > budget:
        result.update(status="UNKNOWN", reason="aggregate complement cap reached")
    return result


def decide(engine, controls):
    started, wall = cpu(), time.monotonic()
    center, partial, inherited = receipts()
    left, right, input_pins = frames()
    prefix = pin_prefix(left[0], center, partial, inherited)
    if prefix != pin_prefix(right[0], center, partial, inherited):
        raise ValueError("Saved prefixes fail the independent CSV reconstruction")
    report = {
        "utc_started": utc(), "frame_sha256": FRAME_PIN, "eye_input_sha256": input_pins,
        "w271_source_sha256": SOURCE_PINS,
        "w271_receipt_sha256": {**inherited["input_receipt_sha256"], **RECEIPT_PINS},
        "local_source_pins": controls["local_source_pins"], "frontier": prefix,
        "ceiling_allocation": [10, 19, 19], "suffix_lengths": list(map(len, left[2])),
        "menu_per_direction": sum(Demands(left[0], PERIOD).support_menu(a, CEILING) for a in FRONTIER),
        "traversals": [], "complements": [], "status": "OPEN_48", "floor": 48,
        "length35_marginal_floor": 19, "length37_marginal_floor": 19,
    }
    complements = {}
    complement_cpu = 0.0
    for mode in (0, 1):
        models = proof_models(left, right, mode, PERIOD)
        row = traverse(engine, models, mode, FRONTIER[0], DIRECTION_SECONDS, "center")
        report["traversals"].append(row)
        if row["status"] == MARGINAL:
            candidate = row["anchors"][-1]
            membership = frozenset(candidate["order"])
            if membership not in complements:
                completion = complete(engine, left, right, candidate, COMPLEMENT_SECONDS - complement_cpu, mode)
                complement_cpu += completion["cpu_seconds"]
                report["complements"].append(completion)
                complements[membership] = completion
            if complements[membership]["status"] == "FEASIBLE_48":
                report.update(status="ATTAINED_48", witness=complements[membership]["witness"])
                break
    statuses = [row["status"] for row in report["traversals"]]
    if statuses == ["EXHAUSTED", "EXHAUSTED"]:
        for row in report["traversals"]:
            anchors = row["anchors"]
            if ([a["anchor_rank"] for a in anchors] != FRONTIER
                    or sum(a["rejected_supports"] for a in anchors) != report["menu_per_direction"]
                    or not all(a["status"] == "EXHAUSTED" and set(a["checked_against"]) == {"json", "csv"}
                               for a in anchors)):
                raise ValueError("The continuation did not cover the full archived frontier twice")
        report.update(status="FLOOR_49", floor=49, length35_marginal_floor=20)
    if "EXHAUSTED" in statuses and MARGINAL in statuses:
        raise ValueError("Independent primary traversals disagree")
    report.update(utc_finished=utc(), cpu_seconds=cpu() - started, wall_seconds=time.monotonic() - wall,
                  complement_cpu_seconds=complement_cpu)
    write_receipt("decision", report)
    print(report["status"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    args = parser.parse_args()
    before, wall = cpu(), time.monotonic()
    engine = Engine()
    controls = qualify(engine)
    controls.update(
        cpu_seconds=cpu() - before, elapsed_seconds=time.monotonic() - wall, utc=utc(),
        local_source_pins={source.name: file_pin(source) for source in sorted(Path(__file__).parent.iterdir())
                           if source.suffix in (".cpp", ".py")},
    )
    write_receipt("qualification", controls)
    print("qualified", controls["cpu_seconds"], flush=True)
    if args.stage == "eye":
        decide(engine, controls)


if __name__ == "__main__":
    main()
