"""Verify that chart-free closure survivors can realize the full source bank."""

import argparse
import hashlib
import json
import signal
from collections import Counter
from pathlib import Path
from time import perf_counter

from joint import complete_chart, literal_verify, solve_chart
from source_bank import (ROOT, anneal, coordinate_problem, independently_verify,
                         starting_digits, write_record)


TITLE = "### Follow-up 12 — Resolve the chart-free survivors by explicit witnesses\n"
INPUT = ROOT / "results/work/W103/chart_free.json"
REPLAY = ROOT / "results/work/W103/chart_free_replay.json"
LAYOUT = ROOT / "results/work/W103/subwindows.json"
RECEIPT = ROOT / "results/work/W103/survivors.jsonl"


def all_cases():
    menu = dict(json.loads(LAYOUT.read_text())["layout"]["selected"]["menu"])
    scoreboard = json.loads(INPUT.read_text())
    proofs = json.loads(REPLAY.read_text())
    cases = []
    rejected = 0
    for packet in scoreboard["cases"]:
        arm = packet["arms"][0]
        rows = tuple(map(tuple, arm["ciphertext"]))
        for result in arm["score"]:
            shift = result["shift"]
            if not shift:
                continue
            if result["stages"]["combined"]["rejected"]:
                rejected += 1
                assert result["stages"]["combined"]["colliding_labels"]
                continue
            i = result["menu_index"]
            cases.append((packet["seed"], i, "union", rows, (3, 5, 7), menu[i], shift, (1, 2), None))
    assert proofs["counts"]["two_tract"]["shifted"]["union_rejected"] == rejected == 147
    assert rejected + len(cases) == 192
    return rejected, cases


def try_case(index, case):
    seed, i, name, rows, periods, pair, shift, active, _ = case
    labels, outputs, sources = coordinate_problem(rows, periods, pair, shift, active)
    started = perf_counter()
    status, triples, searches = solve_chart(outputs, 5, 2026120365000 + index)
    report = {"index": index, "seed": seed, "menu_index": i, "stage": name,
              "chart_search_status": status, "chart_search_moves": searches}
    if status != "chart":
        return {**report, "status": "UNKNOWN", "wall_seconds": perf_counter() - started}
    first_chart = complete_chart(labels, triples)
    initial = starting_digits(labels, outputs, first_chart)
    source_start = literal_verify(rows, periods, first_chart, pair, shift, active)
    best, support, proposals, audits = anneal(outputs, sources, initial, 2026120366000 + index)
    witness = complete_chart(labels, [tuple(best[v] for v in term) for term in outputs])
    assert literal_verify(rows, periods, witness, pair, shift, active) == support
    return {**report, "status": "witness" if support <= 27 else "UNKNOWN", "best_chart": witness,
            "best_support": support, "starting_support": source_start, "proposals": proposals,
            "audits": audits, "wall_seconds": perf_counter() - started}


def verify(cases, pins):
    rows = [json.loads(line) for line in RECEIPT.read_text().splitlines()]
    assert rows[0] == pins
    complete = "total_wall_seconds" in rows[-1]
    records = rows[1:-1] if complete else rows[1:]
    assert len(records) <= len(cases)
    if complete:
        assert len(records) == len(cases)
    counts = Counter()
    support = []
    for index, (case, record) in enumerate(zip(cases, records)):
        assert index == record["index"] and case[:3] == (
            record["seed"], record["menu_index"], record["stage"])
        if record["chart_search_status"] == "chart":
            size = independently_verify(case, record)
            if record["status"] == "witness":
                support.append(size)
        else:
            assert record["status"] == "UNKNOWN"
        counts[record["status"]] += 1
    write_record({"scored": len(records), "counts": counts, "expected_survivors": len(cases),
                  "classification_complete": complete and counts["witness"] == len(cases),
                  "witness_support_range": [min(support), max(support)] if support else None,
                  "proposals": sum(record.get("proposals", 0) for record in records),
                  "audits": sum(record.get("audits", 0) for record in records),
                  "wall_seconds": rows[-1].get("total_wall_seconds")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    signal.alarm(900)
    started = perf_counter()
    note = (ROOT / "notes/work/WORK_W103.md").read_text()
    protocol = note.split(TITLE, 1)[1].split("\n## Results", 1)[0].split("\n### Follow-up", 1)[0].rstrip()
    rejected, cases = all_cases()
    sources = (Path(__file__), Path(__file__).with_name("source_bank.py"),
               Path(__file__).with_name("joint.py"), INPUT, REPLAY, LAYOUT)
    pins = {"protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
            "sources_and_inputs": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
            "rejected": rejected, "survivors": len(cases)}
    if args.replay:
        verify(cases, pins)
    else:
        write_record(pins)
        for i, case in enumerate(cases):
            write_record(try_case(i, case))
        write_record({"total_wall_seconds": perf_counter() - started})


if __name__ == "__main__":
    main()
