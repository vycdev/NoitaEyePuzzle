"""Replay and admit synthetic puzzle keys, or run the frozen answer-free search."""
import ast
import inspect
import sys
from unittest.mock import patch

from tp1564_runtime import OLD_WORK, WORK, cpu_seconds, read, write
from ug1560_worker import local_case, solve, toy
from tw1550_checks import formula_signature
import ct1544_worker as frozen
import kn25_1493_eager as eager
from nm1399_run import physical
from kn25_1493_checks import assumptions
from pysat.solvers import Cadical300


def keyed(packet, root, answer, out, ties, mode):
    case, truth = local_case(packet), read(answer)
    root_data = read(root)
    groups = read(ties)["nonsingleton_classes"] if ties != "-" else []
    assert sys.byteorder == "little" and frozen.SEED == 1409
    assert case.readers == [29 * i // 27 for i in range(27)]
    assert (case.n, case.a, case.names, case.moves) == (29, 27, {}, {0: list(range(29))})
    assert [row.index(None) for row in case.crib] == [31, 33, 38, 32, 44, 40, 38, 38, 36]
    assert len(frozen.replay(case.packet(), truth)) == 1027
    physical(case.packet(), truth, truth["plaintext"], case.names, case.moves)
    digest = frozen.ClauseDigest()
    planted = False

    class MeteredSolver(Cadical300):
        def add_clause(self, clause, no_return=True):
            digest.add_clause(clause)
            return super().add_clause(clause, no_return=no_return)

    with (MeteredSolver() if mode == "digest" else Cadical300()) as solver:
        solver.configure({"seed": frozen.SEED})
        model = frozen.tied_builder(eager.build, groups)(solver, case, root_data, frozen.ARM)
        solver.set_phases(model.formula.phases)
        if frozen.matches(truth["plaintext"], groups):
            frozen.check_key(model, solver, truth, "eager")
            planted = True
        else:
            assert not solver.solve(assumptions=assumptions(model, truth))
        result = dict(planted_key_sat=planted, planted_key="SAT" if planted else "UNSAT",
                      solver_conflicts=solver.accum_stats()["conflicts"])
        if mode == "digest":
            result.update(formula=formula_signature(model, digest), exact_messages=9)
    if mode == "digest":
        assert planted
        del model
        reference = {}

        def capture(saved_case, saved_root, _out, _stop, limit, _started, _invoked, arm):
            assert limit == 400 and arm == "E+P" and saved_root == root_data
            assert saved_case.packet() == case.packet()
            sink = frozen.ClauseDigest()
            archived = eager.build(sink, saved_case, saved_root, arm)
            reference.update(formula_signature(archived, sink))

        old = OLD_WORK / "packets/en0"
        old_ties = OLD_WORK / "outputs/en0-trim4.json" if groups else None
        with patch.object(eager, "solve", capture):
            frozen.solve(old / "full.txt", old / "root.json", out, 0, 0, old_ties)
        assert result["formula"] == reference
        result["archived_entry_digest_match"] = True
    write(out, result)


def extended_solve(packet, root, output, stop, launched, ties):
    # Add the CPU guard to the frozen search loop only. Snapshots still use wall time.
    tree = ast.parse(inspect.getsource(eager.solve))
    [loop] = [node for node in ast.walk(tree) if isinstance(node, ast.While)]
    assert ast.unparse(loop.test) == "status == 'CAPPED' and awake() < deadline - 0.3"
    loop.test.values.append(ast.parse("cpu_budget_available()", mode="eval").body)
    namespace = {}
    exec(compile(ast.fix_missing_locations(tree), eager.__file__, "exec"), vars(eager), namespace)
    with (patch.object(eager, "cpu_budget_available", lambda: cpu_seconds() < 3600, create=True),
          patch.object(eager, "solve", namespace["solve"])):
        solve(packet, root, output, stop, launched, ties)


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    {"keyed": keyed, "toy": toy, "solve": solve, "extended": extended_solve}[action](*args)
