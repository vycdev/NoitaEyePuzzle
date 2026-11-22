"""Stage-zero formula and model replay with a generator-side planted witness."""
from pathlib import Path
import sys

from cg1426_pool import ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import load_case
from fm1577_common import awake, read, replay, write
from fm1577_encoding import assumptions, build, witness
from fm1577_worker import limit_reads
from sc1409_sat import FixedValues, SEED
from wl1585_runtime import setup


if __name__ == "__main__":
    setup()
    packet, key, out = map(Path, sys.argv[1:4])
    start = float(sys.argv[4])
    # This preflight validates an already constructed practice key.
    limit_reads([packet, key, out, out.with_suffix(".json.tmp")])
    supplied = read(key)
    with CheckedCadical() as solver:
        solver.configure({"seed": SEED})
        pool = build(solver, load_case(packet), "W4")
        initial = pool.formula.counts()
        assert initial["clauses"] == 7_981_906, initial
        assert solver.propagate() == (True, [])
        built = awake() - start
        selected = assumptions(pool, supplied["q"], supplied["T"])
        assert -1 not in selected and solver.solve(assumptions=selected)
        key, _ = witness(pool, ProjectedModel(FixedValues(solver)))
        assert all(supplied[field] == key[field] for field in ("q", "T", "plaintext"))
        assert replay(read(packet), key, "W4") == 9
        write(out, dict(status="PASS", initial_cnf=initial, replayed_messages=9,
                        assumptions=len(selected), build_seconds=built,
                        sat=solver.accum_stats(), topology=dict(pool.topology)))
