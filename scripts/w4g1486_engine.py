"""Steer the exact W4 prefix clause search with frozen five-gram phases."""
from argparse import ArgumentParser
import ctypes
import json
from pathlib import Path

import numpy as np
from pysat.solvers import Cadical300

from cl1466_engine import load_case
from lr1434_score import ALPHABET, Model
from sc1409_replay_io import read, text_hash, write
from sc1409_replay_sat import awake
from w4r1482_engine import Search, build

ORDER = 5
CONFLICTS = 240
SEED = 1409


class Sweep:
    """Coordinate ascent on the hidden-endpoint terms of the frozen S5 score."""

    def __init__(self, case):
        self.model = Model(case)
        self.choices = np.arange(case.a, dtype=np.int64)
        self.available = []
        for hidden in self.model.hidden:
            mask = set(hidden)
            self.available.append({
                i: ([j for j in range(i, i + ORDER) if j in mask],
                    np.array([ALPHABET**(j-i) for j in range(i, i + ORDER) if j in mask]))
                for i in hidden
            })

    def target(self, text):
        result = [list(line) for line in text]
        table = self.model.tables[ORDER]
        offsets = self.model.offsets[ORDER]
        for line, hidden, affected in zip(result, self.model.hidden, self.available, strict=True):
            code = 0
            indices = []
            for offset, letter in zip(offsets, line):
                code = (ALPHABET * code + letter) % ALPHABET**ORDER
                indices.append(offset + code)
            indices = np.asarray(indices)
            for traversal in (hidden, reversed(hidden)):
                for i in traversal:
                    ends, powers = affected[i]
                    candidates = indices[ends] + (self.choices[:, None] - line[i]) * powers
                    values = table[candidates].sum(axis=1)
                    preferred = int(values.argmax())
                    if values[preferred] > values[line[i]]:
                        indices[ends] = candidates[preferred]
                        line[i] = preferred
        return result


def phase_map(pool, target, incumbent):
    """Phase materialized hidden emissions and the read they imply."""
    emissions, positions, seen = {}, {}, set()
    for crib, path, line, reference in zip(pool.case.crib, pool.paths, target, incumbent, strict=True):
        for known, edge, preferred, fallback in zip(crib, path[1:], line, reference, strict=True):
            if known is not None or edge in seen or edge in pool.known:
                continue
            seen.add(edge)
            choices = pool.letters.get(edge)
            if not choices:
                continue
            if preferred not in choices:
                preferred = fallback
            assert preferred in choices
            for letter, lit in choices.items():
                if lit > 1:
                    emissions[lit] = lit if preferred == letter else -lit
            deck, glyph = pool.decks[edge[:-1]], edge[-1]
            reader = pool.readers[preferred]
            if deck.permutation is None:
                implied = [bit if glyph >> i & 1 else -bit for i, bit in enumerate(deck.bits(reader))]
            else:
                implied = [lit if slot == reader else -lit
                           for slot, lit in deck.positions_for(glyph).items()]
            for lit in implied:
                if abs(lit) > 1:
                    positions.setdefault(abs(lit), lit)
    return emissions, positions


class PhaseSolver(Cadical300):
    def __init__(self):
        super().__init__()
        self.pool = None
        self.target = self.incumbent = None
        self.phased_emissions = -1
        self.phase_settings = {}
        self.phase_updates = self.emission_units = self.position_units = 0

    def bind(self, pool, fixed):
        self.pool, self.native_pointer = pool, fixed.pointer
        self.unphase = fixed.library._ZN10CaDiCaL3006Solver7unphaseEi
        self.unphase.argtypes = [ctypes.c_void_p, ctypes.c_int]
        self.unphase.restype = None
        self.base_phases = {abs(lit): lit for lit in pool.formula.phases}

    def guide(self, pool, target, incumbent):
        assert self.pool is pool
        self.target, self.incumbent = target, incumbent
        self.refresh()

    def conf_budget(self, budget):
        assert budget == CONFLICTS
        return super().conf_budget(budget)

    def refresh(self):
        letters, slots = phase_map(self.pool, self.target, self.incumbent)
        phases = slots | letters
        restore = []
        for variable in self.phase_settings.keys() - phases.keys():
            if variable in self.base_phases:
                restore.append(self.base_phases[variable])
            else:
                self.unphase(self.native_pointer, variable)
        self.set_phases(restore + list(phases.values()))
        self.phase_settings = phases
        self.phase_updates += 1
        self.emission_units += len(letters)
        self.position_units += len(slots.keys() - letters.keys())
        self.phased_emissions = len(self.pool.letters)

    def solve_limited(self, *args, **kwargs):
        if self.target is not None and self.phased_emissions != len(self.pool.letters):
            self.refresh()
        return super().solve_limited(*args, **kwargs)


class GuidedSearch(Search):
    def __init__(self, pool, solver, case, rung, output, started, invoked, limit, stream, guided=True):
        super().__init__(pool, solver, case, rung, output, started, invoked, limit, repair=False)
        solver.bind(pool, self.fixed)
        self.sweep = Sweep(case)
        self.stream, self.guided = stream, guided
        self.keys, self.distinct = 0, set()

    def snapshot(self):
        if self.output is None:
            self.last = awake()
            return
        self.last = awake()
        write(self.output, dict(
            status=self.status, keys=self.keys, texts=len(self.distinct), sat=self.solver.accum_stats(),
            first_raw_from_launch=self.first_raw, first_certificate_from_launch=self.first_legal,
            complete_sat_models=self.models, failed_lazy_models=self.rejected,
            initial_cnf=self.initial, current_cnf=self.formula.counts(), topology=dict(self.pool.topology),
            phase_updates=self.solver.phase_updates, emission_phases=self.solver.emission_units,
            position_phases=self.solver.position_units,
            build_and_root_seconds=self.build_time, launched_elapsed=self.last - self.invoked,
        ))

    def run_guided(self, deadline):
        self.snapshot()
        if not self.consistent:
            self.status = "UNSAT"
        while self.status == "CAPPED" and (self.limit is None or len(self.distinct) < self.limit):
            status, key, text = self.next_certificate(deadline)
            if key is None:
                self.status = status
                break
            model = self.sweep.model
            score = model.score(text)
            digest = text_hash(text)
            if score > self.reference_score:
                self.reference, self.reference_score = key, score
            incumbent = self.reference["plaintext"]
            target = self.sweep.target(incumbent) if self.guided else incumbent
            target_score = model.score(target)
            assert target_score >= self.reference_score - 1e-12
            if self.guided:
                self.solver.guide(self.pool, target, incumbent)
            pushes = [[row.index((old - 1) % self.pool.n) for old in range(self.pool.n)]
                      for row in key["T"]]
            with self.formula.section("key_blocking"):
                self.pool.block(key, pushes)
            self.keys += 1
            self.distinct.add(digest)
            row = dict(witness=key, seconds=awake()-self.invoked, text_sha256=digest, S5=score,
                       best_S5=self.reference_score, target_S5=target_score,
                       target_sha256=text_hash(target),
                       target_edits=sum(a != b for before, after in zip(incumbent, target, strict=True)
                                        for a, b in zip(before, after, strict=True)))
            if self.stream is None:
                self.certificates.append(row)
            else:
                self.stream.write(json.dumps(row, separators=(",", ":")) + "\n")
                self.stream.flush()
            self.snapshot()
        if self.limit is not None and len(self.distinct) >= self.limit:
            self.status = "TEXT_LIMIT"
        self.snapshot()


def solve(case, root, rung, output, invoked, deadline, limit, seed):
    started = awake()
    stream_path = output.with_suffix(".certificates.jsonl")
    with PhaseSolver() as solver, stream_path.open("x") as stream:
        solver.configure({"seed": seed})
        pool = build(case, root, rung, solver)
        search = GuidedSearch(pool, solver, case, rung, output, started, invoked, limit, stream)
        search.run_guided(deadline)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    parser.add_argument("root", type=Path)
    parser.add_argument("rung", choices=("A", "C"))
    parser.add_argument("output", type=Path)
    parser.add_argument("invoked", type=float)
    parser.add_argument("deadline", type=float)
    parser.add_argument("limit", type=int)
    parser.add_argument("seed", type=int)
    args = parser.parse_args()
    solve(load_case(args.packet), read(args.root), args.rung, args.output,
          args.invoked, args.deadline, args.limit, args.seed)


if __name__ == "__main__":
    main()
