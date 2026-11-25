"""Exact, row-led SAT search for synthetic L1249 practice puzzles."""
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
from time import process_time
import sys

from pysat.card import CardEnc, EncType
from pysat.engines import Propagator
from pysat.solvers import Solver

import ft1578_runtime as rt
import zr1750_data as data
from zr1750_budget import bank_sizes


class SearchLimit(Exception):
    pass


class RowDecisions(Propagator):
    """Choose the most reduced unresolved move bank before deciding reset facts."""

    def __init__(self, banks):
        super().__init__()
        self.banks = banks
        self.owner = {lit: x for x, bank in enumerate(banks) for lit in bank}
        self.remaining = [len(bank) for bank in banks]
        self.chosen = [0] * len(banks)
        self.values = {}
        self.trail = [[]]
        self.attempts = Counter()

    def on_assignment(self, lit, fixed=False):
        var = abs(lit)
        if var in self.values:
            assert self.values[var] == lit
            return
        x = self.owner[var]
        self.values[var] = lit
        if lit > 0:
            self.chosen[x] += 1
        else:
            self.remaining[x] -= 1
        self.trail[0 if fixed else -1].append(lit)

    def on_new_level(self):
        self.trail.append([])

    def on_backtrack(self, to):
        while len(self.trail) > to + 1:
            for lit in self.trail.pop():
                x = self.owner[abs(lit)]
                del self.values[abs(lit)]
                if lit > 0:
                    self.chosen[x] -= 1
                else:
                    self.remaining[x] += 1

    def decide(self):
        eligible = (i for i, size in enumerate(self.remaining) if size > 1 and not self.chosen[i])
        x = min(eligible, key=lambda i: (self.remaining[i] / len(self.banks[i]),
                                        self.remaining[i], i), default=None)
        if x is None:
            return 0
        self.attempts[x] += 1
        return next(lit for lit in self.banks[x] if lit not in self.values)

    def check_model(self, _model):
        return True

    def has_clause(self):
        return False


class Formula:
    # This retains the public 1750 catalogue/index order for portable key records.
    def __init__(self, solver, packet, crib, mode, tick):
        self.solver, self.tick, self.mode = solver, tick, mode
        self.n, self.sites = packet["n"], packet["sites"]
        self.glyphs = packet["ciphertext"]
        self.crib = crib
        self.tally = 0
        if sum(bank_sizes(self.n, self.sites)) * self.n > 4_000_000:
            raise SearchLimit("catalogue_guard")
        self.banks = data.catalogues(self.n, tuple(self.sites))
        self.serial = 0
        self.selectors = [self.new(len(bank)) for bank in self.banks]
        self.maps = []
        self.parks = []
        for site, bank, selectors in zip(self.sites, self.banks, self.selectors, strict=True):
            self.tick()
            self.one(selectors)
            actions = [[[] for _ in range(self.n)] for _ in range(self.n)]
            for row, selector in zip(bank, selectors, strict=True):
                for dst, src in enumerate(row):
                    actions[dst][(src + 1) % self.n].append(selector)
            self.maps.append([self.channel(actions[dst], selectors) for dst in range(self.n)])
            self.parks.append([arc[site] for arc in self.maps[-1]])
        self.holes = tuple(i for i in range(self.n) if i not in self.sites)
        self.states = {(): self.state(reset=True)}
        self.reads = {}
        self.linked = set()
        self.depths = [0] * len(self.glyphs)

    def new(self, count=1):
        block = tuple(range(self.serial + 1, self.serial + count + 1))
        self.serial += count
        return block

    def add(self, clause):
        self.solver.add_clause(clause)
        self.tally += 1

    def one(self, items):
        self.add(items)
        if len(items) <= 12:
            for left, right in combinations(items, 2):
                self.add((-left, -right))
        else:
            formula = CardEnc.atmost(items, bound=1, top_id=self.serial, encoding=EncType.seqcounter)
            self.serial = max(self.serial, formula.nv)
            for clause in formula.clauses:
                self.add(clause)

    def channel(self, groups, all_members):
        result = []
        for members in groups:
            if not members:
                result.append(0)
            elif len(members) == len(all_members):
                result.append(all_members[0] if len(all_members) == 1 else True)
            elif len(members) == 1:
                result.append(members[0])
            else:
                bit, = self.new()
                for member in members:
                    self.add((-member, bit))
                self.add((-bit, *members))
                result.append(bit)
        return result

    def state(self, reset=False):
        if self.mode == "bit":
            return [self.new((self.n - 1).bit_length()) for _ in range(self.n)]
        deck = [self.new(self.n) for _ in range(self.n)]
        for slot in deck:
            self.one(slot)
        for column in zip(*deck, strict=True):
            self.one(column)
        return deck

    def at(self, deck, slot, glyph):
        if self.mode == "dual":
            return (deck[slot][glyph],)
        return tuple(bit if (glyph >> k) & 1 else -bit for k, bit in enumerate(deck[slot]))

    def link(self, parent, child, permitted):
        before, after = self.states[parent], self.states[child]
        # Channel each actual pull arc once per tick. The same row selectors
        # serve all ciphertext prefixes, including prefixes on different resets.
        for dst, next_slot in enumerate(after):
            groups = [[(read, self.maps[x][dst][src]) for x, read in permitted
                       if self.maps[x][dst][src]] for src in range(self.n)]
            possible = [src for src, group in enumerate(groups) if group]
            arcs = self.new(len(possible)) if len(possible) > 1 else (True,)
            if len(possible) > 1:
                self.one(arcs)
                for src, arc in zip(possible, arcs, strict=True):
                    for read, fact in groups[src]:
                        self.add((-read, arc) if fact is True else (-read, -fact, arc))
            for src, arc in zip(possible, arcs, strict=True):
                guard = () if arc is True else (-arc,)
                for old_bit, new_bit in zip(before[src], next_slot, strict=True):
                    self.add((*guard, -old_bit, new_bit))
                    self.add((*guard, old_bit, -new_bit))
        glyph = child[-1]
        for x, read in permitted:
            for hole in self.holes:
                fact = self.parks[x][hole]
                if fact:
                    for required in self.at(after, hole, glyph):
                        self.add((-read, required) if fact is True else (-read, -fact, required))

    def grow(self, limits):
        for m, target in enumerate(limits):
            body = self.glyphs[m]
            for t in range(self.depths[m], target):
                if not t % 8:
                    self.tick()
                prefix, child = tuple(body[:t]), tuple(body[:t+1])
                previous = self.states[prefix]
                glyph = body[t]
                if child not in self.reads:
                    literals = self.new(len(self.sites))
                    self.one(literals)
                    for x, read in enumerate(literals):
                        required = self.at(previous, self.sites[x], glyph)
                        for fact in required:
                            self.add((-read, fact))
                        self.add((read, *(-fact for fact in required)))
                    self.reads[child] = literals
                literals = self.reads[child]
                supplied = self.crib[m][t]
                if supplied is not None:
                    self.add((literals[supplied],))
                if child not in self.linked and t+1 < len(body):
                    self.states[child] = self.state()
                    # Always link all letters: another message may share this
                    # ciphertext prefix and add a different crib constraint.
                    self.link(prefix, child, tuple(enumerate(literals)))
                    self.linked.add(child)
            self.depths[m] = target

    def decode_model(self, model):
        positive = {lit for lit in model if lit > 0}
        indices = [next(i for i, lit in enumerate(row) if lit in positive) for row in self.selectors]
        reset = self.states[()]
        if self.mode == "bit":
            names = [sum(1 << k for k, lit in enumerate(slot) if lit in positive) for slot in reset]
        else:
            names = [next(g for g, lit in enumerate(slot) if lit in positive) for slot in reset]
        return indices, names

    def bind_reset(self):
        if self.mode == "bit":
            witnesses = [self.new(self.n) for _ in range(self.n)]
            for pos, values in enumerate(witnesses):
                self.one(values)
                for glyph, literal in enumerate(values):
                    for fact in self.at(self.states[()], pos, glyph):
                        self.add((-literal, fact))
            for values in zip(*witnesses, strict=True):
                self.one(values)


def first_failures(packet, crib, names, rows):
    n = packet["n"]
    sites = {slot: x for x, slot in enumerate(packet["sites"])}
    moves = [tuple((i + 1) % n for i in row) for row in rows]
    failures = {}
    for m, body in enumerate(packet["ciphertext"]):
        deck = names
        for t, glyph in enumerate(body):
            x = sites.get(deck.index(glyph))
            required = crib[m][t]
            if x is None or (required is not None and required != x):
                failures[m] = t
                break
            deck = [deck[i] for i in moves[x]]
    return failures


def solve(packet, crib, output, stats, cpu, awake, variant):
    rt.environment(stats.parent.parent / "cache")
    start, began = process_time(), rt.awake()
    result = dict(status="CAPPED", cap=None, keys=0, projections=0, refinements=0)
    fmt = data.key_format(packet)
    mode, policy = variant.split("/")
    formula = None
    decisions = None

    def tick():
        if process_time() - start >= cpu:
            raise SearchLimit("cpu")
        if rt.awake() - began >= awake:
            raise SearchLimit("awake")

    with Solver(name="cd195") as solver, output.open("wb") as stream:
        try:
            if not any(g == h for line in packet["ciphertext"] for g, h in zip(line, line[1:])):
                formula = Formula(solver, packet, crib, mode, tick)
                formula.bind_reset()
                if policy == "rows":
                    decisions = RowDecisions(formula.selectors)
                    solver.connect_propagator(decisions)
                    for literal in decisions.owner:
                        solver.observe(literal)
                limits = [min(len(line), max(14, max((t+1 for t, x in enumerate(known)
                                                       if x is not None), default=0)))
                          for line, known in zip(packet["ciphertext"], crib, strict=True)]
                formula.grow(limits)
                result["initial_formula_cpu_seconds"] = process_time() - start
                while True:
                    tick()
                    solver.conf_budget(128)
                    verdict = solver.solve_limited()
                    if verdict is None:
                        continue
                    if not verdict:
                        break
                    result["projections"] += 1
                    indices, names = formula.decode_model(solver.get_model())
                    rows = [bank[i] for bank, i in zip(formula.banks, indices, strict=True)]
                    failures = first_failures(packet, crib, names, rows)
                    if failures:
                        for m, t in failures.items():
                            assert t >= limits[m]
                            # Extend in blocks, retaining existing watches and nogoods.
                            limits[m] = min(len(packet["ciphertext"][m]), max(limits[m]+12, t+1))
                        formula.grow(limits)
                        result["refinements"] += 1
                        continue
                    if stream.tell() + fmt.size > 64 * 1024 * 1024:
                        raise SearchLimit("output")
                    stream.write(fmt.pack(*names, *indices))
                    result["keys"] += 1
                    reset_block = [-lit for position, g in enumerate(names)
                                   for lit in formula.at(formula.states[()], position, g)]
                    formula.add(reset_block + [-bank[i] for bank, i in
                                               zip(formula.selectors, indices, strict=True)])
            result["status"] = "COMPLETE"
        except SearchLimit as error:
            result["cap"] = str(error)
        result.update(solver.accum_stats())
        if formula is not None:
            result.update(variables=formula.serial, clauses=formula.tally, encoded_prefixes=formula.depths,
                          row_bank_sizes=list(map(len, formula.banks)))
        if decisions is not None:
            result["row_first_decisions"] = dict(sorted(decisions.attempts.items()))
    result.update(cpu_seconds=process_time()-start, awake_seconds=rt.awake()-began, variant=variant)
    rt.write(stats, result)


if __name__ == "__main__":
    packet, crib, output, stats, cpu, awake, variant = sys.argv[1:]
    packet = rt.read(packet)
    crib = [[None]*len(line) for line in packet["ciphertext"]] if crib == "-" else rt.read(crib)
    assert len(crib) == len(packet["ciphertext"]) and all(len(a) == len(b) for a, b in
                                                       zip(crib, packet["ciphertext"], strict=True))
    solve(packet, crib, Path(output), Path(stats), float(cpu), float(awake), variant)
