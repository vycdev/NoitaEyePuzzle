"""Count and load the eager W4 formula on a whole-text practice packet."""
from contextlib import nullcontext
import ctypes
import os
from pathlib import Path
import sys
from unittest.mock import patch

from cg1426_pool import MeteredFormula, NativeCounts, ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import load_case
from dt1568_paths import add_prefix_paths as wide_paths
import fm1577_encoding as eager
from fm1577_common import awake, read, replay, write
from fm1577_worker import limit_reads
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import CountOnly, FixedValues, SEED
from ws1584_runtime import resident


def mask_adapter(n, force_wide=False):
    # Use the existing L1249 wide-mask implementation for the same redundant
    # path constraints. All eager W4 transport and key clauses are unchanged.
    if n <= 64 and not force_wide:
        return nullcontext()
    return patch.object(eager, "add_prefix_paths", wide_paths)


def count(case, output, started, force_wide=False):
    root = eager.opening_root(case, "W4")
    with mask_adapter(case.n, force_wide):
        pool = eager.MovePool(MeteredFormula(CountOnly()), case, root, "W4")
    write(output, dict(status="COUNTED", initial_cnf=pool.formula.counts(),
                       families=pool.formula.family_counts(), topology=dict(pool.topology),
                       wide_masks=force_wide or case.n > 64, build_seconds=awake() - started))


def keyed(case, packet, key_path, output, started):
    answer = read(key_path)
    supplied = read(packet)
    assert replay(supplied, answer, "W4") == 9
    with CheckedCadical() as solver:
        solver.configure({"seed": SEED})
        with mask_adapter(case.n):
            pool = eager.build(solver, case, "W4")
        loaded_rss = resident(os.getpid())
        load_seconds = awake() - started
        assert pool.names is not None
        formula = pool.formula
        raw = dict(status="LOADED", initial_cnf=formula.counts(),
                   families=formula.family_counts(), topology=dict(pool.topology),
                   load_rss_bytes=loaded_rss, load_seconds=load_seconds, wide_masks=case.n > 64)
        fixed = FixedValues(solver)
        raw["native_clauses_at_load"] = NativeCounts(fixed).counts()
        write(output, raw)
        units = eager.assumptions(pool, answer["q"], answer["T"])
        assert FALSE not in units
        assumptions = sorted(set(units) - {TRUE})
        solver.set_phases(formula.phases)
        assert solver.solve(assumptions=assumptions)
        witness, _ = eager.witness(pool, ProjectedModel(fixed))
        assert replay(supplied, witness, "W4") == 9
        assert {field: answer[field] for field in witness} == witness
        write(output, dict(raw, status="SAT", assumptions=len(assumptions), replay_messages=9,
                           assumption_sat_seconds=awake() - started - load_seconds,
                           certificate=witness))


def main(mode, packet, output, started, key_path):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    limit_reads([packet, key_path, output, output.with_suffix(output.suffix + ".tmp")])
    case = load_case(packet)
    if mode in {"count", "count-wide"}:
        count(case, output, started, force_wide=mode == "count-wide")
    elif mode == "keyed":
        keyed(case, packet, key_path, output, started)
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    mode, packet, output, start, key = sys.argv[1:]
    main(mode, Path(packet), Path(output), float(start), None if key == "-" else Path(key))
