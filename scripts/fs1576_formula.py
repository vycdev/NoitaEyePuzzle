"""Use the pinned E+P formula and check any complete practice witness."""
from contextlib import ExitStack
import sys
from unittest.mock import patch

from cg1426_pool import ProjectedModel
from ds1484_packets import replay
from fs1576_runtime import WORK
import kn25_1493_eager as eager
from nm1399_run import physical
from pysat.solvers import Cadical300
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import FixedValues, SEED


def new_solver(compact):
    if compact:
        sys.path.insert(0, str(WORK / "frozen"))
        from ck1571_transport import CheckedCadical
        return CheckedCadical()
    return Cadical300()


def build(solver, case, root, compact=False):
    solver.configure({"seed": SEED})
    with ExitStack() as stack:
        if compact:
            import ck1571_transport
            import dt1568_paths
            import w4r1482_paths
            stack.enter_context(patch.object(eager, "compact_layout", ck1571_transport.compact_layout))
            stack.enter_context(patch.object(w4r1482_paths, "add_prefix_paths", dt1568_paths.add_prefix_paths))
        model = eager.build(solver, case, root, "E+P")
    if compact:
        solver.attach(model)
    solver.set_phases(model.formula.phases)
    return model


def full_key_lits(model, key):
    names = [model.names.forward[i].get(g, FALSE) for i, g in enumerate(key["q"])]
    rows = [move.inverse[i].get((old + 1) % model.n, FALSE)
            for move, row in zip(model.moves, key["T"], strict=True) for i, old in enumerate(row)]
    return [lit for lit in dict.fromkeys(names + rows) if lit != TRUE]


def checked_key(model, solver):
    key, _ = eager.decode(model, ProjectedModel(FixedValues(solver)))
    case = model.case
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    return key


def grade(case, key):
    """Read by independent physical replay in both directions and enforce the crib."""
    text = replay(case.packet(), key)
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    return dict(messages=len(case.ciphertext), characters=len(text), physical_replay=True)
