"""Optimize the frozen bigram objective on a synthetic puzzle release."""
from pathlib import Path
import sys

from ortools.sat.python import cp_model

from er1459_model import cp_solver, make_fill
from er1459_watch import awake
from lr1434_score import Model
from sc1409_replay_io import parse, read, text_hash, write
from te1444_pins import exterior
from to1442_model import ROOT_SECONDS, Root, weights
from to1442_search import anchor, ranks, record


def repair(packet, leader_path, library, result, width, deadline):
    began = awake()
    case, leader = parse(packet), read(leader_path)["witness"]
    record(case, leader)
    language = Model(case)
    message = ranks(language, leader)[0]
    start = anchor(case, leader, message, width)
    outside = exterior(leader["plaintext"], message, start)
    summary = dict(message=message+1, start=start, release=len(case.crib[message])-start,
                   status="ROOT", width=width, candidates=[], first_legal_seconds=None,
                   first_changed_seconds=None, leader=text_hash(leader["plaintext"]),
                   exterior=text_hash(outside), leader_R2=language.score(leader["plaintext"]))

    def save():
        write(result, summary | {"seconds": awake() - began})

    save()
    fill, root = make_fill(Root(library), case, leader, message, start, weights(case, "TAILOPT"),
                           result.with_suffix(""), min(ROOT_SECONDS, max(.01, deadline-awake()-3)))
    summary.update(root_status=root["status"], root_seconds=root["root_seconds"])
    if fill is None:
        assert root["status"] != "UNSAT", "Root rejected the physically replayed leader"
        summary["status"] = "ROOT_CAPPED"
        save()
        return
    fill.objective()
    summary.update(size=fill.size(), hinted_variables=fill.hint(leader),
                   built_seconds=awake()-began, status="SOLVING")
    save()

    def certify(solver):
        key = fill.extract(solver)
        assert exterior(key["plaintext"], message, start) == outside
        candidate = record(case, key)
        exact_score = fill.score(key["plaintext"][message][start:])
        assert abs(exact_score - solver.objective_value) < 1e-6
        return candidate | dict(objective=exact_score, R2=language.score(key["plaintext"]),
                                seconds=awake()-began)

    def retain(candidate):
        if not any(row["text_sha256"] == candidate["text_sha256"] for row in summary["candidates"]):
            summary["candidates"].append(candidate)
        if summary["first_legal_seconds"] is None:
            summary["first_legal_seconds"] = candidate["seconds"]
        if candidate["text_sha256"] != summary["leader"] and summary["first_changed_seconds"] is None:
            summary["first_changed_seconds"] = candidate["seconds"]
        save()

    class Incumbent(cp_model.CpSolverSolutionCallback):
        def on_solution_callback(self):
            retain(certify(self))

    cp = cp_solver(deadline-awake()-4, log=True)
    status = cp.solve(fill.model, Incumbent())
    assert status not in (cp_model.INFEASIBLE, cp_model.MODEL_INVALID), cp.solution_info()
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        retain(certify(cp))
    summary.update(status=cp.status_name(status), best_bound=cp.best_objective_bound,
                   branches=cp.num_branches, conflicts=cp.num_conflicts, solver_seconds=cp.wall_time)
    save()


if __name__ == "__main__":
    packet, leader, library, out, width, deadline = sys.argv[1:]
    repair(Path(packet), Path(leader), Path(library), Path(out), width, float(deadline))
