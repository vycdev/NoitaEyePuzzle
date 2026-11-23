"""Apply sealed sound clauses and initial releases to step 1694's search loop."""
from dataclasses import dataclass
from unittest.mock import patch

from ft1578_runtime import write
from rr1697_windows import LEVELS
from sc1409_replay_sat import FALSE
import wt1694_solver as inherited


@dataclass
class InitialCuts:
    guards: object
    start: dict
    applied: bool = False

    @property
    def levels(self):
        return self.guards.levels

    @property
    def admitted(self):
        return self.guards.admitted

    def assumptions(self, cutoffs, pins):
        if not self.applied:
            cutoffs.update(self.start)
            self.applied = True
        return self.guards.assumptions(cutoffs, pins)


def search(case, root, variant, soft, filtered, output, deadline, parent):
    first = {int(x): result for x, result in filtered["sound"].items()}
    if any(row["survivors"] == 0 for row in first.values()):
        write(output, dict(status="UNSAT", sound_empty_rows=[
            x for x, row in first.items() if row["survivors"] == 0], certificate=None))
        return
    ranks = [first[x]["ranking"] if x in first else [case.moves[x]] for x in range(case.a)]
    counts = [first[x]["survivors"] if x in first else 1 for x in range(case.a)]
    start = {int(x): info["level"] for x, info in filtered["release"].items()}
    assert all(level in LEVELS for level in start.values())
    pinned = [x for x in inherited.pinned_rows(case) if start[x] == 2]
    base_cuts = inherited.Cuts.build

    def build(pool, ranking, selected):
        with pool.formula.section("proven_window_refutations"):
            for x, row in first.items():
                move = pool.moves[x]
                for pattern in row["patterns"]:
                    literals = [move.inverse[site].get((old + 1) % pool.n, FALSE)
                                for site, old in pattern]
                    pool.formula.add(*(-literal for literal in literals))
        return InitialCuts(base_cuts(pool, ranking, selected), start)

    with (patch.object(inherited.NativeRanking, "__init__", lambda _: None),
          patch.object(inherited.NativeRanking, "rows", lambda *_args, **_: (ranks, counts)),
          patch.object(inherited.Cuts, "build", build),
          patch.object(inherited, "pinned_rows", lambda _: pinned)):
        inherited.search(case, root, variant, soft, "ranked", deadline, output, parent)
