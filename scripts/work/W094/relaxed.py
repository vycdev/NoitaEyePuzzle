#!/usr/bin/env python3
"""Check catalogue-conditioned null support with the immediate flanks free."""

import hashlib
import json
import random
import runpy
import subprocess
import time
from collections import Counter
from fractions import Fraction
from itertools import combinations

from audit import replay_rows
from screen_wraps import build_packet, write_receipt
from support import ShapeRun, rotation_support, shape_support
from verify_proposals import direct_cuts, packet_checks
from wraps import BODY_ORDER, OUT, load_inputs, maps, menu, score, select_independent

from catalogue import ATTEMPT_CAP, BRUTE, CUTS, REPLICATES, WRAPPER, make_catalogue
from catalogue import selector, verify_selector
from flanks import free_runs, geometry
from replay import digest
from robust_flanks import multiplicity_groups

LAWS = (("rotation", 94082026), ("shape", 94092026))


def core_mask(bodies, entries):
    fixed = {name: set(range(24)) for name in bodies}
    for _, source, target in entries:
        for name, lo, hi in (source, target):
            fixed[name].update(range(lo, hi))
    return fixed


def constraints(bodies, entries, charts):
    rules = []
    cut_by_name = dict(zip(BODY_ORDER, CUTS))
    for identifier, (a, a0, a1), (b, b0, b1) in entries:
        for side, i, j in (("left", a0 - 1, b0 - 1), ("right", a1, b1)):
            if cut_by_name[a] <= i < len(bodies[a]) and cut_by_name[b] <= j < len(bodies[b]):
                rules.append((f"{identifier}:{side}", (a, i), (b, j), charts[identifier]))
    for i, body in enumerate(BODY_ORDER):
        if CUTS[i] != 24:
            continue
        for earlier in BODY_ORDER[:i]:
            if bodies[body][:24] == bodies[earlier][:24]:
                rules.append((f"cut:{earlier}:{body}", (earlier, 24), (body, 24), None))
    return rules


def holds(a, b, chart):
    if chart is None:
        return a != b
    forward, inverse = chart
    return forward.get(a, b) != b or inverse.get(b, a) != a


def patched_packet(bodies, runs, updates):
    packet = {body: base.copy() for body, base in bodies.items()}
    for index, values in updates.items():
        run = runs[index]
        packet[run["name"]][run["lo"]:run["hi"]] = values
    return packet


def checked_witness(process, brute, packet, bodies, protected, runs, law, catalogue):
    packet_checks(packet, bodies, protected, runs, law)
    cuts, endpoints = selector(process, packet)
    assert cuts == direct_cuts(packet) and verify_selector(brute, packet, endpoints)
    return cuts == CUTS and endpoints == catalogue


def support_trial(process, brute, bodies, protected, runs, catalogue, law, trials, charts):
    lookup = {(run["name"], i): (index, i - run["lo"]) for index, run in enumerate(runs)
              for i in range(run["lo"], run["hi"])}
    solve, structures = (rotation_support, runs) if law == "rotation" else (
        shape_support, [ShapeRun(run) for run in runs]
    )
    dispositions = Counter()
    candidates = []
    passed = []
    unexcluded = []
    reachable = []
    for trial in trials:
        state, updates = solve(bodies, trial, charts[trial.identifier], structures, lookup)
        dispositions[state["status"]] += 1
        if state["status"] != "impossible":
            unexcluded.append(trial)
        if updates is None:
            continue
        packet = patched_packet(bodies, runs, updates)
        assert replay_rows(packet, [trial])[1] == 1
        keep = checked_witness(process, brute, packet, bodies, protected, runs, law, catalogue)
        if keep:
            passed.append(trial.key)
        reachable.append((trial, updates))
        candidates.append({"trial": trial.key, "digest": digest(packet), "passes_catalogue": keep,
                           "updates": updates, **state})

    merged = []
    tested = 0
    for (a, updates_a), (b, updates_b) in combinations(reachable, 2):
        if a.pair == b.pair or not a.physical.isdisjoint(b.physical):
            continue
        if any(updates_a[i] != updates_b[i] for i in updates_a.keys() & updates_b.keys()):
            continue
        updates = {**updates_a, **updates_b}
        packet = patched_packet(bodies, runs, updates)
        result = score(packet, trials, charts)
        assert a.key in result["hits"] and b.key in result["hits"]
        replay_rows(packet, trials, result)
        tested += 1
        if result["T"] < 2:
            continue
        keep = checked_witness(process, brute, packet, bodies, protected, runs, law, catalogue)
        merged.append({"tries": tested, "rows": [a.key, b.key], "digest": digest(packet),
                       "passes_catalogue": keep, "T": result["T"], "updates": updates})
        if keep:
            break
    return {"counts": dispositions, "possible": candidates, "catalogue_witnesses": passed,
            "possible_independence_upper_bound": len(select_independent([[t] for t in unexcluded])),
            "merged": merged, "merge_attempts": tested}


def sample(process, brute, bodies, protected, runs, catalogue, law, seed, trials, charts, observed, rules):
    rng = random.Random(seed)
    groups = [multiplicity_groups(run["values"]) for run in runs]
    outcomes = Counter()
    raw_hits = Counter()
    reasons = Counter()
    positives = []
    retained = []
    stream = hashlib.sha256()
    error = None
    quick_rejected = 0
    for attempt in range(1, ATTEMPT_CAP + 1):
        try:
            packet = build_packet(bodies, protected, runs, law, rng, groups)
        except RuntimeError as err:
            error = str(err)
            break
        cuts = direct_cuts(packet)
        if cuts != CUTS:
            status = "cut_mismatch"
        elif any(not holds(packet[a[0]][a[1]], packet[b[0]][b[1]], chart) for _, a, b, chart in rules):
            status = "catalogue_mismatch"
            quick_rejected += 1
        else:
            found_cuts, endpoints = selector(process, packet)
            assert found_cuts == cuts
            status = "accepted" if endpoints == catalogue else "catalogue_mismatch"
        if attempt in (1, 2, ATTEMPT_CAP):
            found_cuts, endpoints = selector(process, packet)
            exact = "cut_mismatch" if found_cuts != CUTS else (
                "catalogue_mismatch" if endpoints != catalogue else "accepted"
            )
            assert status == exact and cuts == found_cuts and verify_selector(brute, packet, endpoints)
        if status == "accepted":
            result = score(packet, trials, charts)
            outcomes[result["T"]] += 1
            raw_hits[len(result["hits"])] += 1
            if result["T"] > 0:
                replay_rows(packet, trials, result)
                assert checked_witness(process, brute, packet, bodies, protected, runs, law, catalogue)
                positives.append({"attempt": attempt, **result})
        row = {"attempt": attempt, "digest": digest(packet), "status": status}
        stream.update((json.dumps(row, separators=(",", ":")) + "\n").encode())
        if attempt <= 2 or status == "accepted":
            retained.append(row)
        reasons[status] += 1
        if reasons["accepted"] == REPLICATES:
            break
    exceed = sum(n for value, n in outcomes.items() if value >= observed)
    tail = str(Fraction(exceed + 1, REPLICATES + 1)) if reasons["accepted"] == REPLICATES else None
    return {"seed": seed, "counts": reasons, "T_histogram": outcomes, "raw_hit_histogram": raw_hits,
            "tail": tail, "positive_packets": positives, "retained_proposals": retained,
            "proposal_stream_sha256": stream.hexdigest(), "quick_catalogue_rejections": quick_rejected,
            "error": error}


def main():
    start = time.monotonic()
    bodies, entries = load_inputs()
    charts = maps(bodies, entries)
    trials = menu(entries)
    protected = core_mask(bodies, entries)
    original, _ = geometry(bodies, entries)
    assert all(protected[key] <= original[key] for key in bodies)
    freed = {key: sorted(original[key] - protected[key]) for key in bodies}
    runs, _ = free_runs(bodies, protected)
    catalogue = make_catalogue(entries)
    rules = constraints(bodies, entries, charts)
    brute = runpy.run_path(str(BRUTE))["brute_detector"]
    observed = json.loads((OUT / "screen.json").read_text())["observed"]["T"]
    reports = {}
    with subprocess.Popen(["node", str(WRAPPER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True) as process:
        for law, seed in LAWS:
            supported = support_trial(process, brute, bodies, protected, runs, catalogue, law, trials, charts)
            print(json.dumps({"law": law, "support": supported["counts"],
                              "catalogue_witnesses": supported["catalogue_witnesses"],
                              "merge_hits": sum(p["passes_catalogue"] for p in supported["merged"])}), flush=True)
            draws = sample(process, brute, bodies, protected, runs, catalogue, law, seed, trials, charts, observed, rules)
            print(json.dumps({"law": law, **{k: draws[k] for k in ("counts", "T_histogram", "tail")}}),
                  flush=True)
            reports[law] = {"support": supported, "sample": draws}
    assert process.returncode == 0
    write_receipt("relaxed.json", {"freed_cells": freed, "runs": len(runs), "observed_T": observed,
                                   "laws": reports, "wall_seconds": round(time.monotonic() - start, 6)})


if __name__ == "__main__":
    main()
