"""Run the registered common- and independent-phase Eye projection."""

import argparse
from time import process_time

from model import (NAMES, PHASES, RESULTS, ROOT, assemble, certify, make_tapes, physical_tapes,
                   read, write_json)
from qualify import LABELS


def eye_inputs(choices):
    messages = read(ROOT / "data/derived/messages.json")["messages"]
    bodies = [messages[name]["values"][1:] for name in NAMES]
    if sum(map(len, bodies)) != 1027 or set().union(*map(set, bodies)) != set(LABELS):
        raise ValueError("unexpected body framing or alphabet")
    tapes = make_tapes(bodies, choices)
    physical_bodies, reconstructed, physical = physical_tapes(choices)
    if bodies != physical_bodies or tapes != reconstructed:
        raise ValueError("physical triplet reconstruction disagrees")
    return tapes, reconstructed, physical


def query(name, choices, solve_cap, replay_cap, classes=1, min_side=1, builder=assemble):
    tapes, reconstructed, physical = eye_inputs(choices)
    formula = builder(tapes, LABELS, classes, min_side=min_side)
    print(name, formula.size, len(formula.clauses), "running", flush=True)
    row = certify(name, formula, reconstructed, physical, solve_cap, replay_cap, min_side,
                  builder=builder)
    row["triplet_counts"] = [[len(tape) for _, tape in options] for options in tapes]
    row["physical_trigrams_verified"] = sum(map(len, physical))
    write_json(RESULTS, f"{name}.json", row)
    print(name, row["status"], "CPU", round(row["total_cpu"], 3),
          "solve", round(row["solve_cpu"], 3), flush=True)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("common", "mixed"))
    args = parser.parse_args()
    began = process_time()
    if args.stage == "common":
        for phase in PHASES:
            query(f"eye_common_{phase}", [(phase,)] * len(NAMES), 120, 100)
    else:
        query("eye_mixed", [PHASES] * len(NAMES), 420, 280)
    print("Stage CPU", process_time() - began, flush=True)


if __name__ == "__main__":
    main()
