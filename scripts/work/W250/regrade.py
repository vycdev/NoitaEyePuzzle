"""Reproduce the original calibration and check whether 99 draws changed it."""

import json
import signal
import sys
from fractions import Fraction
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

from work.W056 import screen as w056
from work.W250.exact import fractions, packet_distribution
from work.W250.screen import OUT, disjoint_pairs, dump, maximal_runs, plant, relabel, run_starts, timestamp


class PacketDeadline(RuntimeError):
    pass


def timeout(signum, frame):
    raise PacketDeadline("elapsed cap")


def regrade(bodies, reference, starts, runs, deadline):
    matches = w056.scan(bodies, {3: starts})[0][3]
    score = len(matches)
    disjoint = bool(disjoint_pairs(matches))
    assert score == reference["score"] and bool(reference["disjoint_pairs"]) == disjoint
    result = {"observed": score, "disjoint": disjoint, "sampled_detected": reference["detected"],
              "sampled_tail": reference["tail"]}
    remaining = deadline - perf_counter()
    if remaining <= 0:
        return {**result, "complete": False, "cap": "aggregate elapsed cap"}
    clock = perf_counter()
    run_values = tuple(tuple(body[lo:hi] for lo, hi in spans) for body, spans in zip(bodies, runs))
    try:
        signal.setitimer(signal.ITIMER_REAL, min(12, remaining))
        exact = packet_distribution(run_values)
    except PacketDeadline as exc:
        return {**result, "complete": False, "cap": str(exc)}
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
    result.update(complete=exact["complete"], elapsed_seconds=perf_counter() - clock)
    if not exact["complete"]:
        return {**result, "cap": exact["cap"], "candidate_keys": exact["positive_keys"]}
    histogram = exact["histogram"]
    denominator = exact["labelled_packet_size"]
    tail = Fraction(sum(row["labelled_count"] for row in histogram if row["score"] >= score),
                    denominator)
    nondegenerate = len({row["score"] for row in histogram}) > 1
    assert any(row["score"] == score and row["disjoint"] == disjoint for row in histogram)
    result.update(
        exact_tail=fractions(tail), exact_nondegenerate=nondegenerate,
        exact_detected=(nondegenerate and disjoint and tail <= Fraction(1, 20)),
        projected_states=exact["projected_packet_states"],
        nominal_score_histogram=histogram,
    )
    return result


def summarize(rows, arm):
    complete = [row[arm] for row in rows if row[arm]["complete"]]
    detected = sum(row["exact_detected"] for row in complete)
    unknown_detectors = sum(not row[arm]["complete"] and row[arm]["disjoint"] for row in rows)
    return {
        "complete": len(complete),
        "exact_detections": detected,
        "possible_detection_interval": [detected, detected + unknown_detectors],
        "sampled_to_exact_changes": [row["case"] for row in rows
                                     if row[arm]["complete"] and
                                     row[arm]["exact_detected"] != row[arm]["sampled_detected"]],
        "exact_degenerate": sum(not row["exact_nondegenerate"] for row in complete),
    }


def main():
    signal.signal(signal.SIGALRM, timeout)
    started = timestamp()
    clock = perf_counter()
    deadline = clock + 600
    masks, runs = maximal_runs()
    starts = run_starts(runs)
    original = json.loads((OUT / "controls.json").read_text(encoding="utf-8"))
    rows = []
    for row in original["cases"]:
        case = row["case"]
        bodies, nominations = plant(case, masks, runs)
        assert json.loads(json.dumps(nominations)) == row["nominations"]
        control = relabel(bodies, row["relabels"])
        rows.append({"case": case, "plant": regrade(bodies, row["plant"], starts, runs, deadline),
                     "control": regrade(control, row["control"], starts, runs, deadline)})
    result = {"started_utc": started, "finished_utc": timestamp(), "elapsed_seconds": perf_counter() - clock,
              "cases": rows, "summary": {arm: summarize(rows, arm) for arm in ("plant", "control")}}
    dump("regrade.json", result)
    print(result["summary"])


if __name__ == "__main__":
    main()
