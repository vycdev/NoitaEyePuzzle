"""Opened membership checks for the pinned Noita distance formula."""
from pathlib import Path
import sys

from pysat.solvers import Cadical300

from cl1466_engine import load_case
from cg1426_pool import ProjectedModel
from epf1495_checks import assumptions
from pf1474_engine import add_distance, build, distance, hidden_positions, witness
from sc1409_replay_io import read, write
from sc1409_sat import FixedValues, SEED


def membership(packet, root, key_path, output, reference_path=None):
    case = load_case(packet)
    key = read(key_path)
    reference = read(reference_path) if reference_path else None
    delta = None
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        encoded = build(solver, case, read(root))
        if reference is not None:
            delta = distance(hidden_positions(case), reference, key["plaintext"])
            assert delta > 20
            add_distance(encoded, reference, 20)
        units = assumptions(encoded, key, False)
        for unit in units:
            solver.add_clause([unit])
        assert solver.solve(), "Verified legal key was excluded"
        found = witness(encoded, ProjectedModel(FixedValues(solver)))
        assert found == {field: key[field] for field in ("q", "T", "plaintext")}
        write(output, dict(status="SAT", distance=delta, unit_clauses=len(units),
                           counts=encoded.formula.counts(), exact_messages=len(case.crib)))


if __name__ == "__main__":
    membership(*(Path(x) for x in sys.argv[1:]))
