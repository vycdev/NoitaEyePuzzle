"""Diversify CaDiCaL's seed and initial phases without changing any clauses."""
from contextlib import contextmanager
from random import Random
from unittest.mock import patch

import jl1966_model as join

SEEDS = (0, 1, 2, 3)
PHASE_FLIP_DENOMINATOR = 8


@contextmanager
def solver_seed(seed):
    if seed not in SEEDS:
        raise ValueError(seed)
    if seed == 0:
        yield
        return

    class SeededSolver(join.Solver):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.configure({"seed": seed})

        def set_phases(self, literals):
            # Keep the archived preferences for staying put on a move.
            preferred = {abs(literal) for literal in literals}
            rng = Random(seed)
            extra = [-var for var in range(1, self.nof_vars() + 1)
                     if rng.randrange(PHASE_FLIP_DENOMINATOR) == 0 and var not in preferred]
            return super().set_phases([*literals, *extra])

    with patch.object(join, "Solver", SeededSolver):
        yield
