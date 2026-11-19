"""Clause search with hard cribs anywhere on a synthetic message path."""
from collections import Counter
from dataclasses import replace
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
from pysat.solvers import Cadical300

from cg1426_pool import (
    MeteredFormula, NativeCounts, ProjectedModel, ThinPool, layout as prefix_layout, peak_rss,
)
from nm1399_run import physical
from sc1409_replay_io import native_input, parse, read, text_hash, write
from sc1409_replay_sat import FALSE, awake
from sc1409_sat import SEED, FixedValues


def opening_length(crib):
    return crib.index(None) if None in crib else len(crib)


def blocks_present(case):
    return any(any(x is not None for x in row[opening_length(row):]) for row in case.crib)


def prefix_packet(case, destination, cap):
    # The native exporter only sees genuine reset-anchored prefixes.
    lengths = [opening_length(line) for line in case.crib]
    trimmed = replace(case, crib=[row[:k] for row, k in zip(case.crib, lengths, strict=True)],
                      ciphertext=[row[:k] for row, k in zip(case.ciphertext, lengths, strict=True)])
    native_input(trimmed, destination, cap)


class BlockPool(ThinPool):
    def __init__(self, formula, case, root, stock_links):
        super().__init__(formula, case, root, stock_links)
        self.late_known = {
            edge for crib, path in zip(case.crib, self.paths, strict=True)
            for position, edge in enumerate(path[1:])
            if crib[position] is not None and position >= opening_length(crib)
        }

    def emit(self, edge):
        if edge not in self.late_known:
            return super().emit(edge)
        if edge not in self.letters:
            letter = self.known[edge]
            with self.formula.section("emissions"):
                lit = self.formula.fresh()
                self.formula.add(lit)
                self.decks[edge[:-1]].observe(self.readers[letter], edge[-1], lit)
            self.letters[edge] = {letter: lit}
            self.topology.update(emissions=1, interior_crib_units=1)
        return self.letters[edge]

    def prepare(self, variant):
        if self.names is None:
            return
        for crib, path in zip(self.case.crib, self.paths, strict=True):
            end = max((i + 1 for i, letter in enumerate(crib) if letter is not None), default=0)
            # Materialize both sides of every interior hidden run. As in
            # the prefix engine, the terminal suffix starts with one read.
            self.extend(path, len(crib) if variant == "A" else min(len(crib), end + 1))


def layout(mode, case, root):
    if not blocks_present(case):
        return prefix_layout(mode, case, root)
    assert mode == "adaptive"
    # Use the existing compact route throughout the longer anchored region.
    return BlockPool, (0,), {}, True, dict(mode=mode, interior_cribs=True, stock_suffix_links=0)


def legal_rows(n):
    """All unadvanced move shapes, before the letter-specific read restriction."""
    identity = list(range(n))
    yield identity
    for u, v, w in combinations(range(n), 3):
        for a, b in ((v, w), (w, v)):
            row = identity.copy()
            row[u], row[a], row[b] = a, b, u
            yield row
    for u, v, w, z in combinations(range(n), 4):
        for a, b, c in ((v, w, z), (w, v, z), (z, v, w)):
            row = identity.copy()
            row[u], row[a], row[b], row[c] = a, u, c, b
            yield row


def row_domains(encoding, fixed):
    """Count complete legal rows compatible with individual propagated arcs."""
    n = encoding.n
    library = np.asarray(list(legal_rows(n)), dtype=np.uint8)
    if n == 29:
        assert len(library) == 78_562
    rows = (library + 1) % n
    sites = np.arange(n)
    counts, arcs = [], []
    for letter, move in enumerate(encoding.moves):
        allowed = np.zeros((n, n), dtype=np.bool_)
        for site, options in enumerate(move.inverse):
            fixed_old = next((old for old, lit in options.items() if fixed(lit) > 0), None)
            for old, lit in options.items():
                allowed[site, old] = (old == fixed_old if fixed_old is not None else fixed(lit) >= 0)
        legal = allowed[sites, rows].all(axis=1)
        legal &= (rows[:, encoding.readers] != encoding.readers[letter]).all(axis=1)
        if letter == 0:
            legal[1:] = False
        counts.append(int(legal.sum()))
        arcs.append(int(allowed.sum()))
    return counts, arcs


def audit(case, root, output):
    if root["status"] == "UNSAT":
        write(output, dict(status="UNSAT", reason="native opening root"))
        return
    encoding_type, arguments, options, _, policy = layout("adaptive", case, root)
    with Cadical300() as solver:
        solver.configure({"seed": SEED, **options})
        formula = MeteredFormula(solver)
        encoding = encoding_type(formula, case, root, *arguments)
        encoding.prepare("B")
        consistent, implied = solver.propagate()
        assert not implied and solver.accum_stats()["decisions"] == 0
        if not consistent:
            write(output, dict(status="UNSAT", reason="clause root", cnf=formula.counts()))
            return
        fixed = FixedValues(solver)
        left, arcs = row_domains(encoding, fixed)
        assert all(left)
        snapshot = encoding.fixed(fixed)
        given = sum(letter is not None for row in case.crib for letter in row)
        write(output, dict(status="ROOT_COMPLETE", policy=policy, fixed_move_rows=left.count(1),
                           fixed_nonstructural_move_rows=left[1:].count(1),
                           fixed_move_rows_by_unit=snapshot["unsupplied_moves"],
                           fixed_name_slots=snapshot["name_slots"], legal_rows_by_letter=left,
                           live_arcs_by_letter=arcs,
                           fixed_letter_positions=given + snapshot["unknown_letters"],
                           crib_letters=given, fixed_hidden_letters=snapshot["unknown_letters"],
                           topology=dict(encoding.topology), cnf=formula.counts(), sat=solver.accum_stats()))


def solve(case, root, output, deadline, limit, started, invoked, mode):
    output = output.resolve()
    encoding_type, arguments, options, project, policy = layout(mode, case, root)
    with Cadical300() as solver:
        solver.configure({"seed": SEED, **options})
        formula = MeteredFormula(solver)
        encoding = encoding_type(formula, case, root, *arguments)
        encoding.prepare("B")
        initial_families = formula.family_counts()
        solver.set_phases(formula.phases)
        initial = formula.counts()
        if encoding.names is None:
            write(output, dict(status="UNSAT_ROOT", initial_cnf=initial, current_cnf=initial,
                               families=initial_families, initial_families=initial_families,
                               native_clauses={}, certificates=[], elapsed=awake() - started, policy=policy))
            return
        get = FixedValues(solver)
        native = NativeCounts(get)
        model = ProjectedModel(get) if project else None
        consistent, implied = solver.propagate()
        assert not implied
        before = encoding.fixed(get) if consistent else {}
        assert not solver.accum_stats()["conflicts"]
        build_elapsed = awake() - started
        models = rejected = duplicate_models = 0
        path_sizes = Counter()
        certificates = []
        best_replay = [0] * len(case.ciphertext)
        status = "CAPPED" if consistent else "UNSAT"
        last = started
        previous_fixed = before

        def snapshot():
            nonlocal last
            last = awake()
            live = encoding.fixed(get) if status not in ("UNSAT", "EXHAUSTED") else previous_fixed
            write(output, dict(status=status, initial_cnf=initial, current_cnf=formula.counts(),
                               topology=dict(encoding.topology), elapsed=last - started,
                               initial_families=initial_families, families=formula.family_counts(),
                               native_clauses=native.counts(), policy=policy,
                               solver_startup_seconds=started - invoked,
                               build_and_root_seconds=build_elapsed, sat=solver.accum_stats(),
                               root_fixed=before, fixed=live, complete_sat_models=models,
                               rejected_partial_models=rejected, duplicate_text_models=duplicate_models,
                               learned_path_clause_lengths=path_sizes,
                               deepest_model_replay_by_message=best_replay, certificates=certificates,
                               peak_rss_bytes=peak_rss()))
            return live

        snapshot()
        while status == "CAPPED" and awake() < deadline - 0.3:
            solver.conf_budget(240)
            solver.dec_budget(max(12_000, 2 * formula.variables))
            result = solver.solve_limited()
            if result is False:
                status = "EXHAUSTED" if certificates else "UNSAT"
                break
            if result is True:
                models += 1
                values = model if project else {lit for lit in solver.get_model() if lit > 0}
                key, pushes = encoding.candidate(values)
                text, failures = encoding.trace(key, pushes, values)
                best_replay[:] = [max(old, len(row)) for old, row in zip(best_replay, text, strict=True)]
                if failures:
                    rejected += 1
                    for path, index, partial, glyph in failures:
                        encoding.extend(path, index + 1)
                        path_sizes[encoding.explain(key, pushes, path, index, partial, glyph)] += 1
                elif encoding.text_key(text) in encoding.blocked:
                    duplicate_models += 1
                    encoding.refine_duplicate(text, key, pushes, values)
                else:
                    key["plaintext"] = text
                    physical(case.packet(), key, text, case.names, case.moves)
                    certificates.append(dict(witness=key, seconds=awake() - started,
                                             peak_rss_bytes=peak_rss(), text_sha256=text_hash(text)))
                    previous_fixed = snapshot()
                    if limit and len(certificates) >= limit:
                        status = "TEXT_LIMIT"
                        break
                    encoding.block_text(text)
            if awake() - last >= 4:
                previous_fixed = snapshot()
        snapshot()


if __name__ == "__main__":
    started = awake()
    method, packet, root_path, output_path, *settings = sys.argv[1:]
    case, root, output = parse(packet), read(root_path), Path(output_path)
    if method == "audit":
        audit(case, root, output)
    else:
        assert method == "solve"
        deadline, limit, invoked = settings
        solve(case, root, output, float(deadline), int(limit), started, float(invoked), "adaptive")
