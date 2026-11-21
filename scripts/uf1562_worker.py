"""Timed children for untied L1249 formula checks and certificate search."""
from array import array
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Cadical300

from cl1466_checks import toy_root
from cl1466_engine import load_case
from ct1544_worker import ClauseDigest
from ds1484_checks import banks, brute, signature
from ds1484_packets import encrypt, replay
from kn25_1493_checks import assumptions, extract
import kn25_1493_eager as eager
from nm1399_run import physical
from sc1409_replay_io import Case, read, text_hash, write
from sc1409_replay_sat import FALSE, awake
from sc1409_sat import SEED
from tw1550_checks import formula_signature

ASSETS = Path("generated/tl1559/assets")
ARM = "E+P"
LIMIT = 400


def practice_case(path):
    case = load_case(path)
    case.lm, case.source_model = (
        str(ASSETS / Path(name).name) for name in (case.lm, case.source_model)
    )
    return case


def supplied(packet, root_path, answer_path, round_trip, output):
    assert sys.byteorder == "little" and array("i").itemsize == 4 and SEED == 1409
    case, root, truth = practice_case(packet), read(root_path), read(answer_path)
    assert (case.n, case.a, case.readers) == (29, 27, [29*i//27 for i in range(27)])
    assert not case.names and case.moves == {0: list(range(29))}
    assert len(case.ciphertext) == 9 and len(replay(case.packet(), truth)) == 1027
    if round_trip == "yes":
        physical(case.packet(), truth, truth["plaintext"], case.names, case.moves)

    sink = ClauseDigest()

    class MeteredSolver(Cadical300):
        def add_clause(self, clause, no_return=True):
            sink.add_clause(clause)
            return super().add_clause(clause, no_return=no_return)

    with MeteredSolver() as solver:
        solver.configure({"seed": SEED})
        model = eager.build(solver, case, root, ARM)
        formula = formula_signature(model, sink)
        assert "copy_ties" not in formula["families"]
        solver.set_phases(model.formula.phases)
        given = assumptions(model, truth)
        assert FALSE not in given and solver.solve(assumptions=given)
        key, _ = extract(model, solver, "eager")
        assert key == truth
        result = dict(status="SAT", assumptions=len(given), formula=formula,
                      conflicts=solver.accum_stats()["conflicts"],
                      exact_messages=9 if round_trip == "yes" else None)
    write(output, result)


def toy(output):
    rng = Random(1562007)
    n, a, readers = 7, 3, (0, 2, 4)
    sites = list(range(n))
    tested = []
    for trial in range(6):
        rows = [list(rng.choice(bank)) for bank in banks(n, readers)]
        mapping = rng.sample(sites, n)
        names = {i: mapping[i] for i in rng.sample(sites, 4)}
        if trial < 3:
            text, known = [[1, 2]], [[1, None]]
            fixed = {0: sites, 2: rows[2]}
        else:
            text = [[rng.randrange(a) for _ in range(size)] for size in (5, 8)]
            known = [line[:2] + [None] * (len(line) - 2) for line in text]
            fixed = {0: sites, 1: rows[1]}
        case = Case(n, a, names, fixed, encrypt(text, mapping, rows, readers), known, "-", "-")
        expected = brute(case)
        assert signature(mapping, rows) in expected
        texts = set(expected.values())
        dest = Path(output).with_name(f"toy-{trial}-snapshot.json")
        start = awake()
        eager.solve(case, toy_root(case), dest, start + 10, LIMIT, start, start, ARM)
        raw = read(dest)
        assert raw["status"] == "EXHAUSTED", (trial, raw["status"])
        found = set()
        for cert in raw["certificates"]:
            key = cert["witness"]
            decoded = tuple(map(tuple, key["plaintext"]))
            assert expected[signature(key["q"], key["T"])] == decoded
            assert decoded not in found and cert["text_sha256"] == text_hash(decoded)
            found.add(decoded)
        assert texts == found
        tested.append(dict(keys=len(expected), texts=len(texts)))
    assert any(row["texts"] > 1 for row in tested)
    write(output, dict(status="PASS", seed=1562007, cases=tested))


def solve(packet, root, output, deadline, invoked):
    started = awake()
    eager.solve(practice_case(packet), read(root), Path(output), float(deadline),
                LIMIT, started, float(invoked), ARM)


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    {"check": supplied, "toy": toy, "solve": solve}[action](*args)
