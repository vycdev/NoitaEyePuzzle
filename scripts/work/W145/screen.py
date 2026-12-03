"""Evaluate and seal the chart menu using only the public packet."""

import argparse
from collections import Counter
from hashlib import sha256
from time import perf_counter, process_time

from settings import GENERATED, chart_rows, corrected_chart, digest, menu, read_json, write_json
from solver import Budget, RankProblem, SearchLimit, forecast, pack_witness, unpack_witness

JOIN_CPU = 700
SEPARATE_CPU = 600
PROJECT_CPU = 350
JOIN_LIMITS = (2.0, 40_000, 100_000, 0)
SEPARATE_LIMITS = (0.12, 1_000, 18_000, 0)
RANK_LIMITS = (0.5, 25_000, 50_000, 0)
CELL_LIMITS = (0.18, 8_000, 12_000, 30_000)


def budget_for(deadline, limits):
    seconds, ranks, covers, trails = limits
    return Budget(min(deadline, process_time() + seconds), ranks, covers, trails)


def decision(rows, p, deadline, limits):
    if process_time() >= deadline:
        return {"status": "UNKNOWN", "reason": "pool_cpu"}
    problem = RankProblem(rows, p)
    if problem.graph is None:
        return {"status": "UNSAT", "reason": problem.reason}
    budget = budget_for(deadline, limits)
    try:
        witness = problem.find(budget)
    except SearchLimit as cap:
        return {"status": "UNKNOWN", "reason": str(cap), "nodes": budget.usage()}
    result = {"status": "SAT" if witness is not None else "UNSAT",
              "reason": "complete_search", "nodes": budget.usage(),
              "components": [len(group) for group in problem.graph[0]]}
    if witness is not None:
        result["witness"] = pack_witness(witness)
    return result


def assess_ranks(problem, reference, all_names, deadline):
    budget = budget_for(deadline, RANK_LIMITS)
    try:
        other = problem.find(budget, skip=reference[0])
    except SearchLimit as cap:
        return {"state": "UNKNOWN", "reason": str(cap), "nodes": budget.usage()}
    if other is not None:
        return {"state": "multiple_observed", "alternative": pack_witness(other), "nodes": budget.usage()}
    hidden_only = set(all_names) - reference[0].keys()
    state = "unique_observed" if hidden_only and problem.p - len(reference[0]) > 1 else "unique_all"
    return {"state": state, "hidden_only": sorted(hidden_only), "nodes": budget.usage()}


def project(windows, chart, record, deadline):
    problem = RankProblem(chart_rows(windows, chart), len(chart))
    reference = unpack_witness(record["witness"])
    rank_state = assess_ranks(problem, reference, [name for w in windows for name in w["names"]], deadline)
    others = []
    reference_paths = forecast(chart, windows, reference)
    alternative_paths = []
    if rank_state["state"] == "multiple_observed":
        alternative_paths.append(forecast(chart, windows, unpack_witness(rank_state["alternative"])))

    calls, queries = [], Counter()
    for window_index, (window, reference_path) in enumerate(zip(windows, reference_paths)):
        calls.append([])
        suffix = window["names"][len(window["glyphs"]) - 1:]
        reset = chart[window["glyphs"][-1]]
        for i, glyph in enumerate(reference_path):
            if any(paths[window_index][i] != glyph for paths in alternative_paths):
                calls[-1].append(["multiple", None])
                queries["witness_reuse"] += 1
                continue
            budget = budget_for(deadline, CELL_LIMITS)
            try:
                alternative = problem.alternative_cell(budget, reset, suffix[:i + 1], chart[glyph])
            except SearchLimit as cap:
                calls[-1].append(["UNKNOWN", None])
                queries[f"cap_{cap}"] += 1
            else:
                if alternative is None:
                    calls[-1].append(["unanimous", glyph])
                    queries["unanimous"] += 1
                else:
                    paths = forecast(chart, windows, alternative)
                    assert paths[window_index][i] != glyph
                    alternative_paths.append(paths)
                    others.append(pack_witness(alternative))
                    calls[-1].append(["multiple", None])
                    queries["new_witness"] += 1
            queries.update({f"{kind}_nodes": nodes for kind, nodes in budget.usage().items()})

    return {"ranks": rank_state, "cells": calls, "other_witnesses": others, "queries": dict(queries)}


def packet_projection(record, windows):
    viable = [trial for trial in record["joined"] if trial["status"] == "SAT"]
    resolved = all(trial["status"] != "UNKNOWN" for trial in record["joined"])
    output = [[None] * (len(w["names"]) + 1 - len(w["glyphs"])) for w in windows]
    if viable and resolved:
        for i, window in enumerate(output):
            for j in range(len(window)):
                votes = {tuple(trial["projection"]["cells"][i][j]) for trial in viable}
                if len(votes) == 1:
                    status, glyph = votes.pop()
                    if status == "unanimous":
                        window[j] = glyph
    return output


def solve_packets(packets, join_cpu=JOIN_CPU, separate_cpu=SEPARATE_CPU, project_cpu=PROJECT_CPU):
    used_cpu, counters = {}, {}
    start = process_time()
    deadline = start + join_cpu
    reports = {}
    for packet_id, packet in sorted(packets.items()):
        p = len(packet["chart"])
        trials = menu(packet)
        joined = [
            decision(chart_rows(packet["windows"], corrected_chart(packet["chart"], correction)),
                     p, deadline, JOIN_LIMITS)
            for correction in trials
        ]
        reports[packet_id] = {"menu": trials, "joined": joined}
    used_cpu["joined"] = process_time() - start
    counters["joined"] = dict(Counter(
        trial["status"] for report in reports.values() for trial in report["joined"]
    ))
    print(f"joined decisions {counters['joined']} in {used_cpu['joined']:.3f} CPU s", flush=True)

    start = process_time()
    deadline = start + project_cpu
    for packet_id, report in reports.items():
        packet = packets[packet_id]
        for correction, trial in zip(report["menu"], report["joined"]):
            if trial["status"] == "SAT":
                chart = corrected_chart(packet["chart"], correction)
                trial["projection"] = project(packet["windows"], chart, trial, deadline)
        report["predictions"] = packet_projection(report, packet["windows"])
    used_cpu["projection"] = process_time() - start
    print(f"projections in {used_cpu['projection']:.3f} CPU s", flush=True)

    start = process_time()
    deadline = start + separate_cpu
    cache, witnesses = {}, []
    for packet_id, report in reports.items():
        packet = packets[packet_id]
        p = len(packet["chart"])
        report["separate"] = [[] for _ in packet["windows"]]
        for correction in report["menu"]:
            chart = corrected_chart(packet["chart"], correction)
            for records, window in zip(report["separate"], packet["windows"]):
                rows = chart_rows([window], chart)
                if rows not in cache:
                    result = decision(rows, p, deadline, SEPARATE_LIMITS)
                    if result["status"] == "SAT":
                        witnesses.append(result.pop("witness"))
                        result["witness_index"] = len(witnesses) - 1
                    cache[rows] = result
                records.append(cache[rows])
    used_cpu["separate"] = process_time() - start
    counters["separate"] = dict(Counter(
        trial["status"] for report in reports.values() for window in report["separate"] for trial in window
    ))
    print(f"separate decisions {counters['separate']} on {len(cache)} row sets in "
          f"{used_cpu['separate']:.3f} CPU s", flush=True)

    return {"packets": reports, "separate_witnesses": witnesses, "cpu_seconds": used_cpu, "counts": counters,
            "unique_separate_rows": len(cache)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cohort", default="main")
    args = parser.parse_args()
    start = perf_counter()
    public = read_json(GENERATED / f"{args.cohort}_public.json")
    reports = solve_packets(public["packets"])
    sealed = {"public_sha256": digest(public), **reports}
    path = GENERATED / f"{args.cohort}_seal.json"
    write_json(path, sealed)
    print(f"seal {sha256(path.read_bytes()).hexdigest()} in {perf_counter() - start:.3f} wall s")


if __name__ == "__main__":
    main()
