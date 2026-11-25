"""Failed-row probes for synthetic L1249 puzzles, independent of return tests."""

import sys
from time import process_time

from pysat.solvers import Solver

import ft1578_runtime as runtime
from rs1752_solver import Formula, first_failures


CONFLICTS = 2048
PREFIX_DEPTH = 24


def probe(packet, letter, crib=None, conflicts=CONFLICTS):
    """Prune only on UNSAT under one row assumption, using a shared exact prefix."""
    started = process_time()
    bodies = packet["ciphertext"]
    if crib is None:
        crib = [[None] * len(body) for body in bodies]
    limits = [min(len(body), max(PREFIX_DEPTH, max(
        (i + 1 for i, x in enumerate(known) if x is not None), default=0)))
        for body, known in zip(bodies, crib, strict=True)]
    with Solver(name="cd195") as solver:
        formula = Formula(solver, packet, crib, "bit", lambda: None)
        formula.bind_reset()
        formula.grow(limits)
        bank = formula.selectors[letter]
        rejected, witnessed, unknown = [], [], []
        for index, literal in enumerate(bank):
            baseline = solver.accum_stats()["conflicts"]
            while True:
                used = solver.accum_stats()["conflicts"] - baseline
                if used >= conflicts:
                    unknown.append(index)
                    break
                solver.conf_budget(conflicts - used)
                verdict = solver.solve_limited(assumptions=[literal])
                if verdict is False:
                    rejected.append(index)
                    break
                if verdict is None:
                    unknown.append(index)
                    break
                indices, names = formula.decode_model(solver.get_model())
                assert indices[letter] == index
                rows = [moves[i] for moves, i in zip(formula.banks, indices, strict=True)]
                failures = first_failures(packet, crib, names, rows)
                if not failures:
                    witnessed.append(index)
                    break
                for m, offset in failures.items():
                    assert offset >= limits[m]
                    limits[m] = min(len(bodies[m]), max(limits[m] + 12, offset + 1))
                formula.grow(limits)
        return dict(rejected=rejected, witnessed=witnessed, unknown=unknown, bank_size=len(bank),
                    conflict_budget=conflicts, conflicts=solver.accum_stats()["conflicts"],
                    variables=formula.serial, clauses=formula.tally, encoded_prefixes=limits,
                    cpu_seconds=process_time() - started)


if __name__ == "__main__":
    path, x, destination, *crib_path = sys.argv[1:]
    runtime.write(destination, probe(runtime.read(path), int(x),
                                     runtime.read(crib_path[0]) if crib_path else None))
