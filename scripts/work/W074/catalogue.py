#!/usr/bin/env python3
"""Reproduce the atlas selector within the flank null and certify the two repairs."""

import json
import random
import runpy
import subprocess
import time
from collections import Counter
from fractions import Fraction
from pathlib import Path

from flanks import draw, free_runs, geometry, set_flank_status
from replay import BODY_ORDER, OUT, ROOT, digest, read_atlas_columns, read_json_sequences, write_json
from robust_flanks import flank_hit, multiplicity_groups, sample_run
from screen import has_double


ATTEMPT_CAP = 8192
REPLICATES = 399
WRAPPER = Path(__file__).with_name("detect.cjs")
BRUTE = ROOT / "results/eye_leave_one_message_out_20261029/continuation_fixed_mask.py"
CUTS = (0, 24, 24, 2, 5, 5, 9, 20, 20)


def selector(process, packet):
    framed = [packet[body] for body in BODY_ORDER]
    process.stdin.write(json.dumps(framed, separators=(",", ":")) + "\n")
    process.stdin.flush()
    line = process.stdout.readline()
    if not line:
        raise RuntimeError(f"atlas detector closed its pipe, status {process.poll()}")
    result = json.loads(line)
    return tuple(result["cuts"]), sorted(tuple(row) for row in result["endpoints"])


def verify_selector(brute, packet, endpoint_rows):
    framed = [packet[body] for body in BODY_ORDER]
    return brute(framed, list(range(len(framed)))) == endpoint_rows


def cut_replay(packet):
    cuts = []
    for i, body in enumerate(BODY_ORDER):
        prefix_lengths = []
        for earlier in BODY_ORDER[:i]:
            prefix_lengths.append(next(
                (pos for pos, (x, y) in enumerate(zip(packet[body], packet[earlier])) if x != y),
                min(len(packet[body]), len(packet[earlier])),
            ))
        cuts.append(max(prefix_lengths, default=0))
    return tuple(cuts)


def shape_packet(bodies, protected, runs, groups, rng):
    packet = {body: seq.copy() for body, seq in bodies.items()}
    for run, grouping in zip(runs, groups):
        _, sample = sample_run(run, grouping, rng)
        packet[run["name"]][run["lo"]:run["hi"]] = sample
    for name in BODY_ORDER:
        assert not has_double(packet[name])
        assert all(packet[name][i] == bodies[name][i] for i in protected[name])
    return packet


def conditioned_draws(process, brute, bodies, refs, runs, protected, endpoints, observed):
    plans = (("rotation", 74072026), ("shape", 74082026))
    grouping = [multiplicity_groups(run["values"]) for run in runs]
    reports = {}
    for label, seed in plans:
        rng = random.Random(seed)
        reasons = Counter()
        checked = []
        samples = []
        for attempt in range(1, ATTEMPT_CAP + 1):
            if label == "rotation":
                packet, _ = draw(bodies, protected, runs, label, rng)
            else:
                packet = shape_packet(bodies, protected, runs, grouping, rng)
            cut_tuple, rows = selector(process, packet)
            if attempt <= 2:
                assert cut_tuple == cut_replay(packet) and verify_selector(brute, packet, rows)
                checked.append(attempt)
            if cut_tuple != CUTS:
                reasons["cut_mismatch"] += 1
            elif rows != endpoints:
                reasons["catalogue_mismatch"] += 1
            else:
                hits = sum(flank_hit(packet, ref) for ref in refs)
                samples.append({"attempt": attempt, "hits": hits, "seq_sha256": digest(packet)})
            if len(samples) == REPLICATES:
                break
        assert len(samples) + sum(reasons.values()) == attempt
        exceed = sum(row["hits"] >= observed for row in samples)
        reports[label] = {
            "seed": seed,
            "proposals": attempt,
            "accepted": len(samples),
            "independent_detector_proposals": checked,
            "rejections": reasons,
            "exceedances": exceed,
            "tail": str(Fraction(exceed + 1, REPLICATES + 1)) if len(samples) == REPLICATES else None,
            "retained": samples,
        }
        print(json.dumps({key: value for key, value in reports[label].items() if key != "retained"}), flush=True)
    return reports


def make_catalogue(entries):
    return sorted(
        (BODY_ORDER.index(source), BODY_ORDER.index(target), lo, hi, start, end)
        for _, (source, lo, hi), (target, start, end) in entries
    )


def witnesses(bodies, entries, refs):
    endpoints = {entry[0]: entry[1:] for entry in entries}
    out = []
    for ref in refs:
        if not flank_hit(bodies, ref):
            continue
        source, lo, hi = ref["left"]
        target, start, end = ref["right"]
        original_left, original_right = endpoints[ref["id"]]
        assert (source, target) == (original_left[0], original_right[0])
        assert hi - lo == end - start
        core = list(zip(range(original_left[1], original_left[2]),
                        range(original_right[1], original_right[2])))
        flap = list(zip(range(lo, hi), range(start, end)))
        reject = flap[-1] if ref["side"] == "left" else flap[0]
        keep = [pair for pair in flap if pair != reject]
        core_arrows = {(bodies[source][a], bodies[target][b]) for a, b in core}
        flank_arrows = {(bodies[source][a], bodies[target][b]) for a, b in keep}
        joint = core_arrows | flank_arrows
        assert len(joint) == len({a for a, _ in joint}) == len({b for _, b in joint})
        bad_a, bad_b = bodies[source][reject[0]], bodies[target][reject[1]]
        conflicts = [{"cells": [a, b], "arrow": [bodies[source][a], bodies[target][b]]}
                     for a, b in core
                     if (bodies[source][a] == bad_a) != (bodies[target][b] == bad_b)]
        assert conflicts
        out.append({
            "id": ref["id"], "side": ref["side"], "bodies": [source, target],
            "flanks": [[lo, hi], [start, end]],
            "drop_cells": reject, "drop_arrow": [bad_a, bad_b], "core_conflicts": conflicts,
            "retained_arrows_by_cell": [
                {"cells": [a, b], "arrow": [bodies[source][a], bodies[target][b]],
                 "core_arrow": (bodies[source][a], bodies[target][b]) in core_arrows}
                for a, b in keep
            ],
            "distinct_core_arrows_reused": len(core_arrows & flank_arrows),
            "distinct_new_arrows": len(flank_arrows - core_arrows),
        })
    return out


def main():
    started = time.perf_counter()
    brute = runpy.run_path(str(BRUTE))["brute_detector"]
    bodies = {body: seq[1:] for body, seq in read_json_sequences().items()}
    entries = read_atlas_columns()
    expected = make_catalogue(entries)
    protected, refs = geometry(bodies, entries)
    runs, movable = free_runs(bodies, protected)
    set_flank_status(refs, movable)
    refs = [ref for ref in refs if ref["status"] == "eligible"]
    repairs = witnesses(bodies, entries, refs)
    original = json.loads((OUT / "flanks.json").read_text())
    assert len(repairs) == original["observed"]["hits"]

    with subprocess.Popen(["node", str(WRAPPER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True) as process:
        cut_tuple, endpoint_rows = selector(process, bodies)
        assert cut_tuple == CUTS == cut_replay(bodies)
        assert endpoint_rows == expected and verify_selector(brute, bodies, expected)
        draws = conditioned_draws(process, brute, bodies, refs, runs, protected, expected, len(repairs))
    assert process.returncode == 0
    tails = [row["tail"] for row in draws.values()]
    survives = None if None in tails else all(Fraction(tail) <= Fraction(1, 20) for tail in tails)
    out = {
        "eligibility_count": len(refs),
        "catalogue_size": len(expected),
        "cuts": CUTS,
        "repairs": repairs,
        "conditional_nulls": draws,
        "survives_both": survives,
        "wall_seconds": round(time.perf_counter() - started, 6),
    }
    write_json("catalogue.json", out)
    print(json.dumps({key: value for key, value in out.items() if key != "conditional_nulls"}))


if __name__ == "__main__":
    main()
