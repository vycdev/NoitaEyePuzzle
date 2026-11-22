"""Add read-only CaDiCaL live clause counts to a Finnish prefix receipt."""

from pathlib import Path
import sys

from cf1583_worker import CheckedCadical, main
from cg1426_pool import NativeCounts
from sc1409_sat import FixedValues

accum_stats = CheckedCadical.accum_stats


def observed_stats(solver):
    if not hasattr(solver, "clause_meter"):
        solver.clause_meter = NativeCounts(FixedValues(solver))
    return accum_stats(solver) | {"live_clauses": solver.clause_meter.counts()}


if __name__ == "__main__":
    mode, packet, output, deadline, prior = sys.argv[1:]
    assert mode == "prefix" and prior == "-"
    CheckedCadical.accum_stats = observed_stats
    main(mode, Path(packet), Path(output), float(deadline), None)
