"""Endpoint repair with the frozen integer objective and one optional guide."""
from pathlib import Path

from ortools.sat.python import cp_model

from er1459_model import cp_solver, make_fill
from er1459_search import repair as historical_repair
from lr1434_score import Model
from rg1462_common import PRIOR, awake, output
from sc1409_replay_io import parse, read, text_hash, write
from te1444_pins import exterior
from to1442_model import ROOT_SECONDS, Root, weights
from to1442_search import anchor, ranks, record

BASELINE = "baseline"
HINT = "G-HINT"
RESCORE = "G-RESCORE"
POOL_LIMIT = 20


def release(spec):
    case = parse(spec["packet"])
    seed = read(spec["leader"])["witness"] if spec.get("leader") else None
    language = Model(case)
    if seed is None:
        outside = read(spec["exterior"])
        message, start = spec["message"] - 1, spec["start"]
        scope = {"plaintext": [list(line) for line in outside]}
        scope["plaintext"][message].extend([None] * (len(case.crib[message]) - start))
    else:
        record(case, seed)
        message = ranks(language, seed)[0]
        start = anchor(case, seed, message, spec["width"])
        outside = exterior(seed["plaintext"], message, start)
        scope = seed
    return case, language, seed, message, start, outside, scope


def solve(spec, mode, path, deadline):
    began = awake()
    library = Path(read(PRIOR / "FREEZE.json")["root"]["path"])
    if mode == BASELINE and spec.get("leader"):
        historical_repair(Path(spec["packet"]), Path(spec["leader"]), library,
                          path, spec["width"], deadline)
        return

    case, language, seed, message, start, outside, scope = release(spec)
    summary = dict(message=message+1, start=start, release=len(case.crib[message])-start,
                   status="ROOT", width=spec["width"], mode=mode, language=language.language,
                   candidates=[], first_legal_seconds=None, first_changed_seconds=None,
                   leader=text_hash(seed["plaintext"]) if seed else None, exterior=text_hash(outside),
                   leader_R2=language.score(seed["plaintext"]) if seed else None, solves=[])
    seen = set()

    def save():
        write(path, summary | {"seconds": awake() - began})

    save()
    fill, root = make_fill(Root(library), case, scope, message, start, weights(case, "TAILOPT"),
                           path.with_suffix(""), min(ROOT_SECONDS, max(.01, deadline-awake()-3)))
    summary.update(root_status=root["status"], root_seconds=root["root_seconds"])
    if fill is None:
        assert root["status"] != "UNSAT", "Known exterior must admit a legal filling"
        summary["status"] = "ROOT_CAPPED"
        save()
        return

    if mode == HINT:
        from rg1462_guide import guide
        seed, branching, summary["guide"] = guide(fill, case, language, outside, seed, deadline)
    else:
        branching = False
    fill.objective()
    hints = fill.hint(seed) if seed else 0
    summary.update(size=fill.size(), hinted_variables=hints, built_seconds=awake()-began, status="SOLVING")
    # Preference channels are derived and need no guide-specific constraint on the text.
    if branching:
        from rg1462_guide import branching_strategy
        summary["branching_positions"] = branching_strategy(fill, branching)
    save()

    def certify(cp):
        key = fill.extract(cp)
        text = key["plaintext"]
        assert exterior(text, message, start) == outside
        exact = fill.score(text[message][start:])
        assert abs(exact - cp.objective_value) < 1e-6
        return record(case, key) | dict(objective=exact, R2=language.score(text),
                                       seconds=awake()-began)

    def retain(candidate):
        digest = candidate["text_sha256"]
        if digest not in seen and (mode != RESCORE or len(seen) < POOL_LIMIT):
            seen.add(digest)
            summary["candidates"].append(candidate)
        if summary["first_legal_seconds"] is None:
            summary["first_legal_seconds"] = candidate["seconds"]
        if (summary["leader"] is not None and digest != summary["leader"] and
                summary["first_changed_seconds"] is None):
            summary["first_changed_seconds"] = candidate["seconds"]
        save()

    class Incumbent(cp_model.CpSolverSolutionCallback):
        def on_solution_callback(self):
            retain(certify(self))
            if mode == RESCORE and len(seen) >= POOL_LIMIT:
                self.stop_search()

    end = deadline - 4
    began_search = awake()
    blocked = set()

    fractions = (.5, .75, 1) if mode == RESCORE else (1,)
    for fraction in fractions:
        cap = began_search + fraction * (end - began_search) - awake()
        if cap <= .05:
            continue
        cp = cp_solver(cap, log=True)
        if branching:
            cp.parameters.search_branching = cp_model.PARTIAL_FIXED_SEARCH
        status = cp.solve(fill.model, Incumbent())
        assert status != cp_model.MODEL_INVALID, cp.solution_info()
        if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            retain(certify(cp))
        if not summary["solves"]:
            assert status != cp_model.INFEASIBLE, "The initial repair has a feasible filling"
        summary["solves"].append(dict(status=cp.status_name(status), bound=cp.best_objective_bound,
            branches=cp.num_branches, conflicts=cp.num_conflicts, seconds=cp.wall_time))
        summary["status"] = summary["solves"][0]["status"]
        summary["best_bound"] = summary["solves"][0]["bound"]
        summary["branches"] = sum(row["branches"] for row in summary["solves"])
        summary["solver_seconds"] = sum(row["seconds"] for row in summary["solves"])
        save()
        if status == cp_model.INFEASIBLE or len(seen) >= POOL_LIMIT:
            break
        if mode == RESCORE:
            for row in summary["candidates"]:
                if row["text_sha256"] not in blocked:
                    fill.block(row["witness"]["plaintext"][message][start:])
                    blocked.add(row["text_sha256"])
            if blocked:
                fill.model.clear_hints()
    candidates = summary["candidates"]
    metric = "R2" if mode == RESCORE else "objective"
    best = max(candidates, key=lambda row: row[metric], default=None)
    summary["selection"] = dict(metric=metric, text_sha256=best["text_sha256"] if best else None)
    save()


def entry(name, mode, spec_file, deadline):
    solve(read(spec_file), mode, output(name), deadline)
