"""Check planted and toy keys or run the frozen synthetic E+P solver."""
from pathlib import Path
from random import Random
import os
import sys
from unittest.mock import patch

from pysat.solvers import Cadical300

import ct1544_worker as frozen
import kn25_1493_eager as eager
from nm1399_run import physical
from sc1409_replay_io import pin, read, write
from tw1550_checks import formula_signature

WORK = Path("generated/ug1560").resolve()
READERS = [29 * letter // 27 for letter in range(27)]
load = frozen.load_case


def local_case(path):
    case = load(path)
    case.lm, case.source_model = (str(WORK / "assets" / Path(p).name)
                                  for p in (case.lm, case.source_model))
    return case


def keyed(packet, root, answer, out, mode):
    case, truth = local_case(packet), read(answer)
    assert sys.byteorder == "little" and frozen.SEED == 1409
    assert (case.n, case.a, case.readers) == (29, 27, READERS)
    assert not case.names and case.moves == {0: list(range(29))}
    assert sum(x is not None for row in case.crib for x in row) == 330
    assert len(frozen.replay(case.packet(), truth)) == 1027
    physical(case.packet(), truth, truth["plaintext"], case.names, case.moves)
    digest = frozen.ClauseDigest()

    class MeteredSolver(Cadical300):
        def add_clause(self, clause, no_return=True):
            digest.add_clause(clause)
            return super().add_clause(clause, no_return=no_return)

    with (MeteredSolver() if mode == "digest" else Cadical300()) as solver:
        solver.configure({"seed": frozen.SEED})
        model = frozen.tied_builder(eager.build, [])(solver, case, read(root), frozen.ARM)
        assert "copy_ties" not in model.formula.family_counts()
        solver.set_phases(model.formula.phases)
        frozen.check_key(model, solver, truth, "eager")
        result = dict(planted_key="SAT", solver_conflicts=solver.accum_stats()["conflicts"])
        if mode == "digest":
            result.update(formula=formula_signature(model, digest), exact_messages=9)
    write(out, result)


def toy(out):
    rng = Random(1544007)
    n, a = 7, 2
    slots, readers = list(range(n)), (0, 3)
    moves = [list(rng.choice(rows)) for rows in frozen.banks(n, readers)]
    deck = rng.sample(slots, n)
    fixed = {i: deck[i] for i in rng.sample(slots, 4)}
    texts, crib = [[1, 0], [1, 1, 0]], [[1, None], [1, None, None]]
    moves[0] = slots
    ciphertext = frozen.encrypt(texts, deck, moves, readers)
    case = frozen.Case(n, a, fixed, {0: slots}, ciphertext, crib, "-", "-")
    expected = frozen.brute(case)
    assert frozen.signature(deck, moves) in expected
    with Cadical300() as solver:
        solver.configure({"seed": frozen.SEED})
        model = frozen.tied_builder(eager.build, [])(solver, case, frozen.toy_root(case), frozen.ARM)
        actual = {}
        for _ in range(len(expected) + 1):
            if not solver.solve():
                break
            key, pushes = frozen.extract(model, solver, "eager")
            sig = frozen.signature(key["q"], key["T"])
            assert sig not in actual
            actual[sig] = tuple(map(tuple, key["plaintext"]))
            model.block(key, pushes)
        assert actual == expected
        write(out, dict(keys=len(actual), texts=len(set(actual.values())), cards=n,
                        solver_conflicts=solver.accum_stats()["conflicts"]))


def solve(packet, root, output, stop, launched, ties):
    allowed = {Path(p).resolve() for p in (packet, root, output)}
    allowed.add(Path(output + ".tmp").resolve())
    generated = WORK.parent
    if ties != "-":
        allowed.add(Path(ties).resolve())

    def guard(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, Path)):
            path = Path(args[0].decode() if isinstance(args[0], bytes) else args[0]).resolve()
            if path.is_relative_to(generated) and not (path in allowed or path.is_relative_to(WORK / "assets")):
                raise PermissionError(f"Decoder tried to open an unexported file: {path}")

    sys.addaudithook(guard)
    # Only the input packet and its prefix-root export are in the decoder's cwd.
    os.chdir(Path(packet).parent)
    with patch.object(frozen, "load_case", local_case):
        frozen.solve(packet, root, output, float(stop), float(launched), None if ties == "-" else ties)


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    {"keyed": keyed, "toy": toy, "solve": solve}[action](*args)
