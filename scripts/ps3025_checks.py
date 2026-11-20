"""Check the 30-card pinned engine with a supplied synthetic pilot key."""
from pathlib import Path
import sys

from pysat.solvers import Cadical300

from hy1497_case import load_case
from hy1497_checks import assumptions, find_wrong
from hy1497_formula import FALSE, TRUE
from hy1497_io import read, write
from hy1497_packets import replay
from hy1497_sat import SEED
from hy3025_eval import replay_key
from hy3025_inputs import answer, validate
from pin1503_engine import build


def check(packet, root_file, answer_pin, donor_pin):
    case = load_case(packet)
    validate(case)
    truth, donor = answer(answer_pin), answer(donor_pin)
    assert len(replay(case.packet(), truth)) == 1027
    assert replay_key(case, truth) == replay(case.packet(), truth)
    bad, letter, attempt = find_wrong(case, truth, donor)
    pins = [[m, i, x] for m, line in enumerate(truth["plaintext"])
            for i, x in enumerate(line) if case.crib[m][i] is None]
    assert len(pins) == 617
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, case, read(root_file), pins)
        assert model.case.n == 30 and len(model.names.forward) == 30
        true_literals = assumptions(model, truth, True)
        assert solver.solve(assumptions=true_literals)
        found, _ = model.candidate(set(solver.get_model()))
        assert found["q"] == truth["q"] and found["T"] == truth["T"]

        row = model.moves[letter]
        unchanged = {lit for x, move in enumerate(model.moves) if x != letter
                     for new, old in enumerate(truth["T"][x])
                     if (lit := move.inverse[new][(old + 1) % case.n]) != TRUE}
        unchanged.update(lit for i, g in enumerate(truth["q"])
                         if (lit := model.names.forward[i][g]) != TRUE)
        replacement = {row.inverse[new].get((old + 1) % case.n, FALSE)
                       for new, old in enumerate(bad["T"][letter])}
        assert not solver.solve(assumptions=sorted((unchanged | replacement) - {TRUE}))

    return dict(status="PASS", cards=case.n, known=410, pins=len(pins), planted="SAT",
                wrong_legal_row="UNSAT", wrong_row_prefix_compatible=True, changed_letter=letter,
                replacement_attempt=attempt, wrong_literal_outside_domain=FALSE in replacement,
                exact_messages=9)


if __name__ == "__main__":
    destination, inputs = sys.argv[1:]
    write(Path(destination), check(**read(inputs)))
