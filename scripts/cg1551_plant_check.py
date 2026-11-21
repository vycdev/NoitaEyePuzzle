"""Supplied-key checks of the exact core-tied search formula."""
import sys

from pysat.solvers import Cadical300

import ct1544_worker as tied
from eg1547_checks import ambiguity, wrong_candidate
from kn25_1493_checks import assumptions, check_key
import kn25_1493_eager as eager
from nm1399_run import physical
from sc1409_replay_io import parse, read, write
from sc1409_replay_sat import FALSE
from sc1409_sat import SEED


def check(packet, root, answer, ties, seed):
    case, key = parse(packet), read(answer)
    groups = read(ties)["nonsingleton_classes"]
    assert tied.matches(key["plaintext"], groups)
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    method, _, letter, moves, untied, preserves, census = wrong_candidate(case, key, groups, int(seed))
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = tied.tied_builder(eager.build, groups)(solver, case, read(root), tied.ARM)
        check_key(model, solver, key, "eager")
        given = assumptions(model, dict(q=key["q"], T=moves))
        assert not preserves or FALSE not in given
        assert not solver.solve(assumptions=given)
        clauses = model.formula.family_counts()["copy_ties"]
        assert clauses["clauses"] > 0
    return dict(planted_key="SAT", exact_messages=9, exact_characters=1027, core_tie_clauses=clauses,
                legal_wrong_row="UNSAT", wrong_row_preserves_360=preserves, wrong_row_method=method,
                used_move_letter=letter, untied_replay_survives=untied,
                nonpreserving_fallback_census=census, unused_row_bound=ambiguity(case, key, groups))


if __name__ == "__main__":
    destination, *args = sys.argv[1:]
    write(destination, check(*args))
