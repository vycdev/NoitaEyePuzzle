"""Compare compact tails with brute force, the clause model and frozen witnesses."""
from pathlib import Path
from random import Random
import resource
import sys

from ortools.sat.python import cp_model
from pysat.solvers import Cadical300

from bt1440_checks import toy_case
from sc1409_replay_io import parse, read, write
from te1444_model import cp_solver, fixed, make_fill
from te1444_pins import CHECK, OLD, OUT, best, item, score_tail, exterior
from to1442_model import ROOT_SECONDS, Root, solver as clause_solver, weights
from to1442_search import anchor, make_fill as clause_fill, record

SEED = 144204
TOYS = 48


def check_optimum(fill, solver, case, message, start, scores, expected, optimum):
    fill.objective()
    cp = solver(15)
    assert cp.solve(fill.model) == cp_model.OPTIMAL, cp.response_stats()
    key = fill.extract(cp)
    record(case, key)
    assert tuple(key["plaintext"][message][start:]) in expected
    replayed = score_tail(scores, key["plaintext"][message], start)
    assert abs(cp.objective_value - replayed) < 1e-6 and replayed == optimum, (
        cp.objective_value, replayed, optimum
    )


def clause_projection(fill, case, message, start):
    """Enumerate the unchanged 1442 clauses incrementally, blocking texts."""
    def cnf(literals):
        return [lit + 1 if lit >= 0 else lit for lit in literals]

    found = set()
    clauses = (cnf(c.bool_or.literals) for c in fill.model.proto.constraints)
    with Cadical300(bootstrap_with=clauses) as sat:
        while sat.solve():
            chosen = set(sat.get_model())
            encoding = fill.encoding
            key, _ = encoding.candidate(chosen)
            key["plaintext"] = [[next(x for x, lit in encoding.letters[edge].items() if lit in chosen)
                                 for edge in path[1:]] for path in encoding.paths]
            record(case, key)
            tail = tuple(key["plaintext"][message][start:])
            assert tail not in found
            found.add(tail)
            sat.add_clause([-choices[x] for choices, x in zip(fill.groups, tail, strict=True)])
    return found


def compact_projection(fill, case, expected_keys):
    """Prove membership of every brute witness, then prove the complement empty."""
    cp = cp_solver(5)
    cp.parameters.fix_variables_to_their_hinted_value = True
    for key in expected_keys.values():
        fill.hint(key)
        assert cp.solve(fill.model) == cp_model.OPTIMAL, cp.response_stats()
        assert fill.extract(cp) == key
        record(case, key)
    fill.model.clear_hints()
    bare = fill.model
    fill.model = bare.clone()
    columns = [i for i, x in enumerate(fill.groups) if not fixed(x)]
    if columns:
        fill.model.add_forbidden_assignments([fill.groups[i] for i in columns],
                                            sorted({tuple(tail[i] for i in columns)
                                                    for tail in expected_keys}))
    else:
        fill.model.add(False)
    cp = cp_solver(15)
    assert cp.solve(fill.model) == cp_model.INFEASIBLE, cp.response_stats()
    fill.model = bare


def toys(path, rooter):
    protocol = read(OLD / "FREEZE.json")
    packet, _ = item("EN_a", protocol)
    reference = parse(packet)
    rng = Random(SEED)
    rows, wrong = [], None
    for trial in range(TOYS):
        case, planted, brute, wrong_rows = toy_case(reference, rng, trial)
        message = rng.randrange(len(case.crib))
        line = planted["plaintext"][message]
        start = rng.randrange(1, len(line)) if len(case.crib) > 1 else 1
        mode = "SHUFFLED" if trial % 6 == 0 else "TAILOPT"
        scores = weights(case, mode)
        outside = exterior(planted["plaintext"], message, start)
        expected_keys = {full[message][start:]: key for full, key in brute.items()
                         if exterior(list(map(list, full)), message, start) == outside}
        expected = set(expected_keys)
        optimum = max(score_tail(scores, [*line[:start], *tail], start) for tail in expected)
        stem = path.with_name(f"toy_{trial:03}")
        compact, _ = make_fill(rooter, case, planted, message, start, scores, stem, ROOT_SECONDS)
        clause, _ = clause_fill(rooter, case, planted, message, start, scores, stem)
        assert compact is not None and clause is not None
        compact_projection(compact, case, expected_keys)
        assert clause_projection(clause, case, message, start) == expected, trial
        check_optimum(compact, cp_solver, case, message, start, scores, expected, optimum)
        check_optimum(clause, clause_solver, case, message, start, scores, expected, optimum)
        rows.append(dict(trial=trial, mode=mode, message=message+1, start=start,
                         feasible_tails=len(expected), optimum=optimum))
        print(f"toy {trial}: {len(expected)} legal tails, both optima {optimum}", flush=True)
        if wrong is None and wrong_rows:
            row = wrong_rows[0]
            compact.force_row(1, row)
            clause.force_row(clause.encoding.moves[1], row)
            assert cp_solver(15).solve(compact.model) == cp_model.INFEASIBLE
            assert clause_solver(15).solve(clause.model) == cp_model.INFEASIBLE
            wrong = dict(trial=trial, letter=1, row=row, status="INFEASIBLE in both encodings")
    assert wrong is not None and max(row["feasible_tails"] for row in rows) > 1
    write(path, dict(status="PASS", seed=SEED, trials=rows, wrong_legal_row=wrong))


def member(case, fill, answer):
    record(case, answer)
    hinted = fill.hint(answer)
    cp = cp_solver(45)
    cp.parameters.fix_variables_to_their_hinted_value = True
    status = cp.solve(fill.model)
    assert status == cp_model.OPTIMAL, cp.response_stats()
    assert fill.extract(cp) == answer
    value = score_tail(fill.bigrams, answer["plaintext"][fill.message], fill.start)
    assert abs(cp.objective_value - value) < 1e-6
    return dict(status=cp.status_name(status), objective=value, fixed_variables=hinted, seconds=cp.wall_time)


def build_and_plant(path, rooter, packet, seed, width, answer_file):
    case, leader = parse(packet), read(seed)["witness"]
    answer = read(answer_file)
    start = anchor(case, leader, 7, width)
    scores = weights(case, "TAILOPT")
    fill, root = make_fill(rooter, case, leader, 7, start, scores, path.with_suffix(""), ROOT_SECONDS)
    assert fill is not None
    fill.objective()
    size = fill.size()
    binary = path.with_suffix(".pb")
    assert fill.model.export_to_file(str(binary))
    size["proto_bytes"] = binary.stat().st_size
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    compatible = exterior(leader["plaintext"], 7, start) == exterior(answer["plaintext"], 7, start)
    if compatible:
        result = member(case, fill, answer)
    else:
        # Fix the planted whole text, including its earlier disagreement with
        # the scoped prefix. The model keeps the exterior as constants.
        for crib, text in zip(fill.case.crib, answer["plaintext"], strict=True):
            for x, y in zip(crib, text, strict=True):
                if x is not None:
                    fill.model.add(x == y)
        cp = cp_solver(45)
        status = cp.solve(fill.model)
        assert status == cp_model.INFEASIBLE, cp.response_stats()
        result = dict(status=cp.status_name(status), objective=None, seconds=cp.wall_time)
    write(path, dict(status="PASS", width=width, start=start, size=size, build_peak_bytes=peak,
                     root_seconds=root["root_seconds"], compatible=compatible, membership=result))


def saved_returns(path, rooter):
    protocol = read(OLD / "FREEZE.json")
    case = parse(item("cr_fi0", protocol)[0])
    groups = read(CHECK(read(OUT / "STAGE0.json")["fi0_members"]))
    checked = []
    for group in groups:
        start, mode, message = (group[key] for key in ("start", "mode", "message"))
        stem = path.with_name("verify_" + group["name"])
        fill, _ = make_fill(rooter, case, group["leader"], message, start, weights(case, mode), stem,
                            ROOT_SECONDS)
        assert fill is not None
        fill.objective()
        results = []
        for cert in group["candidates"]:
            result = member(case, fill, cert["witness"])
            assert result["objective"] == cert["objective"]
            results.append(result)
        checked.append(dict(name=group["name"], feasible=len(results),
                            best=max(r["objective"] for r in results), proofs=results))
    write(path, dict(status="PASS", groups=checked, feasible=sum(c["feasible"] for c in checked)))


if __name__ == "__main__":
    mode, out, library, *args = sys.argv[1:]
    output = Path(out)
    root = Root(Path(library))
    if mode == "toys":
        toys(output, root)
    elif mode == "saved":
        saved_returns(output, root)
    else:
        build_and_plant(output, root, *args)
