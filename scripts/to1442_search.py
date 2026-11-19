"""Run timed CP-SAT suffix searches with independent nine-message replay."""
from pathlib import Path
import sys

from ortools.sat.python import cp_model

from cn1420_stages import validate_witness
from lr1434_score import Model
from sc1409_replay_io import parse, read, text_hash, write
from to1442_model import FillModel, ROOT_SECONDS, Root, SOLVER_SEED, scoped, solver, weights
from to1442_pins import WORK, awake
from ts1437_search import hidden_start

LIBRARY = WORK / "stock" / "to1442_root.dylib"
SPAN_SECONDS = 300
CASE_SECONDS = 1800
FIRST_SECONDS = 140
LATER_SECONDS = 45
TIME_SLACK = 1.5
WIDTHS = (16, 32)
MESSAGES = 3
TOP = 20


def record(case, key):
    cert = dict(witness=key, text_sha256=text_hash(key["plaintext"]))
    validate_witness(case, cert)
    return cert


def anchor(case, witness, message, width):
    hidden = hidden_start(case.crib[message])
    return hidden if width == "whole" else max(hidden, len(witness["plaintext"][message]) - int(width))


def make_fill(rooter, case, leader, message, start, scores, stem, seconds=ROOT_SECONDS):
    fixed = scoped(case, leader, message, start)
    root = rooter(fixed, stem, seconds)
    if root["status"] != "ROOT_COMPLETE":
        return None, root
    return FillModel(fixed, root, message, start, scores), root


def solve_span(case, leader, message, start, scores, output, end):
    started = awake()
    end = min(end, started + SPAN_SECONDS)
    language = Model(case)
    stats = dict(message=message+1, start=start, release=len(case.crib[message])-start,
                 outside_SHA256=text_hash([line if i != message else line[:start]
                                           for i, line in enumerate(leader["plaintext"])]),
                 status="ROOT", start_R2=language.score(leader["plaintext"]), solves=[],
                 seed_SHA256=text_hash(leader["plaintext"]),
                 first_legal_seconds=None, candidates=[], active_incumbent=None,
                 best_proven=False, proven_ranks=0, exhausted=False)

    def save():
        write(output, stats | {"seconds": awake() - started})

    save()
    stem = output.with_suffix("")
    fill, root = make_fill(Root(LIBRARY), case, leader, message, start, scores, stem,
                           seconds=min(ROOT_SECONDS, max(.01, end - awake() - TIME_SLACK)))
    stats["root_status"] = root["status"]
    stats["root_seconds"] = root["root_seconds"]
    if fill is None:
        assert root["status"] != "UNSAT", "scoped exterior excludes the legal leader"
        stats["status"] = "ROOT_CAPPED"
        save()
        return read(output)
    stats["size"] = fill.size()
    fill.objective()
    stats["size"]["total_variables"] = len(fill.model.proto.variables)
    stats["size"]["total_constraints"] = len(fill.model.proto.constraints)
    assert (stats["size"]["total_variables"] - stats["size"]["cnf_variables"]
            == stats["size"]["bigram_auxiliaries"])
    stats["status"] = "SOLVING"
    stats["built_seconds"] = awake() - started
    save()

    def candidate(cp):
        key = fill.extract(cp)
        cert = record(case, key)
        text = key["plaintext"]
        exterior = [line if i != message else line[:start] for i, line in enumerate(text)]
        assert text_hash(exterior) == stats["outside_SHA256"]
        tail = text[message][start:]
        score = fill.score(tail)
        assert abs(score - cp.objective_value) < 1e-6, (score, cp.objective_value)
        return cert | dict(objective=score, R2=language.score(text), tail=tail,
                           seconds=awake()-started)

    class Incumbent(cp_model.CpSolverSolutionCallback):
        def on_solution_callback(self):
            stats["active_incumbent"] = candidate(self)
            if stats["first_legal_seconds"] is None:
                stats["first_legal_seconds"] = stats["active_incumbent"]["seconds"]
            save()

    def run_rank(attempt):
        rank = len(stats["candidates"])
        limit = FIRST_SECONDS if rank == 0 else LATER_SECONDS
        remaining = end - awake() - TIME_SLACK
        if remaining < .05:
            return "NO_TIME", None
        cp = solver(min(limit, remaining), seed=SOLVER_SEED+attempt, log=True)
        callback = Incumbent()
        status = cp.solve(fill.model, callback)
        name = cp.status_name(status)
        stats["solves"].append(dict(status=name, rank=rank+1, attempt=attempt+1,
                                   cap=min(limit, remaining), seconds=cp.wall_time,
                                   branches=cp.num_branches, conflicts=cp.num_conflicts,
                                   deterministic_seconds=cp.response_proto.deterministic_time,
                                   bound=cp.best_objective_bound))
        assert name != "MODEL_INVALID", cp.solution_info()
        if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            return name, candidate(cp)
        return name, None

    previous_unknown = False
    while len(stats["candidates"]) < TOP:
        name, cert = run_rank(int(previous_unknown))
        if name == "UNKNOWN" and not previous_unknown:
            previous_unknown = True
            save()
            continue
        if cert is None:
            stats["status"] = name
            stats["exhausted"] = name == "INFEASIBLE"
            assert stats["candidates"] or not stats["exhausted"], "the scoped leader is legal"
            break
        previous_unknown = False
        cert["solve_status"] = name
        stats["candidates"].append(cert)
        stats["active_incumbent"] = None
        if name == "OPTIMAL" and stats["proven_ranks"] == len(stats["candidates"]) - 1:
            stats["proven_ranks"] += 1
            stats["best_proven"] = True
        fill.block(cert["tail"])
        save()
    else:
        stats["status"] = "TOP20"
    save()
    return read(output)


def collect_span(output, seconds_limit, watchdog=None):
    run = read(output)
    active = run.pop("active_incumbent")
    if active is not None:
        run["candidates"].append(active | {"solve_status": "WATCHDOG_INCUMBENT"})
    if watchdog:
        run["status"] = f"WATCHDOG_{watchdog.upper()}"
    unique = {cert["text_sha256"] for cert in run["candidates"]}
    assert len(unique) == len(run["candidates"])
    assert run["seconds"] <= seconds_limit + .5
    return run


def ranks(model, key):
    means = []
    for m, (line, hidden) in enumerate(zip(key["plaintext"], model.hidden, strict=True)):
        if hidden:
            values = model.terms(line, 5)
            means.append((sum(values[i] for i in hidden) / len(hidden), m))
    return [m for _, m in sorted(means)[:MESSAGES]]


if __name__ == "__main__":
    packet, seed, mode, out, deadline, message, width = sys.argv[1:]
    case, base = parse(packet), read(seed)["witness"]
    record(case, base)
    path = Path(out)
    message = int(message)-1
    solve_span(case, base, message, anchor(case, base, message, width),
               weights(case, mode), path, float(deadline))
