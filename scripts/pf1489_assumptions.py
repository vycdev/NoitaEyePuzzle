"""Transient fixed-letter constraints on the pinned W4 card-path formula."""
from collections import defaultdict
from unittest.mock import patch

from cg1426_pool import ProjectedModel
from sc1409_replay_sat import FALSE, awake
from sc1409_sat import FixedValues
import w4l1473_engine as ladder
from w4r1482_engine import build, checked_certificate


class LetterGuards:
    """Each assumption enables one emission; dormant suffixes are checked on replay."""

    def __init__(self, *args):
        self.guards = {}
        self.pending = defaultdict(list)
        super().__init__(*args)

    def emit(self, edge):
        choices = super().emit(edge)
        with self.formula.section("pf1489_letter_guards"):
            for letter, guard in self.pending.pop(edge, ()):
                self.formula.add(-guard, choices.get(letter, FALSE))
        return choices

    def assumption(self, fix):
        if fix not in self.guards:
            message, index, letter = fix
            assert self.case.crib[message][index] is None
            assert 0 <= letter < self.case.a
            edge = self.paths[message][index + 1]
            with self.formula.section("pf1489_letter_guards"):
                guard = self.formula.fresh()
                if edge in self.letters:
                    self.formula.add(-guard, self.letters[edge].get(letter, FALSE))
                else:
                    # Register the variable with CaDiCaL before an assumption uses it.
                    self.formula.add(-guard, guard)
                    self.pending[edge].append((letter, guard))
            self.guards[fix] = guard
        return self.guards[fix]


def build_guarded(case, root, solver, prepare="B"):
    layout = ladder.ladder_layout

    def guarded_layout(*args):
        constructor, *rest = layout(*args)

        class GuardedPool(LetterGuards, constructor):
            pass

        return GuardedPool, *rest

    with patch.object(ladder, "ladder_layout", guarded_layout):
        return build(case, root, "C", solver, prepare=prepare)


class ExactChecks:
    def __init__(self, pool, solver):
        self.pool = pool
        self.solver = solver
        self.values = ProjectedModel(FixedValues(solver))
        self.refinements = 0

    def check(self, fixes, deadline, conflicts=None):
        """Prove feasibility by all-message replay or return an exact UNSAT core."""
        guards = {self.pool.assumption(fix): fix for fix in fixes}
        solver, pool = self.solver, self.pool
        start_conflicts = solver.accum_stats()["conflicts"]
        while awake() < deadline:
            budget = 240
            if conflicts is not None:
                remaining = conflicts - (solver.accum_stats()["conflicts"] - start_conflicts)
                if remaining <= 0:
                    break
                budget = min(budget, remaining)
            solver.conf_budget(budget)
            solver.dec_budget(max(12_000, 2 * pool.formula.variables))
            solved = solver.solve_limited(assumptions=list(guards))
            if solved is None:
                continue
            if not solved:
                core = solver.get_core() or []
                assert set(core) <= guards.keys()
                return "UNSAT", [guards[lit] for lit in core], None
            key, pushes = pool.candidate(self.values)
            text, failures = pool.trace(key, pushes, self.values)
            for path, index, partial, glyph in failures:
                pool.extend(path, index + 1)
                pool.explain(key, pushes, path, index, partial, glyph)
            earliest = {}
            for message, index, letter in guards.values():
                if index < len(text[message]) and text[message][index] != letter:
                    earliest[message] = min(index, earliest.get(message, index))
            for message, index in earliest.items():
                pool.extend(pool.paths[message], index + 1)
            if failures or earliest:
                self.refinements += 1
                continue
            checked_certificate(pool.case, key, text, "C")
            key["plaintext"] = text
            return "SAT", key, pushes
        return "CAPPED", None, None


def release(fixes, core, confidence):
    """Remove the least-confident fixed position actually named by the core."""
    releasable = set(fixes).intersection(core)
    if not releasable:
        return None
    return min(releasable, key=lambda fix: (confidence[fix], fix))
