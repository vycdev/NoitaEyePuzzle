"""Run and independently replay the bounded anonymous witness search."""

import argparse
from resource import RUSAGE_CHILDREN, getrusage
import subprocess
from time import process_time

from model import (ANCHOR, GENERATED, NAMES, PHASES, RESULTS, band, cut_origin, make_tapes,
                   read, replay_witness, split_at, write_json)
from qualify import LABELS
from run import eye_inputs
from sign import sign_cuts


def child_cpu():
    usage = getrusage(RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def score_by_replay(tape, members):
    """Minimum excess of prefix-band ranges, independent of signed-step tracking."""
    best = None
    for cut in (None, *range(1, len(tape))):
        bands = [band(segment, members) for segment in split_at(tape, cut)]
        excess = sum(max(0, high - low - 1) for low, high, _ in bands)
        value = (excess, cut is not None, -1 if cut is None else cut)
        if best is None or value < best:
            best = value
    return best


def run(tapes, restarts, moves, seed, physical=None):
    rows = [f"{len(LABELS)} {len(tapes)} {ANCHOR} {restarts} {moves} {seed}"]
    for options in tapes:
        rows.append(str(len(options)))
        for _, tape in options:
            rows.append(str(len(tape)))
            rows.extend(" ".join(map(str, triple)) for triple in tape)
    began = child_cpu()
    result = subprocess.run([GENERATED / "witness"], input="\n".join(rows) + "\n",
                            capture_output=True, text=True, check=True, timeout=100)
    cpu = child_cpu() - began
    cost, proposals, *members = map(int, result.stdout.split())
    assert ANCHOR in members and len(set(members)) == len(members)
    chart = {g: 0 if g in members else -1 for g in LABELS}
    direct = [[(phase, score_by_replay(tape, members)) for phase, tape in options]
              for options in tapes]
    phases, cuts, defects = [], [], 0
    for options, direct_options in zip(tapes, direct, strict=True):
        candidate = None
        for (phase, tape), (_, score) in zip(options, direct_options, strict=True):
            steps = [sum(g in members for g in triple) - 1 for triple in tape]
            signs = [step for step in steps if abs(step) == 1]
            repeats = sum(a == b for a, b in zip(signs, signs[1:]))
            failed = steps.count(2) + max(0, repeats - 1)
            assert (failed == 0) == (score[0] == 0) == bool(sign_cuts(tape, chart))
            value = (32 * failed + int(repeats > 0), phase, score[2])
            if candidate is None or value < candidate:
                candidate = value
        error, phase, cut = candidate
        defects += error
        phases.append(phase)
        cuts.append(None if cut == -1 else cut)
    assert cost == defects
    response = {"seed": seed, "cost": cost, "defects": cost // 32, "proposals": proposals,
                "members": members, "cpu_seconds": cpu, "direct_band_excess_by_phase": direct}
    if cost < 32:
        witness = {"chart": sorted(chart.items()), "phases": phases, "cuts": cuts}
        traces = replay_witness(tapes, witness, 1, LABELS)
        if physical is not None:
            for panel, trace in zip(physical, traces, strict=True):
                trace["physical_cut"] = cut_origin(panel, trace["phase"], trace["cut"])
        response.update(status="SAT", witness=witness, replay=traces)
    else:
        response["status"] = "UNKNOWN"
    return response


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "mixed", "common"))
    parser.add_argument("--phase", choices=PHASES, type=int)
    args = parser.parse_args()
    began, child_began = process_time(), child_cpu()
    if args.stage == "controls":
        rows = []
        for packet in read(GENERATED / "packets.json"):
            choices = [(phase,) for phase in packet["phases"]]
            for i, (arm, bodies) in enumerate(packet["arms"].items()):
                result = run(make_tapes(bodies, choices), 12, 30_000, 10 * packet["seed"] + i)
                result["arm"] = arm
                rows.append(result)
        name = "witness_controls"
    else:
        options = PHASES if args.stage == "mixed" else (args.phase,)
        _, tapes, physical = eye_inputs([options] * len(NAMES))
        name = "eye_witness_mixed" if args.stage == "mixed" else f"eye_witness_common_{args.phase}"
        rows = [run(tapes, 48, 160_000, 236903 if args.stage == "mixed" else 236900 + args.phase,
                    physical)]
    write_json(RESULTS, f"{name}.json",
               {"rows": rows, "total_cpu": process_time() - began + child_cpu() - child_began})
    print(name, [(r["status"], r["defects"], r["proposals"]) for r in rows], flush=True)


if __name__ == "__main__":
    main()
