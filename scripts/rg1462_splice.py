"""Check whether the planted suffix can fit a different frozen exterior."""
from dataclasses import replace
from pathlib import Path

from ortools.sat.python import cp_model

from er1459_model import EndpointTail, cp_solver
from rg1462_common import PRIOR
from sc1409_replay_io import read
from to1442_model import Root, weights
from to1442_search import record


def splice(case, seed, planted, message, start, target):
    text = [line.copy() for line in seed["plaintext"]]
    text[message][start:] = planted["plaintext"][message][start:]
    fixed_case = replace(case, crib=text)
    rooter = Root(Path(read(PRIOR / "FREEZE.json")["root"]["path"]))
    root = rooter(fixed_case, target.with_suffix(""), 20)
    if root["status"] == "UNSAT":
        return False
    if root["status"] != "ROOT_COMPLETE":
        return None
    fill = EndpointTail(fixed_case, root, message, start, weights(case, "TAILOPT"))
    cp = cp_solver(35)
    status = cp.solve(fill.model)
    if status in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        record(case, fill.extract(cp))
        return True
    assert status != cp_model.MODEL_INVALID, cp.solution_info()
    return False if status == cp_model.INFEASIBLE else None
