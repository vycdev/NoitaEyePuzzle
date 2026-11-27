"""Measure frozen downstream recovery from a shorter, nonterminal planted prefix."""

import sys

from cd1917_intake import audit, support
import ff1926_run as reader
from ft1578_runtime import pin, read, write
from pf1937_common import begin, checkpoint, folder, initialize
from pf1937_run import inputs, opened, opened_grade, reader_scope, replay_planted_boundaries

DEPTH = 32
CAP = 300


def run(case):
    label = f"POWER_{case}"
    end = begin(label)
    packet = read(inputs(case)[0])
    key = opened(case)
    lengths = [min(DEPTH, len(text)) for text in key["plaintext"]]
    used = {letter for text, length in zip(key["plaintext"], lengths, strict=True)
            for letter in text[:length - 1]}
    fixed = {x: key["T"][x] for x in used}
    fixed.update(dict(packet["moves"]))
    free = sorted(set(range(packet["a"])) - fixed.keys())
    boundaries = replay_planted_boundaries(packet, key, fixed, lengths)
    path = folder(label) / "planted_boundaries.json"
    write(path, boundaries)
    state = reader.modes(packet, fixed)
    with reader_scope():
        front, candidates = reader.native("first", packet, key["q"], state, label, CAP, end)
        finish, witnesses = None, []
        if candidates:
            audit(packet, candidates[0])
            handed = [(0, support(candidates[0]["T"][x])) if mode == -1 else (mode, value)
                      for x, (mode, value) in enumerate(state)]
            finish, witnesses = reader.finish(packet, key["q"], handed, label + "_finish", CAP, end)
    grade, saved = None, None
    if witnesses:
        grade = opened_grade(packet, key, witnesses[0])
        witness = folder("witnesses") / f"{label}.json"
        write(witness, witnesses[0])
        saved = pin(witness)
    checkpoint(label, "READ" if grade and grade["read"] else (finish or front)["status"],
               depth=DEPTH, free_rows=free, grade=grade, witness=saved, boundary=pin(path),
               boundary_ticks=[[x["message"], x["tick"], x["row"]] for x in boundaries],
               frontier={k: front[k] for k in ("status", "solver_cpu_seconds", "move_tests",
                                                "max_bound_rows", "root_choice", "order")},
               finish_cpu_seconds=finish["solver_cpu_seconds"] if finish else 0)


if __name__ == "__main__":
    initialize()
    run(sys.argv[1])
