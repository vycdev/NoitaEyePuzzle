"""Finish a native move proposal with bounded, exact synthetic prefix search."""

import argparse
from dataclasses import dataclass
import os
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical300

from cl1466_engine import load_case
from cw1656_worker import timed_solver
from fm1577_common import encrypt
from fm1577_encoding import assumptions
from fm1577_worker import limit_reads
from ft1578_runtime import awake, read, write
from nj1606_common import replay
from sc1409_replay_sat import FALSE, TRUE
from sn1674_replay import Replay
from sp1665_search import Partition, extract, model_values, prefix_case, stock
from ss1686_moves import frequency, smooth


def row_arcs(pool, letter, row):
    return [pool.moves[letter].inverse[site].get((old + 1) % pool.n, FALSE)
            for site, old in enumerate(row)]


def row_match(formula, arcs):
    """Return the exact conjunction of the cells that identify a full move."""
    if FALSE in arcs:
        return FALSE
    live = [arc for arc in arcs if arc != TRUE]
    if not live:
        return TRUE
    if len(live) == 1:
        return live[0]
    same = formula.fresh()
    for arc in live:
        formula.add(-same, arc)
    formula.add(same, *(-arc for arc in live))
    return same


def restrict_radius(pool, rows, radius):
    formula = pool.formula
    with formula.section("proposal_radius"):
        matches = [row_match(formula, row_arcs(pool, letter, row))
                   for letter, row in enumerate(rows)]
        bound = radius - matches.count(FALSE)
        changed = [-lit for lit in matches if abs(lit) != TRUE]
        if bound < 0:
            formula.add()
        elif bound < len(changed):
            counter = CardEnc.atmost(changed, bound=bound, top_id=formula.variables,
                                     encoding=EncType.seqcounter)
            formula.by_family[formula.family]["variables"] += counter.nv - formula.variables
            formula.variables = counter.nv
            for clause in counter.clauses:
                formula.add(*clause)
    return matches


def pin_rows(pool, rows, letters):
    with pool.formula.section("proposal_pins"):
        for letter in letters:
            for arc in row_arcs(pool, letter, rows[letter]):
                pool.formula.add(arc)


def phases(solver, pool, key, matches=()):
    preferred = {lit for lit in (*assumptions(pool, key["q"], key["T"]), *matches)
                 if abs(lit) != TRUE}
    overridden = {abs(lit) for lit in preferred}
    solver.set_phases([lit for lit in pool.formula.phases if abs(lit) not in overridden]
                      + sorted(preferred, key=abs))


def check_prefix(pool, key):
    case = pool.case
    assert encrypt(case.crib, key["q"], key["T"], case.readers) == case.ciphertext


def reject_suffix(pool, traced, key, pushes, values):
    _, failure = traced.decode(key["T"], pushes)
    assert failure is not None
    literals = failure.literals(pool)
    assert all(lit in values for lit in literals) and FALSE not in literals
    with pool.formula.section("blocking"):
        pool.formula.add(*(-lit for lit in sorted(literals) if lit != TRUE))
    return len(literals)


class Deadline(Exception):
    """The owned search reached its awake deadline."""


@dataclass
class Search:
    args: argparse.Namespace
    began: float

    def __post_init__(self):
        self.stop = self.args.started + self.args.cap - 1.0

    def guard(self):
        assert os.getppid() == self.args.parent
        if awake() >= self.stop:
            raise Deadline


def exact(args):
    path, out = args.packet, args.output
    limit_reads([path, args.root, args.proposal, args.bridge, args.freeze, out,
                 out.with_suffix(".json.tmp")])
    search = Search(args, awake())
    packet = read(path)
    key_guess = read(args.proposal)
    frozen = read(args.freeze)
    crop = prefix_case(load_case(path))
    traced = Replay(packet)
    counts = dict(prefix_models=0, suffix_clauses=0, suffix_clause_cells=0)
    certificate = None
    pinned = frequency(packet)[0][:args.width] if args.arm == "P" else []
    last = float("-inf")
    with Cadical300() as solver:
        pool, types = stock(solver, crop, read(args.root))
        base = pool.formula.counts()
        build_s = awake() - search.began
        ordered = None
        matches = []
        if pool.names is not None:
            if args.arm == "R":
                matches = restrict_radius(pool, key_guess["T"], args.width)
            elif args.arm == "P":
                pin_rows(pool, key_guess["T"], pinned)
            elif args.arm == "ordered":
                ordered = ordered_frontier(solver, pool, types, frozen["split"],
                                           key_guess, args.width, search.guard)
            phases(solver, pool, key_guess, matches)

        def snapshot(status, force=True):
            nonlocal last
            if force or awake() - last >= 10:
                last = awake()
                write(out, dict(status=status, arm=args.arm, width=args.width, pins=pinned,
                                elapsed=last-args.started, build_seconds=build_s, cnf=base,
                                restricted_cnf=pool.formula.counts(), sat=solver.accum_stats(),
                                certificate=certificate, ordered=ordered, **counts))

        snapshot("RUNNING")
        if pool.names is None:
            snapshot("BASE_ROOT_UNSAT")
            return
        values = model_values(solver)
        try:
            if ordered is None:
                cubes = [()]
            else:
                cubes = [tuple(cube) for cube in ordered["cubes"]]
            with timed_solver(solver, args.bridge) as (deadline, timed_out):
                for cube in cubes:
                    while True:
                        search.guard()
                        deadline(search.stop)
                        solver.conf_budget(4096)
                        solver.dec_budget(max(12000, 2*pool.formula.variables))
                        found = solver.solve_limited(assumptions=list(cube))
                        if timed_out():
                            raise Deadline
                        if found is False:
                            if ordered is not None:
                                ordered["closed"] += 1
                            break
                        if found is True:
                            counts["prefix_models"] += 1
                            key, pushes, text = extract(pool, packet, values)
                            check_prefix(pool, key)
                            if args.arm == "R":
                                assert sum(a != b for a, b in zip(key["T"], key_guess["T"], strict=True)) <= args.width
                            assert all(key["T"][j] == key_guess["T"][j] for j in pinned)
                            if text is not None:
                                key["plaintext"] = text
                                replay(packet, key, "L1249")
                                certificate = dict(witness=key, seconds=awake()-args.started)
                                snapshot("REPLAY")
                                return
                            width = reject_suffix(pool, traced, key, pushes, values)
                            counts["suffix_clauses"] += 1
                            counts["suffix_clause_cells"] += width
                        snapshot("RUNNING", force=False)
        except Deadline:
            snapshot("TIME_CAP")
            return
        snapshot("RESTRICTED_EXHAUSTED")


def ordered_frontier(solver, pool, types, split, proposal, lane, guard):
    """Cover the archived terminal piece with two disjoint ordered work lists."""
    partition = Partition(solver, pool, types, split, guard)
    partition.partition()
    root = partition.pieces[(0,)]
    partition.partition(root)
    piece = partition.pieces[(0, 1)]
    assert piece.status == "open"
    options = []
    with pool.formula.section("ranked_long_job"):
        for letter in proposal["frequent"][:4]:
            rows = proposal["ranks"][letter]["top"]
            options = [row_match(pool.formula, row_arcs(pool, letter, row["row"]))
                       for row in rows[:3]]
            options = [lit for lit in options if abs(lit) != TRUE]
            if options:
                break
    assert options
    cubes = [piece.literals + (lit,) for lit in options]
    cubes.append(piece.literals + tuple(-lit for lit in options))
    return dict(piece=list(piece.path), piece_literals=list(piece.literals), letter=letter,
                lane=lane, possible_ranked_choices=len(options), cubes=cubes[lane::2], closed=0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    proposal = modes.add_parser("smooth")
    proposal.add_argument("packet", type=Path)
    proposal.add_argument("output", type=Path)
    proposal.add_argument("seconds", type=float)
    finish = modes.add_parser("finish")
    for name in ("packet", "root", "proposal", "bridge", "freeze", "output"):
        finish.add_argument(name, type=Path)
    finish.add_argument("arm", choices=("R", "P", "ordered"))
    finish.add_argument("width", type=int)
    finish.add_argument("started", type=float)
    finish.add_argument("cap", type=float)
    finish.add_argument("parent", type=int)
    args = parser.parse_args()
    if args.mode == "smooth":
        limit_reads([args.packet, args.output, args.output.with_suffix(".json"),
                     args.output.with_suffix(".json.tmp")])
        smooth(args.packet, args.output, args.seconds)
    else:
        exact(args)
