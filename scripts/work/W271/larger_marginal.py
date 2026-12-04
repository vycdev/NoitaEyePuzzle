"""Test ceiling 18 after an unconditional ceiling-17 marginal contradiction."""

import time

from decide48 import cpu
from geometry import CELL_SECONDS, LENGTHS, MENU, RESULTS, frame, prior, read_json, write_receipt
from marginal48 import MarginalSupports, load_engine, ranking, verify_witness


def check(index, length, times, traces, panels, native, allowance):
    began = cpu()
    cap = 18
    order = ranking(times, times, length)
    prefix = len(order) - length + 1
    engine = MarginalSupports([times[x] for x in order], length, native)
    deadline = time.process_time() + allowance - 0.6
    first = engine.traverse(prefix, cap, 0, time.process_time() + allowance * 0.55 - 0.3)
    second = (None if first["status"] == "MARGINAL_WITNESS"
              else engine.traverse(prefix, cap, 1, deadline))
    modes = [row for row in (first, second) if row is not None]
    status = {row["status"] for row in modes}
    receipt = {"index": index, "length": length, "ceiling": cap, "anchor_prefix": prefix,
               "primary": first, "independent": second, "aggregate_allowance": allowance,
               "status": "UNKNOWN"}
    if "MARGINAL_WITNESS" in status and "EXHAUSTED" in status:
        raise ValueError("Independent ceiling-18 exact traversals disagree")
    if status == {"EXHAUSTED"}:
        if len(modes) != 2 or any(len(row["anchors"]) != prefix for row in modes):
            raise ValueError("Exhaustion lacks the complete independent anchor prefix")
        receipt["status"] = "EXCLUDED_SPLIT"
    elif "MARGINAL_WITNESS" in status:
        selection = next(row["anchors"][-1] for row in modes if row["status"] == "MARGINAL_WITNESS")
        receipt["witness"] = verify_witness(times, traces, panels, order, selection["order"],
                                            LENGTHS.index(length), cap)
        receipt["status"] = "MARGINAL_WITNESS"
    receipt["cpu_seconds"] = cpu() - began
    if receipt["cpu_seconds"] > allowance:
        receipt["status"] = "UNKNOWN"
        receipt["reason"] = "Aggregate allocation cap exceeded"
    return receipt


def main():
    before, wall = cpu(), time.monotonic()
    times, traces, panels, digest = frame()
    marginal = read_json(RESULTS / "marginal_frontier.json")
    resumes = read_json(RESULTS / "resumed_anchors.json")
    root = read_json(RESULTS / "root_relaxation.json")
    primary = read_json(RESULTS / "frontier.json")
    batch = read_json(RESULTS / "batched_census.json")
    if any(row["frame_sha256"] != digest for row in (marginal, resumes, root, primary, batch)):
        raise ValueError("Ceiling-18 continuation uses another demand frame")
    terminal = {row["index"] for row in [*marginal["tested"], *resumes["tested"]]
                if row["status"] == "EXCLUDED_SPLIT"}
    qualified = {row["length"] for row in marginal["tested"]
                 if row["index"] in terminal and row["ceiling"] == 17
                 and row["anchor_bound"]["source"] == "EXACT_OCCUPANCY"}
    report = {"frame_sha256": digest, "tested": [], "unconditional_length17_closures": sorted(qualified)}
    routine = load_engine(build=False)
    by_split = {row["index"]: row for row in marginal["tested"]}
    root_cpu = {row["index"]: row.get("cpu_seconds", 0) for row in root["tested"]}
    for index, caps in enumerate(MENU):
        if 18 not in caps or LENGTHS[caps.index(18)] not in qualified:
            continue
        if next(test for test in primary["tested"] if test["index"] == index)["status"] != "UNKNOWN":
            continue
        if any(row["index"] == index and row["status"] == "EXCLUDED_SPLIT" for row in root["tested"]):
            continue
        cell = by_split[index]
        prior_used = (cell["projection_cpu_seconds_through_marginal"] + root_cpu[index]
                      + batch["shared_charge_per_allocation"])
        allowance = min(125, CELL_SECONDS - prior_used)
        length = LENGTHS[caps.index(18)]
        if allowance <= 5:
            result = {"index": index, "length": length, "status": "UNKNOWN",
                      "reason": "No aggregate time remaining"}
        else:
            result = check(index, length, times, traces, panels, routine, allowance)
        report["tested"].append(result)
        write_receipt("ceiling18_marginals", report)
        print(f"{[10, *caps]}: {result['status']}", flush=True)
    report.update(cpu_seconds=cpu() - before, wall_seconds=time.monotonic() - wall,
                  utc=prior.placement.stamp())
    write_receipt("ceiling18_marginals", report)


if __name__ == "__main__":
    main()
