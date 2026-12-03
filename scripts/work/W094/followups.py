#!/usr/bin/env python3
"""Exhaust the remaining exact widths and test one omitted wrap pair."""

import hashlib
import json
import random
import runpy
import subprocess
import time
from collections import Counter
from fractions import Fraction
from itertools import combinations

from audit import replay_components, replay_independence, replay_rows
from screen_wraps import build_packet, write_receipt
from wraps import NOTE, counts_from_hits, disposition, in_body, load_inputs, maps, menu, score, wrap_labels

from catalogue import ATTEMPT_CAP, BRUTE, CUTS, REPLICATES, WRAPPER, cut_replay, make_catalogue
from catalogue import selector, verify_selector
from flanks import free_runs, geometry
from replay import digest
from robust_flanks import multiplicity_groups

LAWS = (("rotation", 94052026), ("shape", 94062026))


def deletions(arrows, novel, chart):
    has_tie = [a == chart[1].get(b) and held_out for (a, b), held_out in zip(arrows, novel)]
    if not any(has_tie) or disposition(arrows, novel, *chart) != "conflict":
        return []
    return [i for i in range(len(arrows)) if disposition(
        arrows[:i] + arrows[i+1:], novel[:i] + novel[i+1:], *chart
    ) == "hit"]


def conflict_graph(core, arrows, novel):
    def conflict(p, q):
        return (p[0] == q[0]) != (p[1] == q[1])

    forced = [i for i, arrow in enumerate(arrows) if any(conflict(arrow, pair) for pair in core)]
    within_wrap = [(i, j) for i, j in combinations(range(len(arrows)), 2)
                   if conflict(arrows[i], arrows[j])]
    possible = []
    if forced or within_wrap:
        for i in range(len(arrows)):
            if any(j != i for j in forced) or any(i not in edge for edge in within_wrap):
                continue
            if any(j != i and held_out and arrow in core
                   for j, (arrow, held_out) in enumerate(zip(arrows, novel))):
                possible.append(i)
    return possible, forced, within_wrap


def read_menus(packet, entries):
    largest = max(map(len, packet.values()))
    wider = [t for t in menu(entries, range(5, largest + 1)) if in_body(packet, t)]
    narrower = [t for t in menu(entries, range(2, 5)) if in_body(packet, t)]
    assert len({t.key for t in wider + narrower}) == len(wider) + len(narrower)
    return wider, narrower


def tally(packet, wider, narrower, charts, audit=False):
    exact = []
    corrected = []
    counts = Counter()
    wide_counts = Counter()
    repaired_counts = Counter()
    witnesses = []
    for trial in wider:
        a, b = trial.pair
        arrows = ((packet[a][x], packet[b][y]) for x, y in trial.wrap)
        state = disposition(arrows, trial.novel, *charts[trial.identifier])
        counts[state] += 1
        wide_counts[trial.k, state] += 1
        if state == "hit":
            exact.append(trial)
    for trial in narrower:
        arrows = wrap_labels(packet, trial)
        chart = charts[trial.identifier]
        repairs = deletions(arrows, trial.novel, chart)
        repaired_counts[trial.k, bool(repairs)] += 1
        if repairs:
            corrected.append(trial)
        if audit:
            a, b = trial.pair
            core = {(packet[a][x], packet[b][y]) for x, y in trial.core}
            replay, forced, edges = conflict_graph(core, arrows, trial.novel)
            assert repairs == replay
            witnesses.append({"id": trial.key, "wrap": list(zip(trial.wrap, arrows)),
                              "novel": trial.novel, "forced": forced, "wrap_edges": edges,
                              "deletion_options": repairs})
    result = {"exact_ids": [t.key for t in exact], "one_defect_ids": [t.key for t in corrected],
              "wide_counts": counts, **counts_from_hits(exact + corrected)}
    if audit:
        reference_result = score(packet, wider, charts)
        replay_counts, _, _ = replay_rows(packet, wider, reference_result)
        assert replay_counts == counts
        assert result["exact_ids"] == reference_result["hits"]
        assert result["T"] == replay_independence(replay_components(exact + corrected))
        result["wide_by_width"] = [[k, status, n] for (k, status), n in sorted(wide_counts.items())]
        result["narrow_by_width"] = [[k, hit, n] for (k, hit), n in sorted(repaired_counts.items())]
        result["narrow_witnesses"] = witnesses
    return result


def controls():
    base = list(range(22)) + [0, 2, 4, 6, 8, 10]
    wing = [22, 23, 24, 5, 25, 26, 27]
    packet = {"E1": wing + base, "W1": [x + 40 for x in base + wing]}
    entry = ("wide", ("E1", 7, 35), ("W1", 0, 28))
    wider, narrow = read_menus(packet, [entry])
    observed = tally(packet, wider, narrow, maps(packet, [entry]), audit=True)
    assert observed["exact_ids"] == ["wide:left:7"]
    rival = {key: values.copy() for key, values in packet.items()}
    rival["W1"][28], rival["W1"][31] = rival["W1"][31], rival["W1"][28]
    assert Counter(rival["W1"]) == Counter(packet["W1"])
    rival_score = tally(rival, [w for w in wider if w.k == 7], narrow,
                        maps(rival, [entry]), audit=True)
    assert not rival_score["exact_ids"] and rival_score["wide_counts"]["conflict"] == 1

    core = ((0, 10), (1, 11), (2, 12))
    chart = (dict(core), {b: a for a, b in core})
    cases = (
        (((0, 10), (1, 13)), (True, True), [1]),
        (((0, 10), (1, 13)), (False, True), []),
        (((0, 10), (1, 13), (3, 12)), (True, True, True), []),
        (((0, 10), (4, 13), (4, 14)), (True, True, True), [1, 2]),
        (((0, 10), (4, 13)), (True, True), []),
    )
    for arrows, novel, expected in cases:
        assert deletions(arrows, novel, chart) == expected == conflict_graph(core, arrows, novel)[0]
    return {"wide_planted": observed["exact_ids"], "wide_conflict": rival_score["wide_counts"],
            "one_defect_cases": len(cases)}


def compare(process, brute, bodies, entries, wider, narrower, charts, observed):
    protected, _ = geometry(bodies, entries)
    runs, _ = free_runs(bodies, protected)
    grouping = [multiplicity_groups(run["values"]) for run in runs]
    catalogue = make_catalogue(entries)
    reports = {}
    for mode, seed in LAWS:
        started = time.monotonic()
        rng = random.Random(seed)
        rows = []
        accepted = []
        reasons = Counter()
        runtime_error = None
        for attempt in range(1, ATTEMPT_CAP + 1):
            try:
                packet = build_packet(bodies, protected, runs, mode, rng, grouping)
            except RuntimeError as err:
                runtime_error = str(err)
                break
            cuts, endpoints = selector(process, packet)
            assert cuts == cut_replay(packet)
            if attempt <= 2:
                assert verify_selector(brute, packet, endpoints)
            if cuts != CUTS:
                status = "cut_mismatch"
            elif endpoints != catalogue:
                status = "catalogue_mismatch"
            else:
                status = "accepted"
                result = tally(packet, wider, narrower, charts)
                accepted.append({"attempt": attempt, "T": result["T"],
                                 "exact": result["exact_ids"], "one_defect": result["one_defect_ids"]})
            rows.append({"attempt": attempt, "digest": digest(packet), "status": status})
            reasons[status] += 1
            if len(accepted) == REPLICATES:
                break
        histogram = Counter(row["T"] for row in accepted)
        exceed = sum(n for t, n in histogram.items() if t >= observed)
        tail = str(Fraction(exceed + 1, REPLICATES + 1)) if len(accepted) == REPLICATES else None
        reports[mode] = {
            "seed": seed, "proposals": rows, "reasons": reasons, "accepted": accepted,
            "T_histogram": histogram, "exceedances": exceed, "tail": tail,
            "runtime_error": runtime_error, "wall_seconds": round(time.monotonic() - started, 6),
        }
        print(json.dumps({"reference": mode, "reasons": reasons, "T": histogram, "tail": tail,
                          "wall_seconds": reports[mode]["wall_seconds"]}), flush=True)
    return reports


def main():
    started = time.monotonic()
    checks = controls()
    bodies, entries = load_inputs()
    wider, narrower = read_menus(bodies, entries)
    charts = maps(bodies, entries)
    observed = tally(bodies, wider, narrower, charts, audit=True)
    expected_wide = sum(max(0, min(a0, len(bodies[b]) - b1) - 4)
                        + max(0, min(len(bodies[a]) - a1, b0) - 4)
                        for _, (a, a0, a1), (b, b0, b1) in entries)
    assert expected_wide == len(wider)
    print(json.dumps({"controls": checks, "wider_rows": len(wider), "narrow_rows": len(narrower),
                      "eye": {k: observed[k] for k in ("wide_counts", "T", "exact_ids", "one_defect_ids")}}),
          flush=True)
    brute = runpy.run_path(str(BRUTE))["brute_detector"]
    with subprocess.Popen(["node", str(WRAPPER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True) as process:
        nulls = compare(process, brute, bodies, entries, wider, narrower, charts, observed["T"])
    assert process.returncode == 0
    tails = [ref["tail"] for ref in nulls.values()]
    verdict = "UNCLEAR"
    if all(tail is not None for tail in tails):
        if not observed["hits"]:
            verdict = "NOTHING"
        elif observed["T"] >= 2 and max(map(Fraction, tails)) <= Fraction(1, 20):
            verdict = "SIGNAL"
    note = NOTE.read_text(encoding="utf-8")
    section1 = note.split("## Follow-up 1", 1)[1].split("\n## ", 1)[0].strip()
    section2 = note.split("## Follow-up 2", 1)[1].split("\n## ", 1)[0].strip()
    protocol = "\n".join((section1, section2))
    write_receipt("followups.json", {
        "controls": checks, "wider_rows": len(wider), "narrow_rows": len(narrower),
        "max_width": max(t.k for t in wider), "observed": observed, "nulls": nulls,
        "verdict": verdict, "wall_seconds": round(time.monotonic() - started, 6),
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
    })
    print(json.dumps({"verdict": verdict, "wall_seconds": round(time.monotonic() - started, 6)}))


if __name__ == "__main__":
    main()
