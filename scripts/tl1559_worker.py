"""Rebuild and run frozen E+P for the TIELADDER synthetic packets."""
from pathlib import Path
import sys
from unittest.mock import patch

from pysat.solvers import Cadical300

import ct1544_worker as frozen
import kn25_1493_eager as eager
from ds1484_packets import replay
from kn25_1493_checks import assumptions, extract
from nm1399_run import physical
from sc1409_replay_io import read, verify, write
from sc1409_replay_sat import FALSE
from tw1550_checks import formula_signature

WORK = Path("generated/tl1559")


def local_case(path):
    case = frozen_case(path)
    case.lm, case.source_model = (str(WORK / "assets" / Path(p).name)
                                  for p in (case.lm, case.source_model))
    return case


frozen_case = frozen.load_case


def groups_from(path):
    return read(path)["nonsingleton_classes"] if path else []


def check(label, rung, arm, destination):
    assert sys.byteorder == "little" and frozen.SEED == 1409
    case = local_case(WORK / "inputs" / f"{label}-{rung}.txt")
    root_path = WORK / "inputs" / f"{label}-{rung}.root.json"
    root = read(root_path)
    truth = read(WORK / "answers" / f"{label}.json")
    tie_path = WORK / "ties" / f"{label}.json" if arm == "tied" else None
    groups = groups_from(tie_path)
    assert sum(x is not None for row in case.crib for x in row) == int(rung)
    assert (case.n, case.a, case.readers) == (29, 27, [29*i//27 for i in range(27)])
    assert not case.names and case.moves == {0: list(range(29))}
    assert len(case.crib) == 9 and len(replay(case.packet(), truth)) == 1027
    if label == "en0" and rung == "360" and arm == "tied":
        physical(case.packet(), truth, truth["plaintext"], case.names, case.moves)
    expected_sat = (label != "en1" or not groups)
    assert frozen.matches(truth["plaintext"], groups) == expected_sat

    sink = frozen.ClauseDigest()

    class MeteredSolver(Cadical300):
        def add_clause(self, clause, no_return=True):
            sink.add_clause(clause)
            return super().add_clause(clause, no_return=no_return)

    with MeteredSolver() as solver:
        solver.configure({"seed": frozen.SEED})
        model = frozen.tied_builder(eager.build, groups)(solver, case, root, frozen.ARM)
        actual = formula_signature(model, sink)
        solver.set_phases(model.formula.phases)
        given = assumptions(model, truth)
        assert FALSE not in given
        sat = solver.solve(assumptions=given)
        assert sat == expected_sat, (label, rung, arm, sat)
        if sat:
            found, _ = extract(model, solver, "eager")
            assert found == truth
        conflicts = solver.accum_stats()["conflicts"]
        del model
    result = dict(plant=label, rung=int(rung), arm=arm, key="SAT" if sat else "UNSAT",
                  solver_conflicts=conflicts, formula=actual, assumptions=len(given))

    if rung == "360" and arm == "tied":
        archive = read(WORK / "archive" / f"{label}.json")
        reference = {}

        def capture(old_case, old_root, _output, _stop, limit, _started, _invoked, name):
            assert limit == 400 and name == "E+P" and old_root == root
            assert old_case == case
            original_sink = frozen.ClauseDigest()
            old_model = eager.build(original_sink, old_case, old_root, name)
            reference.update(formula_signature(old_model, original_sink))

        with patch.object(eager, "solve", capture), patch.object(frozen, "load_case", local_case):
            frozen.solve(WORK / "archive" / f"{label}.txt", root_path, destination, 0, 0, tie_path)
        assert actual == reference
        assert actual["counts"] == archive["initial_cnf"]
        assert actual["families"] == archive["initial_families"]
        post_search = {"text_blocking_clauses", "deferred_match_literals"}
        assert actual["topology"] == {k: v for k, v in archive["topology"].items() if k not in post_search}
        result.update(rebuilt_1554_ordered_hash=reference["ordered_clauses_sha256"],
                      archived_initial_inventory_match=True,
                      archived_ordered_clauses_sha256=archive.get("ordered_clauses_sha256"),
                      archived_conflicts=archive["sat"]["conflicts"])
        if result["archived_ordered_clauses_sha256"] is not None:
            assert result["archived_ordered_clauses_sha256"] == reference["ordered_clauses_sha256"]
    write(destination, result)


def solve(packet, root, output, stop, launched, tie_path):
    if tie_path != "-":
        record = read("results/tieladder_1559_20261121/PINS.json")["ties"][Path(tie_path).stem]
        assert record["path"] == tie_path
        verify(record)
    with patch.object(frozen, "load_case", local_case):
        frozen.solve(packet, root, output, float(stop), float(launched),
                     None if tie_path == "-" else tie_path)


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    {"check": check, "solve": solve}[action](*args)
