"""Run a follow-up chart menu and seal only independently testable decisions."""

import argparse
from collections import Counter
from hashlib import sha256
from time import process_time

from screen import JOIN_LIMITS, decision, packet_projection, project
from settings import GENERATED, chart_rows, corrected_chart, digest, menu, read_json, write_json


def run(public, total_cpu, all_chart_projections):
    start = process_time()
    join_deadline = start + total_cpu * .75
    packets = public["packets"]
    records = {}
    decision_cache = {}
    for label, packet in sorted(packets.items()):
        p = len(packet["chart"])
        trials = menu(packet)
        joined = []
        windows = packet["windows"]
        for correction in trials:
            chart = corrected_chart(packet["chart"], correction)
            problem = chart_rows(windows, chart)
            if problem not in decision_cache:
                decision_cache[problem] = decision(problem, p, join_deadline, JOIN_LIMITS)
            # Projection and row proof have different dependencies across doses.
            joined.append(decision_cache[problem].copy())
        records[label] = {"menu": trials, "joined": joined}
    counts = dict(Counter(trial["status"] for record in records.values() for trial in record["joined"]))
    join_cpu = process_time() - start
    print(f"{counts} from {len(decision_cache)} distinct charted row sets in {join_cpu:.3f} CPU s", flush=True)

    for label, record in records.items():
        packet = packets[label]
        viable = [(correction, trial) for correction, trial in zip(record["menu"], record["joined"])
                  if trial["status"] == "SAT"]
        resolved_unique = len(viable) == 1 and all(t["status"] != "UNKNOWN" for t in record["joined"])
        if all_chart_projections or resolved_unique:
            for correction, trial in viable:
                chart = corrected_chart(packet["chart"], correction)
                trial["projection"] = project(packet["windows"], chart, trial, start + total_cpu)
            record["predictions"] = packet_projection(record, packet["windows"])
        else:
            record["predictions"] = [[None] * 8 for _ in packet["windows"]]
    return {"public_sha256": digest(public), "packets": records, "counts": counts,
            "unique_row_sets": len(decision_cache), "joined_cpu_seconds": join_cpu,
            "cpu_seconds": process_time() - start}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cohort", choices=("depth", "close"))
    args = parser.parse_args()
    public = read_json(GENERATED / f"{args.cohort}_public.json")
    total_cpu = {"depth": 300, "close": 240}[args.cohort]
    result = run(public, total_cpu, args.cohort == "close")
    path = GENERATED / f"{args.cohort}_seal.json"
    write_json(path, result)
    print(f"sealed {args.cohort} {sha256(path.read_bytes()).hexdigest()} after {result['cpu_seconds']:.3f} CPU s")


if __name__ == "__main__":
    main()
