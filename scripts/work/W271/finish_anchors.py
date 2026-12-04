"""Replay only unfinished roots of a marginal with one complete exhaustion."""

from math import comb
import time

from decide48 import cpu
from geometry import PROJECTION_SECONDS, RESULTS, frame, prior, read_json, write_receipt
from marginal48 import MarginalSupports, load_engine, ranking


def complete_counts(rows, engine, ceiling, prefix):
    if len(rows) != prefix:
        raise ValueError("Marginal count has missing anchors")
    total = 0
    for index, row in enumerate(rows):
        fixed = len(engine.residues[index])
        possible = comb(engine.length - fixed, ceiling - fixed) if fixed <= ceiling else 0
        if (row["anchor_rank"] != index or row["status"] != "EXHAUSTED"
                or row["supports"] != possible or row["possible_supports"] != possible):
            raise ValueError("Claimed marginal exhaustion does not match the exact anchored menu")
        total += possible
    return total


def main():
    before, wall = cpu(), time.monotonic()
    times, _, _, digest = frame()
    marginal = read_json(RESULTS / "marginal_frontier.json")
    if marginal["frame_sha256"] != digest:
        raise ValueError("Marginal checkpoints use a different demand tape")
    routine = load_engine(build=False)
    report = {"frame_sha256": digest, "tested": []}
    for row in marginal["tested"]:
        if row.get("status") != "UNKNOWN" or not row.get("primary") or not row.get("independent"):
            continue
        choices = [row["primary"], row["independent"]]
        if {item["status"] for item in choices} != {"UNKNOWN", "EXHAUSTED"}:
            continue
        beginning = cpu()
        index, period, cap = row["index"], row["length"], row["ceiling"]
        prefix = row["anchor_bound"]["size"]
        rank = ranking(times, times, period)
        if rank[:prefix] != row["anchor_bound"]["labels"]:
            raise ValueError("Saved anchors do not match the frozen ranking")
        engine = MarginalSupports([times[x] for x in rank], period, routine)
        direction = next(i for i, item in enumerate(choices) if item["status"] == "UNKNOWN")
        other = choices[1 - direction]
        other_total = complete_counts(other["anchors"], engine, cap, prefix)
        retained = [item for item in choices[direction]["anchors"] if item["status"] == "EXHAUSTED"]
        complete_counts(retained, engine, cap, len(retained))
        finished = []
        allowance = min(180 - row["cpu_seconds"] - row["charged_preflight_cpu_seconds"],
                        PROJECTION_SECONDS - row["projection_cpu_seconds_through_marginal"])
        deadline = time.process_time() + max(0, allowance - (cpu() - beginning) - 0.1)
        for anchor in range(len(retained), prefix):
            if time.process_time() >= deadline:
                break
            result = engine.anchor(anchor, cap, direction, max(0.001, deadline - time.process_time()))
            finished.append(result)
            if result["status"] == "MARGINAL_WITNESS":
                raise ValueError("Resumed traversal disagrees with a complete exhaustion")
            if result["status"] != "EXHAUSTED":
                break
        complete = (len(retained) + len(finished) == prefix
                    and all(item["status"] == "EXHAUSTED" for item in finished))
        spent = cpu() - beginning
        accepted = complete and spent <= allowance
        if accepted and complete_counts([*retained, *finished], engine, cap, prefix) != other_total:
            raise ValueError("The two full anchor covers differ")
        report["tested"].append({"index": index, "status": "EXCLUDED_SPLIT" if accepted else "UNKNOWN",
                                 "anchor_prefix": prefix, "continued_direction": direction,
                                 "previously_completed_anchors": len(retained), "visited": finished,
                                 "other_complete_supports": other_total, "cpu_seconds": spent,
                                 "aggregate_followup_allowance": allowance})
    report.update(cpu_seconds=cpu() - before, wall_seconds=time.monotonic() - wall,
                  utc=prior.placement.stamp())
    write_receipt("resumed_anchors", report)


if __name__ == "__main__":
    main()
