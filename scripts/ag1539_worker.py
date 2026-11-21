"""Run frozen SATPORT exports and E+P, with optional solve-time move pins."""
from random import Random
import sys
from unittest.mock import patch

from pysat.solvers import Cadical300

from ag1539_grade import BACKENDS, WORK, answer, packet, root
from cl1466_checks import toy_root
from cl1466_engine import load_case
from ds1484_checks import banks, brute, signature
from ds1484_packets import encrypt, legal_row
from kn25_1493_checks import check_key, extract, wrong_row
import kn25_1493_eager as eager
from sc1409_replay_io import Case, pin, read, write
from sc1409_replay_sat import FALSE, TRUE, awake
from sc1409_sat import SEED
import sp1534_formula as port

port.WORK = WORK
port.FORMULAS = WORK / "formulas"
port.CERTS = WORK / "certificates"
port.files = lambda label: (packet(label), root(label))
port.CASES = {label: (None, None, 360) for label in ("EN-A", "EN-B", "P4")}


def inverse_pins(moves, pins, n):
    """Rows use the physical positions, whose existing SAT indices are +1."""
    return list(dict.fromkeys(lit for letter, row in pins
                for new, old in enumerate(row)
                if (lit := moves[letter][new].get((old + 1) % n, FALSE)) != TRUE))


def pinned_engine(label, name, path, launched, stop):
    began = awake()
    case, root_data = load_case(packet(label)), read(root(label))
    pins = read(path)
    assert len({letter for letter, _ in pins}) == len(pins)
    assert all(legal_row(row, letter, case.readers, case.n) for letter, row in pins)
    original_build = eager.build

    class PinnedCadical(Cadical300):
        def solve_limited(self, assumptions=(), expect_interrupt=False):
            assert not assumptions
            return super().solve_limited(assumptions=self.move_assumptions, expect_interrupt=expect_interrupt)

    def build(solver, case, root_data, arm):
        model = original_build(solver, case, root_data, arm)
        solver.move_assumptions = inverse_pins([move.inverse for move in model.moves], pins, case.n)
        return model

    with patch.object(eager, "Cadical300", PinnedCadical), patch.object(eager, "build", build):
        eager.solve(case, root_data, WORK / "outputs" / f"{name}.json", stop - .8, 400, began, launched, "E+P")


def toy():
    rng = Random(153907)
    n, a = 7, 2
    readers, sites = (0, 3), list(range(n))
    moves = [list(rng.choice(bank)) for bank in banks(n, readers)]
    q = rng.sample(sites, n)
    names = {site: q[site] for site in rng.sample(sites, 4)}
    text = [[rng.randrange(a) for _ in range(size)] for size in (5, 10)]
    crib = [row[:2] + [None] * (len(row) - 2) for row in text]
    case = Case(n, a, names, {0: sites}, encrypt(text, q, moves, readers), crib, "-", "-")
    expected = brute(case)
    assert signature(q, moves) in expected
    assert len(expected) > 1
    spec = port.export("toy", case, toy_root(case))
    projection = port.Projection("toy", case)

    def models(backend, units=()):
        actual = {}
        for key in port.models("toy", case, backend, block_keys=True, units=units):
            index = signature(key["q"], key["T"])
            assert index not in actual
            actual[index] = tuple(map(tuple, key["plaintext"]))
        return actual

    backends = {}
    samples = sorted({move_rows[1] for _, move_rows in expected})
    assert len(samples) > 1
    for backend in BACKENDS:
        assert models(backend) == expected
        backends[backend] = len(expected)
    pinned_counts = []
    for row in samples:
        units = inverse_pins(projection.moves, [(1, row)], n)
        filtered = {key: text for key, text in expected.items() if key[1][1] == row}
        assert models("cadical300", units) == filtered
        with Cadical300() as solver:
            model = eager.build(solver, case, toy_root(case), "E+P")
            native = inverse_pins([move.inverse for move in model.moves], [(1, row)], n)
            assert native == units
            actual = {}
            while solver.solve(assumptions=native):
                key, pushes = extract(model, solver, "eager")
                index = signature(key["q"], key["T"])
                assert index not in actual
                actual[index] = tuple(map(tuple, key["plaintext"]))
                model.block(key, pushes)
            assert actual == filtered
        pinned_counts.append(len(filtered))
    write(WORK / "outputs/toy.json", dict(status="PASS", seed=153907,
          keys=len(expected), texts=len(set(expected.values())), backends=backends,
          pinned_row_sets=len(samples), pinned_keys=sum(pinned_counts), export=spec))


def supplied(label):
    case, root_data, key = load_case(packet(label)), read(root(label)), read(answer(label))
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = eager.build(solver, case, root_data, "E+P")
        check_key(model, solver, key, "eager")
        counts = model.formula.counts()
    write(WORK / "outputs" / f"supplied-{label}.json", dict(status="SAT", messages=9, counts=counts))


def wrong():
    entries = {label: dict(packet=pin(packet(label)), root=pin(root(label))) for label in ("EN-A", "EN-B", "P4")}
    truth = {label: dict(answer=pin(answer(label))) for label in entries}
    write(WORK / "outputs/wrong.json", wrong_row(entries, truth))


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action == "backend":
        label, backend, job, launched, stop = args
        port.solve(label, backend, job, float(launched), float(stop))
    elif action == "pinned":
        label, job, path, launched, stop = args
        pinned_engine(label, job, path, float(launched), float(stop))
    else:
        {"toy": toy, "supplied": supplied, "wrong": wrong, "export": port.export_root}[action](*args)
