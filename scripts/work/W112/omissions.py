"""Certify which fixed-clock subsets remain compatible after panel omissions."""

import json
from itertools import combinations
from pathlib import Path
import random
import time

from run import (OUT, brute_maxima, cpu, literal, load_eyes, pins, receipt, run_route, sha, utc)


def omission_trial(packet, retain, period, cap, direction, seconds):
    ordered = retain if direction == "forward" else retain[::-1]
    restricted = tuple(packet[index] for index in ordered) + ((0,),)
    trial = run_route("reverse", restricted, period, cap, len(ordered), [(-1, 0)], seconds)
    outcome = trial["options"][0]
    if outcome["status"] == "feasible":
        mapped = dict(zip(ordered, outcome["origins"]))
        origins = [(mapped[index] - mapped[retain[0]]) % period for index in retain]
        result = replay(packet, retain, period, origins)
        assert max(map(len, result)) <= cap
        outcome = {"status": "feasible", "origins": origins, "counts": list(map(len, result))}
    return {"outcome": outcome, "counts": trial["stats"], "cpu_seconds": trial["cpu_seconds"]}


def replay(packet, retain, period, origins):
    assert len(retain) == len(origins) and origins[0] == 0
    assert all(0 <= origin < period for origin in origins)
    phases = [set() for _ in range(period)]
    for index, origin in zip(retain, origins):
        body = packet[index]
        for phase in range(period):
            phases[phase].update(body[(phase - origin) % period::period])
    return [sorted(phase) for phase in phases]


def certifiable(packet, retain, period, cap, deadline, high=None):
    if high is not None:
        if high["status"] == "absent":
            return {"status": "absent", "basis": "cap 32 absence"}
        if high["status"] == "feasible" and max(high["counts"]) <= cap:
            support = replay(packet, retain, period, high["origins"])
            assert list(map(len, support)) == high["counts"]
            return {"status": "feasible", "basis": "cap 32 witness",
                    "counts": high["counts"], "origins": high["origins"]}
    trials = {}
    for direction in ("forward", "reverse"):
        remaining = min(0.75, deadline - cpu() - 0.02)
        if remaining > 0.001:
            trials[direction] = omission_trial(packet, retain, period, cap, direction, remaining)
    outcomes = [trial["outcome"] for trial in trials.values()]
    witnesses = [row for row in outcomes if row["status"] == "feasible"]
    absences = sum(row["status"] == "absent" for row in outcomes)
    assert not witnesses or not absences
    decision = witnesses[0] if witnesses else {"status": "absent" if absences == 2 else "unknown"}
    return {**decision, "trials": trials}


def qualify():
    cases, feasible = 0, 0
    for number in range(1, 49):
        rng = random.Random(f"W112|omission-tiny|{number}")
        period = 2 if number <= 24 else 3
        cap = rng.randint(1, 3)
        lengths = [rng.randint(3, 6) for _ in range(5)]
        if number % 2:
            packet = [tuple(rng.randrange(5) for _ in range(length)) for length in lengths]
        else:
            origins = (0, *(rng.randrange(period) for _ in lengths[1:]))
            charts = [rng.sample(range(5), cap) for _ in range(period)]
            packet = [tuple(charts[(t + origin) % period][rng.randrange(cap)] for t in range(length))
                      for length, origin in zip(lengths, origins)]
        for size in (3, 4):
            for retain in combinations(range(len(packet)), size):
                restricted = [packet[index] for index in retain]
                actual = brute_maxima(restricted, period, -1, 0)
                expected = "feasible" if actual <= cap else "absent"
                for direction in ("forward", "reverse"):
                    outcome = omission_trial(packet, retain, period, cap, direction, 0.75)["outcome"]
                    assert outcome["status"] == expected
                    if outcome["status"] == "feasible":
                        assert actual <= max(outcome["counts"]) <= cap
                cases += 1
                feasible += expected == "feasible"
    return {"packets": 48, "subset_cells": cases, "feasible_cells": feasible}


def eight_certificates(packet, primary):
    verified = []
    for row in primary["cells"]:
        period, affected = row["period"], row["body"]
        never_self_exceeds = [
            max(map(len, literal((body,), period, (0,), 0, (0, 0)))) <= 32 for body in packet
        ]
        assert all(never_self_exceeds)
        for seam in row["seams"]:
            alone = literal((packet[affected],), period, (0,), 0, (seam, -1))
            assert max(map(len, alone)) <= 32
        assert all(trial["status"] == "absent" for trial in row["at_32"])
        for trial in row["routes_32"].values():
            assert trial["stats"]["nodes"] > 0 and trial["stats"]["leaves"] == 0
            assert all(option["status"] == "absent" for option in trial["options"])
        verified.append({"period": period, "omitted": affected, "cap_32": "absent",
                         "cap_30": "absent", "basis": "two exhausted zero-leaf searches"})
    assert len(verified) == 18
    return verified


def main():
    start = utc(), time.perf_counter(), cpu()
    tiny = qualify()
    eye_path = OUT / "eyes.json"
    primary = json.loads(eye_path.read_text())
    eye_started = cpu()
    deadline = eye_started + 160
    packet, _, eye_pins = load_eyes()
    assert primary["pins"] == pins() and primary["input_sha256"] == eye_pins
    eight = eight_certificates(packet, primary)
    rows = []
    previous = {}
    for period in (15, 16):
        for cap in (32, 30):
            for size in (7, 6):
                found = False
                for omitted in combinations(range(len(packet)), len(packet) - size):
                    retain = tuple(index for index in range(len(packet)) if index not in omitted)
                    key = (period, omitted)
                    verdict = certifiable(packet, retain, period, cap, deadline, previous.get(key))
                    if cap == 32:
                        previous[key] = verdict
                    if verdict["status"] == "feasible":
                        verdict["phase_sets"] = replay(packet, retain, period, verdict["origins"])
                        found = True
                    rows.append({"period": period, "cap": cap, "omitted": omitted, "verdict": verdict})
                if found:
                    break
    elapsed = cpu() - eye_started
    assert elapsed < 160.5
    receipt("omissions.json", start, {"tiny": tiny, "eight": eight, "subsets": rows,
                                      "eye_cpu_seconds": elapsed, "input_sha256": eye_pins,
                                      "primary_sha256": sha(eye_path.read_bytes()),
                                      "script_sha256": sha(Path(__file__).read_bytes())})


if __name__ == "__main__":
    main()
