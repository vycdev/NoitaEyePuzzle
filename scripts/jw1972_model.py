"""Retract short copy hints in the exact Separator16 practice puzzle."""
from dataclasses import dataclass
from time import process_time

from cm1959_model import ImpossibleCrib
from jc1962_model import next_key
from jl1966_model import WARM_CPU
from wj1969_model import build

SEGMENT_WIDTH = 4
SHRINK_CPU = 60
SHRINK_CONFLICTS = 1000
RETRACTION_LIMIT = 64


@dataclass(frozen=True)
class Segment:
    window: int
    offset: int
    span: tuple
    trust: tuple


def split_windows(windows):
    """Use the input window order and count cells from the nearer window edge."""
    segments = []
    for index, (left, start, right, target, width) in enumerate(windows):
        for offset in range(0, width, SEGMENT_WIDTH):
            cells = min(SEGMENT_WIDTH, width - offset)
            edge = min(offset, width - offset - cells)
            segments.append(Segment(index, offset, (left, start + offset, right, target + offset, cells),
                                    (edge, width, index, offset)))
    return segments


class WarmCap(Exception):
    pass


class RetractingJoin:
    """Keep one incremental formula and all learned clauses across retractions."""

    def __init__(self, case, windows, mode="first"):
        self.segments = split_windows(windows)
        self.model = build(case, [s.span for s in self.segments], mode)
        self.active = dict(enumerate(getattr(self.model, "selectors", ())))
        self.retractions = []
        self.native_solve = type(self.model.solver).solve_limited.__get__(self.model.solver)
        self.model.solver.solve_limited = self.solve_active
        self.disposition = "SEARCHING"

    def solve_active(self):
        return self.native_solve(assumptions=list(self.active.values()))

    def core_ids(self):
        core = set(self.model.solver.get_core() or ())
        return [index for index, flag in self.active.items() if flag in core]

    def shrink(self, core):
        # One bounded native probe per deletion. A cap retains the segment.
        start = process_time()
        reduced = core[:]
        for index in sorted(core, key=lambda i: self.segments[i].trust, reverse=True):
            if process_time() - start >= SHRINK_CPU:
                break
            trial = [i for i in reduced if i != index]
            self.model.solver.conf_budget(SHRINK_CONFLICTS)
            possible = self.native_solve(assumptions=[self.active[i] for i in trial])
            if possible is False:
                reduced = trial
        return reduced, process_time() - start

    def next_at_horizon(self, progress, observe):
        while True:
            witness = next_key(self.model, progress, observe)
            if witness is not None:
                return witness
            core = self.core_ids()
            if not core:
                self.disposition = "KEYLESS"
                return None
            if len(self.retractions) >= RETRACTION_LIMIT:
                self.disposition = "RETRACTION_CAP"
                return None
            reduced, cpu = self.shrink(core)
            if not reduced:
                self.disposition = "KEYLESS"
                return None
            drop = min(reduced, key=lambda i: self.segments[i].trust)
            del self.active[drop]
            self.retractions.append(dict(horizon=self.model.active, initial_core=core,
                                         shrunk_core=reduced, dropped=drop,
                                         shrink_cpu_seconds=round(cpu, 6)))
            progress()

    def first_key(self, progress=lambda: None, observe=lambda: None):
        if isinstance(self.model, ImpossibleCrib):
            self.disposition = "KEYLESS"
            return None
        model = self.model
        if model.active < model.final_horizon:
            for horizon in [*model.horizons[1:], model.final_horizon]:
                start = process_time()

                def warm_progress():
                    progress()
                    if process_time() - start >= WARM_CPU:
                        raise WarmCap

                try:
                    if self.next_at_horizon(warm_progress, observe) is None:
                        return None
                    status = "PREFIX_KEY"
                except WarmCap:
                    status = "PREFIX_CAP"
                model.warm_progress.append(dict(horizon=model.active, status=status,
                    cpu_seconds=round(process_time() - start, 6)))
                model.extend(horizon)
        witness = self.next_at_horizon(progress, observe)
        if witness:
            self.disposition = "KEY"
        return witness
