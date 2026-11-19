"""Check CP-SAT tail projection and the frozen synthetic membership witnesses."""
from pathlib import Path
from random import Random
import sys
from dataclasses import replace

from ortools.sat.python import cp_model

from bt1440_checks import toy_case
from sc1409_replay_io import parse, read, write
from to1442_model import FillModel, Root, scoped, solver, weights
from to1442_search import LIBRARY, anchor, make_fill, record
from ts1437_search import hidden_start

TOYS = 48
TOY_SEED = 144204


def toys(case, output):
    rng = Random(TOY_SEED)
    rooter = Root(LIBRARY)
    control = None
    checks = []
    for trial in range(TOYS):
        small, planted, brute, wrong_rows = toy_case(case, rng, trial)
        m = rng.randrange(len(small.crib))
        line = planted["plaintext"][m]
        start = rng.randrange(1, len(line)) if len(small.crib) > 1 else 1
        mode = "SHUFFLED" if trial % 6 == 0 else "TAILOPT"
        scores = weights(small, mode)
        expected = {text[m][start:] for text in brute
                    if list(text[m][:start]) == line[:start]
                    and all(list(text[j]) == other for j, other in enumerate(planted["plaintext"]) if j != m)}
        best = max(sum(scores[x][y] for x, y in zip((line[start-1], *tail[:-1]), tail, strict=True))
                   for tail in expected)
        stem = output.with_name(f"toy_{trial:03}")
        fill, _ = make_fill(rooter, small, planted, m, start, scores, stem)
        assert fill is not None
        found = set()

        class AllTails(cp_model.CpSolverSolutionCallback):
            tail = None

            def on_solution_callback(self):
                self.tail = tuple(next(x for x, lit in choices.items() if self.boolean_value(fill.literal(lit)))
                                  for choices in fill.groups)
                record(small, fill.extract(self))
                self.stop_search()

        unrestricted = fill.model
        fill.model = unrestricted.clone()
        while True:
            cp = solver(15, enumerate_all=True)
            callback = AllTails()
            status = cp.solve(fill.model, callback)
            if status == cp_model.INFEASIBLE:
                break
            assert status in (cp_model.OPTIMAL, cp_model.FEASIBLE), (trial, cp.response_stats())
            assert callback.tail is not None and callback.tail not in found
            found.add(callback.tail)
            fill.block(callback.tail)
        assert found == expected, (trial, sorted(found), sorted(expected))
        fill.model = unrestricted
        fill.objective()
        cp = solver(15)
        assert cp.solve(fill.model) == cp_model.OPTIMAL
        optimum = fill.extract(cp)
        record(small, optimum)
        assert cp.objective_value == best
        assert tuple(optimum["plaintext"][m][start:]) in expected
        checks.append(dict(trial=trial, message=m+1, start=start, mode=mode,
                           legal=len(expected), optimum=best, projected_solves=len(found)+1))
        if control is None and wrong_rows:
            fill.force_row(fill.encoding.moves[1], wrong_rows[0])
            cp = solver(15)
            assert cp.solve(fill.model) == cp_model.INFEASIBLE
            control = dict(trial=trial, letter=1, legal_wrong_row=wrong_rows[0], status="INFEASIBLE")
    assert control and max(row["legal"] for row in checks) > 1
    write(output, dict(status="PASS", seed=TOY_SEED, trials=checks, wrong_row=control))


def pilot_check(case, leader, width, output, answer=None):
    m = 7
    start = anchor(case, leader, m, width)
    scores = weights(case, "TAILOPT")
    fill, root = make_fill(Root(LIBRARY), case, leader, m, start, scores, output.with_suffix(""))
    assert fill is not None
    stats = fill.size()
    fill.objective()
    stats["total_variables"] = len(fill.model.proto.variables)
    stats["total_constraints"] = len(fill.model.proto.constraints)
    assert stats["total_variables"] == stats["cnf_variables"] + stats["bigram_auxiliaries"]
    row = dict(status="PASS", width=width, message=m+1, start=start,
               size=stats, root_seconds=root["root_seconds"])
    if answer is not None:
        truth = answer["plaintext"]
        base = leader["plaintext"]
        compatible = truth[m][:start] == base[m][:start] and all(
            truth[j] == base[j] for j in range(len(base)) if j != m)
        # The scope fixes the exterior as letters. A matching planted key is
        # a constructive membership witness, wholly separate from ordering.
        fill.force_tail(truth[m][start:])
        fill.force_key(answer)
        cp = solver(35)
        status = cp.solve(fill.model)
        if status == cp_model.UNKNOWN:
            write(output, row | {"status": "MEMBER_CAPPED", "cp": cp.status_name(status)})
            return
        assert status == (cp_model.OPTIMAL if compatible else cp_model.INFEASIBLE), cp.response_stats()
        if compatible:
            got = fill.extract(cp)
            assert got == answer
            record(case, got)
            assert cp.objective_value == fill.score(truth[m][start:])
        row["membership"] = dict(compatible=compatible, cp=cp.status_name(status), seconds=cp.wall_time,
                                 proof="literal units in the complete model",
                                 objective=int(cp.objective_value) if compatible else None)
    write(output, row)


def member_fixed(case, leader, width, output, answer, unrestricted_root):
    """Check the same CNF under a legal key using constant substitution at construction."""
    m = 7
    start = anchor(case, leader, m, width)
    fixed = scoped(case, leader, m, start)
    truth = answer["plaintext"]
    record(case, answer)
    compatible = all(x is None or x == y for left, right in zip(fixed.crib, truth, strict=True)
                     for x, y in zip(left, right, strict=True))
    if compatible:
        q, rows = answer["q"], answer["T"]
        # All original root-domain restrictions also admit the certified key
        # and its concrete decks, in the stock first-occurrence trie order.
        decks = {(): q}
        for line in fixed.crib:
            for i in range(1, hidden_start(line)):
                path = tuple(line[:i])
                if path not in decks:
                    decks[path] = [decks[path[:-1]][(old+1) % case.n] for old in rows[path[-1]]]
        selected = [*((old+1) % case.n for row in rows for old in row),
                    *(g for deck in decks.values() for g in deck)]
        domains = read(unrestricted_root)["root_domains"]
        assert all(mask & (1 << value) for mask, value in zip(domains, selected, strict=True))
    pinned = replace(fixed, names=dict(enumerate(answer["q"])), moves=dict(enumerate(answer["T"])))
    root = Root(LIBRARY)(pinned, output.with_suffix(""))
    if compatible:
        assert root["status"] == "ROOT_COMPLETE"
        fill = FillModel(pinned, root, m, start, weights(case, "TAILOPT"))
        fill.force_tail(truth[m][start:])
        fill.objective()
        cp = solver(30)
        assert cp.solve(fill.model) == cp_model.OPTIMAL, cp.response_stats()
        assert fill.extract(cp) == answer
        score = int(cp.objective_value)
        status = "OPTIMAL"
        seconds = cp.wall_time
    else:
        assert root["status"] == "UNSAT", root["status"]
        score, status, seconds = None, "INFEASIBLE", root["root_seconds"]
    write(output, dict(status="PASS", membership=dict(compatible=compatible, cp=status, seconds=seconds,
          objective=score, proof="fixed-key constant substitution and unrestricted root-mask witness")))


if __name__ == "__main__":
    variant, packet, output, *rest = sys.argv[1:]
    case, output = parse(packet), Path(output)
    if variant == "toys":
        toys(case, output)
    elif variant == "member_fixed":
        seed, width, answer, root = rest
        member_fixed(case, read(seed)["witness"], width, output, read(answer), Path(root))
    else:
        seed, width, *answer = rest
        pilot_check(case, read(seed)["witness"], width, output, read(answer[0]) if answer else None)
