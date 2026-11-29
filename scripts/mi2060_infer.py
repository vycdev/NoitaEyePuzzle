"""Infer puzzle moves from a masked reset, glyph bodies and an optional space site."""

from hashlib import sha256
from time import process_time

from pysat.card import CardEnc, ITotalizer
from pysat.formula import CNF, IDPool
from pysat.solvers import Solver

LOOKAHEAD = 16
SOLVER = "cadical195"
CONFLICTS = 3500
FULL_SCORE_CELLS = 54


def inverse(row):
    result = [0] * len(row)
    for i, j in enumerate(row):
        result[j] = i
    return result


class FirstSpace:
    """SAT relaxation: read through the first space, then at most one word."""

    def __init__(self, deck, bodies, space, count, max_width, lookahead=LOOKAHEAD):
        self.n = n = len(deck)
        self.deck, self.bodies, self.space = deck, bodies, space
        self.ids, self.cnf = IDPool(), CNF()
        self.yes = yes = self.ids.id()
        self.cnf.append([yes])
        self.bank = [self.ids.id() for _ in deck]
        self.add(self.bank[space])
        for i in range(n):
            self.add(-self.bank[i], -self.bank[(i + 1) % n])
        bank = CardEnc.equals(self.bank, count, vpool=self.ids)
        self.cnf.extend(bank.clauses)
        self.push = [[self.ids.id() for _ in deck] for _ in deck]
        for i, row in enumerate(self.push):
            self.one(row)
            self.one([other[i] for other in self.push])
            # No consecutive spaces, for every reader and every deck state.
            self.add(-self.push[(space - 1) % n][i], -self.bank[i])
        known = {g: i for i, g in enumerate(deck) if g >= 0}
        holes = [i for i, g in enumerate(deck) if g < 0]
        self.placement = {
            g: {known[g]: yes} if g in known else {i: self.ids.id() for i in holes}
            for g in range(n)
        }
        missing = [poss for poss in self.placement.values() if len(poss) and yes not in poss.values()]
        for poss in missing:
            self.one(list(poss.values()))
        for i in holes:
            self.one([poss[i] for poss in missing])
        self.dest = {}
        self.gates = {}
        self.modeled_clock_counts = []
        self.prefixes = {}
        for body in bodies:
            for t in range(min(len(body), FULL_SCORE_CELLS)):
                path = tuple(body[:t + 1])
                self.prefixes.setdefault(path, len(self.prefixes))
            self.first_space(body, lookahead)
        fixed = [-self.push[i][i] for i in range(n)]
        with ITotalizer(lits=fixed, ubound=max_width, top_id=self.ids.top) as widths:
            self.cnf.extend(widths.cnf.clauses)
            self.width_bits = list(widths.rhs)
            top = widths.top_id
        with ITotalizer(lits=[-x for x in fixed], ubound=n - 2, top_id=top) as fixed_sites:
            self.cnf.extend(fixed_sites.cnf.clauses)
            self.fixed_bits = list(fixed_sites.rhs)

    def add(self, *lits):
        if self.yes in lits:
            return
        self.cnf.append([lit for lit in lits if lit != -self.yes])

    def one(self, row):
        self.cnf.extend(CardEnc.equals(row, 1, vpool=self.ids).clauses)

    def both(self, a, b):
        if a == self.yes:
            return b
        if b == self.yes or a == b:
            return a
        if a == -self.yes or b == -self.yes or a == -b:
            return -self.yes
        pair = tuple(sorted((a, b)))
        if pair not in self.gates:
            c = self.ids.id()
            self.add(-c, a)
            self.add(-c, b)
            self.add(c, -a, -b)
            self.gates[pair] = c
        return self.gates[pair]

    def destination(self, f, glyph):
        key = (f % self.n, glyph)
        if key not in self.dest:
            placement = self.placement[glyph]
            if len(placement) == 1:
                origin = next(iter(placement))
                self.dest[key] = self.push[(origin - f - 1) % self.n]
            else:
                values = [self.ids.id() for _ in self.bank]
                self.one(values)
                for origin, lit in placement.items():
                    row = self.push[(origin - f - 1) % self.n]
                    for d, edge in enumerate(row):
                        self.add(-lit, -edge, values[d])
                self.dest[key] = values
        return self.dest[key]

    def first_space(self, body, lookahead):
        active = self.yes
        clocks = 0
        for t, glyph in enumerate(body):
            placement = self.placement[glyph]
            for origin, lit in placement.items():
                site = (origin - t) % self.n
                self.add(-active, -lit, self.bank[site])
            hit = placement.get((self.space + t) % self.n, -self.yes)
            if hit == -self.yes:
                continue
            clocks += 1
            post = self.both(active, hit)
            for u in range(t + 1, min(t + 1 + lookahead, len(body))):
                destinations = self.destination(t, body[u])
                for slot, lit in enumerate(destinations):
                    site = (slot + t + 1 - u) % self.n
                    self.add(-post, -lit, self.bank[site])
                second = destinations[(self.space + u - t - 1) % self.n]
                post = self.both(post, -second)
                if post == -self.yes:
                    break
            active = self.both(active, -hit)
            if active == -self.yes:
                break
        self.modeled_clock_counts.append(clocks)

    def width(self, value):
        return [-self.width_bits[value], -self.fixed_bits[self.n - value]]

    def unpack(self, model):
        truth = {x for x in model if x > 0}
        push = [next(d for d, lit in enumerate(row) if lit in truth) for row in self.push]
        position = [
            next(p for p, lit in row.items() if lit in truth)
            for row in self.placement.values()
        ]
        bank = {p for p, lit in enumerate(self.bank) if lit in truth}
        return push, position, bank

    def score(self, push, position, bank):
        """Continue reading before binding and learn one implied clause per body."""
        n, space = self.n, self.space
        reached, depths, cuts = set(), [], set()
        for body in self.bodies:
            space_clocks, deps, depth = [], set(), 0
            for t, glyph in enumerate(body[:FULL_SCORE_CELLS]):
                p = position[glyph]
                lit = self.placement[glyph][p]
                if lit != self.yes:
                    deps.add(lit)
                for f in space_clocks:
                    source = (p - f - 1) % n
                    d = push[source]
                    deps.add(self.push[source][d])
                    p = (d + f + 1) % n
                site = (p - t) % n
                if site not in bank:
                    cuts.add(tuple([*sorted(-x for x in deps), self.bank[site]]))
                    break
                depth += 1
                reached.add(self.prefixes[tuple(body[:t + 1])])
                if site == space:
                    space_clocks.append(t)
            depths.append(depth)
        return [len(reached), min(depths), sum(depths)], sorted(cuts), depths


def infer(deck, bodies, space, readers, widths, limit, max_candidates, seed):
    """Enumerate move decisions before the binder sees any candidate."""
    began = process_time()
    candidates, counts = [], {}
    model = FirstSpace(deck, bodies, space, readers, max(widths))
    setup = process_time() - began
    learned = set()
    unsat = set()
    attempts, timeouts = 0, 0
    # Interleave widths so ambiguity at one size cannot consume the whole list.
    wheel = list(widths)
    offset = seed % len(wheel)
    wheel = wheel[offset:] + wheel[:offset]
    with Solver(name=SOLVER, bootstrap_with=model.cnf.clauses) as sat:
        while (len(candidates) < max_candidates and process_time() - began < limit
               and len(unsat) < len(wheel)):
            width = wheel[attempts % len(wheel)]
            attempts += 1
            if width in unsat:
                continue
            sat.conf_budget(CONFLICTS)
            result = sat.solve_limited(assumptions=model.width(width))
            if result is None:
                timeouts += 1
                continue
            if result is False:
                unsat.add(width)
                continue
            push, position, bank = model.unpack(sat.get_model())
            score, cuts, depths = model.score(push, position, bank)
            for clause in cuts:
                if clause not in learned:
                    learned.add(clause)
                    sat.add_clause(list(clause))
            # This is a list deduplication clause, never evidence against a move.
            sat.add_clause([-model.push[i][j] for i, j in enumerate(push)])
            assert sum(i != j for i, j in enumerate(push)) == width
            row = inverse(push)
            tie = sha256(bytes(row) + seed.to_bytes(8, "big")).hexdigest()[:16]
            candidates.append(dict(row=row, score=score, depths=depths, size=width,
                                   space=space, tie=tie))
            counts[width] = counts.get(width, 0) + 1
        stats = sat.accum_stats()
    candidates.sort(key=lambda x: (*x["score"], x["tie"]), reverse=True)
    return candidates, dict(cpu_s=process_time() - began, setup_cpu_s=setup,
                            attempts=attempts, timeouts=timeouts, exhausted_sizes=sorted(unsat),
                            widths_emitted=counts, implied_suffix_clauses=len(learned),
                            modeled_first_clock_counts=model.modeled_clock_counts,
                            initial_clauses=len(model.cnf.clauses), sat_stats=stats)
