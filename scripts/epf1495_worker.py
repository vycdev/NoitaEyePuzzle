"""Run a single opened synthetic first-model experiment or frozen engine."""
import sys
from pathlib import Path
from random import Random

from epf1495_common import awake, read, setup

setup()

import epf1495_engine_frozen as engine
from cg1426_pool import crib_phase_scores
from cl1466_engine import load_case
from epf1495_paths import add_prefix_paths
from sc1409_replay_sat import FALSE
from sc1409_sat import FixedValues


BASE_BUILD = engine.build
SUBSETS = {"P1-4": tuple(range(4)), "P5-9": tuple(range(4, 9))}
ORACLES = ("deck", "hidden10")
PHASES = ("deck-phase", "hidden-phase")
HIDDEN_SEED = 1495


def sample_hidden(case):
    hidden = [(i, j) for i, line in enumerate(case.crib) for j, symbol in enumerate(line) if symbol is None]
    return sorted(Random(HIDDEN_SEED).sample(hidden, round(len(hidden) / 10)))


def matching_phase(encoding, solver):
    """Suggest one deck matching within the propagated initial-deck domains."""
    consistent, implied = solver.propagate()
    assert not implied
    if not consistent:
        return
    fixed = FixedValues(solver)
    options = [sorted(glyph for glyph, lit in row.items() if fixed(lit) >= 0)
               for row in encoding.names.forward]
    matched = {}

    def place(slot, seen):
        for glyph in options[slot]:
            if glyph in seen:
                continue
            seen.add(glyph)
            if glyph not in matched or place(matched[glyph], seen):
                matched[glyph] = slot
                return True
        return False

    for slot in sorted(range(encoding.n), key=lambda i: (len(options[i]), i)):
        if not place(slot, set()):
            return
    hints = [encoding.names.forward[slot][glyph] for glyph, slot in sorted(matched.items())]
    encoding.formula.phases.extend(lit for lit in hints if lit > 1 and fixed(lit) == 0)


def hidden_phase(encoding):
    """Suggest letters from the same known-text positions as the oracle probe."""
    scores = crib_phase_scores(encoding.case, encoding.paths)
    edges = dict.fromkeys(encoding.paths[i][j + 1] for i, j in sample_hidden(encoding.case))
    for edge in edges:
        choices = encoding.letters[edge]
        if len(choices) < 2:
            continue
        preferred = max(choices, key=lambda letter: (scores[edge][letter], -letter))
        encoding.formula.phases.extend(lit if letter == preferred else -lit for letter, lit in choices.items())


def augmented(arm, truth=None):
    """Append only the requested redundant paths or diagnostic oracle literals."""
    def build(solver, case, root, _):
        base = "E" if arm in SUBSETS else "E+P"
        encoding = BASE_BUILD(solver, case, root, base)
        if encoding.names is None:
            return encoding
        if arm in SUBSETS:
            add_prefix_paths(encoding, root, SUBSETS[arm])
            return encoding
        if arm in PHASES:
            if arm == "deck-phase":
                matching_phase(encoding, solver)
            else:
                hidden_phase(encoding)
            return encoding
        if arm == "deck":
            literals = [encoding.names.forward[slot].get(glyph, FALSE)
                        for slot, glyph in enumerate(truth["q"])]
        else:
            assert arm == "hidden10"
            literals = [encoding.letters[encoding.paths[i][j + 1]].get(truth["plaintext"][i][j], FALSE)
                        for i, j in sample_hidden(case)]
        assert FALSE not in literals
        with encoding.formula.section("epfin30_diagnostic_oracle"):
            for literal in dict.fromkeys(literals):
                encoding.formula.add(literal)
        return encoding
    return build


def main():
    started = awake()
    packet, root, output, deadline, limit, invoked, arm, *answer = sys.argv[1:]
    assert len(answer) == (arm in ORACLES)
    if arm in SUBSETS or arm in ORACLES or arm in PHASES:
        engine.build = augmented(arm, read(answer[0]) if answer else None)
    recorded_arm = arm if arm in {"E", "E+P"} else ("E" if arm in SUBSETS else "E+P")
    engine.solve(load_case(packet), read(root), Path(output), float(deadline), int(limit),
                 started, float(invoked), recorded_arm)


if __name__ == "__main__":
    main()
