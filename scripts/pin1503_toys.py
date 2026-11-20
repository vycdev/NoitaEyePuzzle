"""Check pinned SAT enumeration against independent finite key enumeration."""
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Cadical300

from hy1497_brute import banks, brute, signature
from hy1497_case import LayoutCase
from hy1497_checks import assumptions
from hy1497_formula import awake
from hy1497_io import read, write
from hy1497_packets import encrypt, replay
from hy1497_toyroot import toy_root
from pin1503_engine import build, constrain, enumerate_texts


def fixtures():
    rng = Random(1503)
    for trial in range(6):
        n, a = 7, 3
        readers = [n * x // a for x in range(a)]
        q = rng.sample(range(n), n)
        moves = [list(bank[rng.randrange(len(bank))]) for bank in banks(n, tuple(readers))]
        if trial < 3:
            text = [[1, 2] for _ in range(8)] + [[1, 1]]
            hidden = {(moves[1][readers[letter]] + 1) % n for letter in (0, 2)}
            names = {i: q[i] for i in range(n) if i not in hidden}
        else:
            text = [[rng.randrange(a) for _ in range(4 + i % 4)] for i in range(9)]
            names = {i: q[i] for i in rng.sample(range(n), 4)}
        crib = [[line[0]] + [None] * (len(line) - 1) for line in text]
        case = LayoutCase(n, a, names, {0: list(range(n)), 1: moves[1]}, encrypt(text, q, moves, readers),
                          crib, "toy", "toy", readers)
        yield trial, case, dict(q=q, T=moves, plaintext=text)


def run(output, invoked):
    counts = []
    for trial, case, truth in fixtures():
        root = toy_root(case)
        pinned_positions = [(m, i, letter) for m, line in enumerate(truth["plaintext"])
                            for i, letter in enumerate(line) if case.crib[m][i] is None]
        original = brute(case)
        true_sig = signature(truth["q"], truth["T"])
        assert true_sig in original
        # Try a locally impossible letter and pin all planted letters as separate controls.
        wrong = next((m, i, letter) for m, i, truth_letter in pinned_positions
                     for letter in range(case.a) if letter != truth_letter
                     and all(rows[m][i] != letter for rows in original.values()))
        sparse = pinned_positions[1::5] if trial >= 3 else pinned_positions[-1:]
        for label, pins in (("sparse", sparse), ("all", pinned_positions), ("impossible", [wrong])):
            constrained = constrain(case, pins)
            expected = {rows for rows in original.values()
                        if all(rows[m][i] == letter for m, i, letter in pins)}
            assert expected == set(brute(constrained).values())
            raw_path = output.with_name(f"{output.stem}_{trial}_{label}.json")
            enumerate_texts(case, root, pins, raw_path, 120, 2000, invoked)
            raw = read(raw_path)
            found = set()
            for row in raw["certificates"]:
                key = row["witness"]
                replay(constrained.packet(), key)
                assert signature(key["q"], key["T"]) in original
                found.add(tuple(map(tuple, key["plaintext"])))
            assert found == expected and len(found) == len(raw["certificates"])
            assert raw["status"] == "EXHAUSTED" if expected else raw["status"] in ("UNSAT", "UNSAT_ROOT")
            if label == "all":
                with Cadical300() as solver:
                    model = build(solver, case, root, pins)
                    assert solver.solve(assumptions=assumptions(model, truth, True))
                    key, _ = model.candidate(set(solver.get_model()))
                    assert signature(key["q"], key["T"]) == true_sig
            counts.append(dict(trial=trial, view=label, pins=len(pins), texts=len(found),
                               all_exact_messages=9 * len(found), status=raw["status"]))
    assert any(row["texts"] > 1 for row in counts)
    write(output, dict(status="PASS", cases=counts))


if __name__ == "__main__":
    out, began = sys.argv[1:]
    run(Path(out), float(began))
