"""Exact W4 prefix search with alternative search orders or implied clauses."""
from collections import Counter
import ctypes
from pathlib import Path
import sys
from unittest.mock import patch

from cf1583_worker import transfer
from cg1426_pool import MeteredFormula, ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import load_case
from fm1577_common import awake, read, replay, write
from fm1577_encoding import MovePool, build, opening_root, witness
from lg1603_worker import restrict
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import FixedValues, SEED
from w4e1476_order import DecisionOrder
from w4r1482_paths import add_prefix_paths

MODES = ("support-first", "return-clauses", "ladder")


def corridors(pool):
    """If a glyph missed its pure-advance endpoint, a forward and a backward
    pure-advance trace must each cross a displaced destination.
    """
    n = pool.n
    diagonal = [[move.inverse[new].get((new+1) % n, FALSE) for new in range(n)]
                for move in pool.moves]
    candidates = set()
    for text, glyphs in zip(pool.case.crib, pool.case.ciphertext, strict=True):
        seen = {}
        for t, (x, glyph) in enumerate(zip(text, glyphs, strict=True)):
            prev = seen.get(glyph)
            seen[glyph] = t
            if prev is None:
                continue
            start, finish = pool.readers[text[prev]], pool.readers[x]
            gap = t-prev
            if (start-gap) % n == finish:
                continue
            for first in (start, (finish+gap) % n):
                trace = {-diagonal[text[k]][(first-(k-prev)-1) % n] for k in range(prev, t)}
                if TRUE not in trace:
                    candidates.add(tuple(sorted(trace - {FALSE})))
    return sorted(candidates, key=lambda clause: (len(clause), clause))


def displaced_order(pool, clauses):
    # Frequent rows affect more transitions. Short mismatched returns prioritize
    # the sites that could explain the observations earliest.
    frequencies = Counter(x for line in pool.case.crib for x in line[:-1])
    votes = Counter()
    for clause in clauses:
        for lit in clause:
            votes[lit] += 1 / len(clause)
    selected = []
    for x, _ in frequencies.most_common(4):
        ranked = []
        for site in range(pool.n):
            lit = pool.moves[x].inverse[site].get((site+1) % pool.n, FALSE)
            if lit > TRUE and votes[-lit]:
                ranked.append((-votes[-lit], site, -lit))
        selected.extend(lit for _, _, lit in sorted(ranked)[:10])
    return selected


class LadderPool(MovePool):
    """Delay known transport beyond the first three quarters of each body."""
    def __init__(self, solver, case):
        self.pending = []
        self.late_decks = None
        self.root = opening_root(case, "W4")
        # The unchanged full-path implications are added with the final links.
        with patch("fm1577_encoding.add_prefix_paths", new=lambda *_: None):
            super().__init__(MeteredFormula(solver), case, self.root, "W4")
        solver.attach(self)

    def move_deck(self, source, destination, move):
        if self.late_decks is None:
            early = {id(self.decks[node])
                     for path in self.paths for node in path[:max(1, 3*(len(path)-1)//4)]}
            self.late_decks = {id(deck) for deck in self.decks.values()} - early
        if id(destination) in self.late_decks:
            self.pending.append((source, destination, move))
        else:
            super().move_deck(source, destination, move)

    def finish(self):
        with self.formula.section("prefix_transport"):
            for link in self.pending:
                super().move_deck(*link)
        self.pending.clear()
        add_prefix_paths(self, self.root)


def solve_batch(solver, formula, deadline):
    if deadline == float("inf"):
        return solver.solve()
    solver.conf_budget(240)
    solver.dec_budget(max(12000, 2*formula.variables))
    return solver.solve_limited()


def enumerate_prefix(mode, packet, case, stop=float("inf"), exhaust=False, publish=lambda _: None):
    """Yield independently replayed witnesses. Blocking is used only on toys."""
    assert mode in MODES
    began = awake()
    with CheckedCadical() as solver:
        solver.configure({"seed": SEED})
        pool = LadderPool(solver, case) if mode == "ladder" else build(solver, case, "W4")
        formula = pool.formula
        if pool.names is None:
            return "UNSAT"
        phases = formula.phases
        solver.set_phases(phases)
        values = ProjectedModel(FixedValues(solver))
        details = {}
        if mode == "ladder":
            # Full-state anchor domains are retained. The early formula is a
            # literal subformula of the final one, and any learned clauses stay valid.
            early = formula.counts()
            early_stop = min(stop - 15, awake()+60)
            previous = None
            while awake() < early_stop:
                previous = solve_batch(solver, formula, stop)
                if previous is not None:
                    break
            details["early"] = dict(cnf=early, status=str(previous), sat=solver.accum_stats(),
                                    elapsed_awake_seconds=awake()-began,
                                    delayed_links=len(pool.pending))
            if previous is False:
                publish(dict(status="UNSAT", sat=solver.accum_stats(),
                             build_seconds=awake()-began, initial_cnf=early, details=details))
                return "UNSAT"
            short_key = pool.candidate(values)[0] if previous is True else None
            pool.finish()
            if short_key is not None:
                solver.set_phases(list(transfer(pool, short_key)))
        branch = None
        if mode in {"return-clauses", "support-first"}:
            choices = corridors(pool)
            details["return_clauses"] = len(choices)
            details["short_return_clauses"] = sum(len(c) <= 4 for c in choices)
            if mode == "return-clauses":
                for clause in choices:
                    formula.add(*clause)
            else:
                order = displaced_order(pool, choices)
                details["preferred_sites"] = len(order)
                if order:
                    branch = DecisionOrder(solver, order)
        ready = awake()
        initial = formula.counts()
        last = 0.0

        def snapshot(status, certificate=None):
            nonlocal last
            last = awake()
            publish(dict(status=status, certificate=certificate, sat=solver.accum_stats(),
                         build_seconds=ready-began, initial_cnf=initial, details=details,
                         preferred_branches=branch.branches if branch else None))

        try:
            snapshot("SEARCHING")
            while awake() < stop-.4:
                found = solve_batch(solver, formula, stop)
                if found is False:
                    snapshot("UNSAT")
                    return "UNSAT"
                if found is True:
                    key, pushes = witness(pool, values)
                    assert replay(packet, key, "W4") == len(case.crib)
                    snapshot("SAT", key)
                    yield key
                    if not exhaust:
                        return "SAT"
                    pool.block(key, pushes)
                if awake()-last >= 4:
                    snapshot("SEARCHING")
            snapshot("TIME_CAP")
            return "TIME_CAP"
        finally:
            if branch:
                solver.disconnect_propagator()


def main(output, stop, mode, path):
    restrict([path, output, output.with_suffix(".json.tmp")])
    stream = enumerate_prefix(mode, read(path), load_case(path), stop,
                              publish=lambda data: write(output, data))
    try:
        next(stream)
    except StopIteration as done:
        if not output.exists():
            write(output, dict(status=done.value))
    finally:
        stream.close()


if __name__ == "__main__":
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    output, stop, mode, path = sys.argv[1:]
    main(Path(output), float(stop), mode, Path(path))
