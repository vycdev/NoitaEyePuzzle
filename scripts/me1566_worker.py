"""Run the archived puzzle solver or an answer-free continuation in a timed child."""
from array import array
from pathlib import Path
from random import Random
from time import process_time
import os
import sys
from unittest.mock import patch

from pysat.solvers import Cadical300

import ct1544_worker as frozen
import kn25_1493_eager as eager
from me1566_escape import Continuation, solve as escape_solve
from nm1399_run import physical
from sc1409_replay_io import read, write
from tw1550_checks import formula_signature

WORK = Path("generated/me1566").resolve()
REPO = WORK.parent.parent
READERS = [29 * letter // 27 for letter in range(27)]
load_case = frozen.load_case


def local_case(path):
    case = load_case(path)
    case.lm, case.source_model = (str(WORK / "assets" / Path(p).name)
                                  for p in (case.lm, case.source_model))
    return case


def keyed(packet, root, answer, archived, expected, out):
    case, truth = local_case(packet), read(answer)
    assert sys.byteorder == "little" and array("i").itemsize == 4 and frozen.SEED == 1409
    assert (case.n, case.a, case.readers) == (29, 27, READERS)
    assert not case.names and case.moves == {0: list(range(29))}
    assert sum(x is not None for row in case.crib for x in row) == 330
    assert len(frozen.replay(case.packet(), truth)) == 1027
    physical(case.packet(), truth, truth["plaintext"], case.names, case.moves)
    root_data = read(root)
    digest = frozen.ClauseDigest()
    archived_raw = read(archived)

    class MeteredSolver(Cadical300):
        def add_clause(self, clause, no_return=True):
            digest.add_clause(clause)
            return super().add_clause(clause, no_return=no_return)

    reference = {}

    def capture(original_case, original_root, _output, _stop, limit, _started, _invoked, arm):
        assert original_case == case and original_root == root_data and arm == "E+P" and limit == 400
        sink = frozen.ClauseDigest()
        reference.update(formula_signature(eager.build(sink, original_case, original_root, arm), sink))

    # Reconstruct the exact historical entry path with the pinned packet/root bytes.
    with patch.object(eager, "solve", capture), patch.object(frozen, "load_case", local_case):
        frozen.solve(packet, root, out, 0, 0, None)
    with MeteredSolver() as solver:
        solver.configure({"seed": frozen.SEED})
        model = eager.build(solver, case, root_data, frozen.ARM)
        signature = formula_signature(model, digest)
        assert signature == reference
        for current, old in (("counts", "initial_cnf"), ("families", "initial_families")):
            assert signature[current] == archived_raw[old]
        search_only = {"text_blocking_clauses", "deferred_match_literals"}
        assert signature["topology"] == {key: value for key, value in archived_raw["topology"].items()
                                         if key not in search_only}
        solver.set_phases(model.formula.phases)
        frozen.check_key(model, solver, truth, "eager")
        conflicts = solver.accum_stats()["conflicts"]
        assert conflicts == read(expected)["solver_conflicts"]
    write(out, dict(planted_key="SAT", exact_messages=9, solver_conflicts=conflicts,
                    formula=signature, frozen_entry_digest_matches=True,
                    archive_inventory_matches=True, archive_saved_ordered_hash=None))


def toys(out):
    rng = Random(1544007)
    n, a = 7, 2
    slots, readers = list(range(n)), (0, 3)
    results = []
    for _ in range(10):
        moves = [list(rng.choice(rows)) for rows in frozen.banks(n, readers)]
        deck = rng.sample(slots, n)
        fixed = {i: deck[i] for i in rng.sample(slots, 4)}
        texts, crib = [[1, 0], [1, 1, 0]], [[1, None], [1, None, None]]
        moves[0] = slots
        ciphertext = frozen.encrypt(texts, deck, moves, readers)
        case = frozen.Case(n, a, fixed, {0: slots}, ciphertext, crib, "-", "-")
        expected = frozen.brute(case)
        assert frozen.signature(deck, moves) in expected
        arms = {}
        for policy in ("baseline", "consensus", "phase"):
            with Cadical300() as solver:
                solver.configure({"seed": frozen.SEED})
                model = eager.build(solver, case, frozen.toy_root(case), frozen.ARM)
                solver.set_phases(model.formula.phases)
                strategy = Continuation(model, solver, policy)
                actual = set()
                for _ in range(2 * len(set(expected.values())) + 2):
                    result = strategy.solve(limited=False)
                    if result is False:
                        break
                    if result is True:
                        key, _ = frozen.extract(model, solver, "eager")
                        physical(case.packet(), key, key["plaintext"], case.names, case.moves)
                        text = tuple(map(tuple, key["plaintext"]))
                        assert text not in actual
                        actual.add(text)
                        strategy.after_text(key["plaintext"])
                else:
                    raise AssertionError("Toy failed to exhaust")
                assert actual == set(expected.values())
                arms[policy] = dict(texts=len(actual), updates=len(strategy.trace),
                                    escape_certificates=sum(x.get("outcome") == "certificate"
                                                            for x in strategy.trace),
                                    fallback=sum(x.get("outcome") == "branch_exhausted"
                                                 for x in strategy.trace))
        results.append(dict(legal_keys=len(expected), legal_texts=len(set(expected.values())), arms=arms))
    assert sum(row["arms"]["consensus"]["escape_certificates"] for row in results) > 0
    assert sum(row["arms"]["consensus"]["fallback"] for row in results) > 0
    assert all(row["arms"]["phase"]["updates"] > 0 for row in results)
    write(out, dict(cards=n, seed=1544007, cases=results))


def solve(packet, root, output, stop, launched, ties, policy):
    allowed = {Path(p).resolve() for p in (packet, root, output, output + ".tmp")}
    if ties != "-":
        allowed.add(Path(ties).resolve())

    def guard(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, Path)):
            path = Path(os.fsdecode(args[0])).resolve()
            if "generated" in path.parts and path not in allowed and not path.is_relative_to(WORK / "assets"):
                raise PermissionError(f"Decoder tried to read an unexported puzzle file: {path}")
            if "scratch" in path.parts or "raw" in path.parts:
                raise PermissionError(f"Decoder tried to read outside the synthetic inputs: {path}")

    cpu_at_certificate = []

    def observed_write(path, state):
        if len(state["certificates"]) > len(cpu_at_certificate):
            assert len(state["certificates"]) == len(cpu_at_certificate) + 1
            cpu_at_certificate.append(process_time())
        write(path, dict(state, cpu_at_certificate=cpu_at_certificate))

    def continuation(case, root_data, path, stop, limit, started, invoked, arm):
        escape_solve(case, root_data, path, stop, limit, started, invoked, arm, policy,
                     eager.build, observed_write)

    sys.addaudithook(guard)
    os.chdir(Path(packet).parent)
    with patch.object(frozen, "load_case", local_case), patch.object(eager, "write", observed_write):
        if policy == "baseline":
            frozen.solve(packet, root, output, float(stop), float(launched), None if ties == "-" else ties)
        else:
            with patch.object(eager, "solve", continuation):
                frozen.solve(packet, root, output, float(stop), float(launched), None if ties == "-" else ties)


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    {"keyed": keyed, "toys": toys, "solve": solve}[action](*args)
