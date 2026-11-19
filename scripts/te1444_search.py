"""Optimize one synthetic puzzle tail and certify each returned key by physical replay."""
from pathlib import Path
import sys

from ortools.sat.python import cp_model

from lr1434_score import Model
from sc1409_replay_io import parse, read, text_hash, write
from te1444_model import cp_solver, make_fill
from te1444_pins import awake, exterior
from to1442_model import ROOT_SECONDS, Root, SOLVER_SEED, weights
from to1442_search import FIRST_SECONDS, LATER_SECONDS, TIME_SLACK, TOP, anchor, record


def solve_span(case, leader, message, start, mode, path, root_library, deadline, pilot):
    began = awake()
    model = Model(case)
    outside = exterior(leader["plaintext"], message, start)
    scores = weights(case, mode)
    summary = dict(message=message+1, start=start, release=len(case.crib[message])-start,
                   outside_SHA256=text_hash(outside), seed_SHA256=text_hash(leader["plaintext"]),
                   start_R2=model.score(leader["plaintext"]), status="ROOT", solves=[],
                   first_legal_seconds=None, candidates=[], active_incumbent=None,
                   best_proven=False, proven_ranks=0, exhausted=False)

    def save():
        write(path, summary | {"seconds": awake() - began})

    save()
    fill, root = make_fill(Root(root_library), case, leader, message, start, scores,
                           path.with_suffix(""), min(ROOT_SECONDS, max(.01, deadline-awake()-TIME_SLACK)))
    summary.update(root_status=root["status"], root_seconds=root["root_seconds"])
    if fill is None:
        assert root["status"] != "UNSAT", "scoped exterior excluded its certified leader"
        summary["status"] = "ROOT_CAPPED"
        save()
        return
    fill.objective()
    hinted = fill.hint(leader)
    size = fill.size()
    summary.update(size=size, status="SOLVING", built_seconds=awake()-began, hinted_variables=hinted)
    save()

    def candidate(cp):
        key = fill.extract(cp)
        cert = record(case, key)
        text = key["plaintext"]
        assert exterior(text, message, start) == outside
        tail = text[message][start:]
        score = fill.score(tail)
        assert abs(score - cp.objective_value) < 1e-6, (score, cp.objective_value)
        return cert | dict(objective=score, R2=model.score(text), tail=tail, seconds=awake()-began)

    class Incumbent(cp_model.CpSolverSolutionCallback):
        def on_solution_callback(self):
            report = candidate(self)
            previous = summary["active_incumbent"]
            if previous is None or previous["objective"] < report["objective"]:
                summary["active_incumbent"] = report
            if summary["first_legal_seconds"] is None:
                summary["first_legal_seconds"] = report["seconds"]
            save()

    for rank in range(1 if pilot else TOP):
        summary["active_incumbent"] = None
        attempts = 1 if pilot else 2
        cert = None
        for attempt in range(attempts):
            remaining = deadline - awake() - TIME_SLACK
            if remaining < .05:
                summary["status"] = "NO_TIME"
                break
            limit = remaining if pilot else min(remaining, FIRST_SECONDS if rank == 0 else LATER_SECONDS)
            cp = cp_solver(limit, seed=SOLVER_SEED + attempt, log=True)
            status = cp.solve(fill.model, Incumbent())
            name = cp.status_name(status)
            summary["solves"].append(dict(status=name, rank=rank+1, attempt=attempt+1, cap=limit,
                                          seconds=cp.wall_time, branches=cp.num_branches,
                                          conflicts=cp.num_conflicts, bound=cp.best_objective_bound))
            assert status != cp_model.MODEL_INVALID, cp.solution_info()
            summary["status"] = name
            save()
            if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
                cert = candidate(cp) | {"solve_status": name}
            if status != cp_model.UNKNOWN:
                break
        if cert is None:
            summary["exhausted"] = summary["status"] == "INFEASIBLE"
            assert rank > 0 or not summary["exhausted"], "leader must be feasible"
            break
        summary["candidates"].append(cert)
        summary["active_incumbent"] = None
        if cert["solve_status"] == "OPTIMAL" and summary["proven_ranks"] == rank:
            summary["proven_ranks"] += 1
            summary["best_proven"] = True
        save()
        if rank == 0:
            fill.model.clear_hints()
        fill.block(cert["tail"])
    else:
        if not pilot:
            summary["status"] = "TOP20"
    save()


if __name__ == "__main__":
    packet, seed, mode, out, library, deadline, message, width, pilot = sys.argv[1:]
    case, leader = parse(packet), read(seed)["witness"]
    record(case, leader)
    message = int(message) - 1
    solve_span(case, leader, message, anchor(case, leader, message, width), mode, Path(out), Path(library),
               float(deadline), pilot == "pilot")
