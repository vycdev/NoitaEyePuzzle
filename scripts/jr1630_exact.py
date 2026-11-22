"""Exact finite encoding and independently checked exclusion certificates."""

from itertools import combinations

from jr1630_model import Witness, endpoints, positions

CONFLICT_BUDGET = 1600


class Formula:
    def __init__(self, n):
        self.n = n
        self.bits = (n - 1).bit_length()
        self.variables = 0
        self.clauses = []
        self.true = self.new()
        self.add(self.true)

    def new(self):
        self.variables += 1
        return self.variables

    def add(self, *clause):
        self.clauses.append(clause)

    def vector(self):
        return tuple(self.new() for _ in range(self.bits))

    def equal(self, first, second):
        same = [self.same_bit(a, b) for a, b in zip(first, second, strict=True)]
        return self.all_true(same)

    def same_bit(self, a, b):
        out = self.new()
        self.add(-out, -a, b)
        self.add(-out, a, -b)
        self.add(out, a, b)
        self.add(out, -a, -b)
        return out

    def all_true(self, terms):
        out = self.new()
        self.add(out, *(-term for term in terms))
        for term in terms:
            self.add(-out, term)
        return out

    def implies_equal(self, guards, first, second):
        for a, b in zip(first, second, strict=True):
            if a == b:
                continue
            self.add(*guards, -a, b)
            self.add(*guards, a, -b)

    def const(self, value):
        return tuple(self.true if value & (1 << i) else -self.true for i in range(self.bits))

    def in_bounds(self, value):
        for invalid in range(self.n, 1 << self.bits):
            self.add(*(-a if b == self.true else a for a, b in zip(value, self.const(invalid), strict=True)))

    def one(self, choices):
        self.add(*choices)
        for a, b in combinations(choices, 2):
            self.add(-a, -b)

    def advance(self, value):
        is_zero = self.all_true([-bit for bit in value])
        borrow = self.true
        advanced = self.vector()
        for index, bit in enumerate(value):
            bit_minus_borrow = -self.same_bit(bit, borrow)
            self.implies_equal((is_zero,), (advanced[index],), (bit_minus_borrow,))
            borrow = self.all_true((borrow, -bit))
        self.implies_equal((-is_zero,), advanced, self.const(self.n - 1))
        return advanced

    def apply_row(self, value, sources, targets):
        hits = [self.equal(value, source) for source in sources]
        moved = self.vector()
        self.implies_equal(tuple(hits), moved, value)
        for hit, target in zip(hits, targets, strict=True):
            self.implies_equal((-hit,), moved, target)
        return moved

    def row(self, width, reader, readers):
        # Any permutation moving at most width sites extends by padding its support
        # with fixed sites. Conversely all mapped sites stay in that support.
        sources = tuple(self.vector() for _ in range(width))
        targets = tuple(self.vector() for _ in range(width))
        for source in sources:
            self.in_bounds(source)
        for first, second in combinations(sources, 2):
            self.add(-self.equal(first, second))
        column = [[] for _ in sources]
        for target in targets:
            matches = [self.equal(source, target) for source in sources]
            self.add(*matches)
            for col, match in zip(column, matches, strict=True):
                col.append(match)
        for matches in column:
            self.one(matches)
        landing = self.apply_row(self.const((reader - 1) % self.n), sources, targets)
        for forbidden in readers:
            self.add(-self.equal(landing, self.const(forbidden)))
        return sources, targets


def encode(n, readers, width, motif, mask, check):
    """Track only observed cards. Every other physical card can fill a spare slot."""
    geometry, pattern = motif
    times = positions(geometry)
    span = times[-1] + 1
    assert 0 <= width <= n and len(set(readers)) == len(readers)
    observed = dict(zip(times, pattern, strict=True))
    glyphs = max(pattern) + 1
    f = Formula(n)
    rows = [f.row(width, reader, readers) for reader in readers]
    letters = [tuple(f.new() for _ in readers) for _ in range(span)]
    for choices in letters:
        f.one(choices)
    for bit, (a, b) in enumerate(endpoints(geometry)):
        if mask & (1 << bit):
            f.implies_equal((), letters[a], letters[b])
        else:
            for p, q in zip(letters[a], letters[b], strict=True):
                f.add(-p, -q)
    starts = current = tuple(f.vector() for _ in range(glyphs))
    for value in starts:
        f.in_bounds(value)
    for first, second in combinations(starts, 2):
        f.add(-f.equal(first, second))
    for t, choices in enumerate(letters):
        check()
        if t in observed:
            for choice, site in zip(choices, readers, strict=True):
                f.implies_equal((-choice,), current[observed[t]], f.const(site))
        if t == span - 1 or not width:
            if t < span - 1:
                current = tuple(f.advance(value) for value in current)
            continue
        sources = tuple(f.vector() for _ in range(width))
        targets = tuple(f.vector() for _ in range(width))
        for choice, (src, dst) in zip(choices, rows, strict=True):
            for combined, individual in zip(sources + targets, src + dst, strict=True):
                f.implies_equal((-choice,), combined, individual)
        current = tuple(f.apply_row(f.advance(value), sources, targets) for value in current)
    return f, starts, letters, rows


def decode(n, artifacts, signed_model):
    _, starts, letters, rows = artifacts
    on = {literal for literal in signed_model if literal > 0}

    def value(bits):
        return sum((bit in on) << i for i, bit in enumerate(bits))

    used = {value(bits): glyph for glyph, bits in enumerate(starts)}
    extras = iter(range(len(used), n))
    reset = tuple(used[site] if site in used else next(extras) for site in range(n))
    path = tuple(next(i for i, literal in enumerate(choices) if literal in on) for choices in letters)
    moves = tuple(tuple(sorted((value(u), value(v)) for u, v in zip(src, dst, strict=True)
                               if value(u) != value(v))) for src, dst in rows)
    return Witness(reset, path, moves)


def check_proof(clauses, proof, max_var, check):
    """Verify every addition by independent unit propagation. Keep deleted clauses."""
    from pysat.solvers import Minisat22

    with Minisat22(bootstrap_with=clauses) as checker:
        for line in proof:
            check()
            tokens = line.split()
            if tokens and tokens[0] == "d":
                continue
            clause = tuple(map(int, tokens))
            if not clause or clause[-1] != 0 or 0 in clause[:-1] or any(abs(lit) > max_var for lit in clause):
                return False
            candidate = tuple(dict.fromkeys(clause[:-1]))
            if not any(-lit in candidate for lit in candidate):
                consistent, _ = checker.propagate(assumptions=[-lit for lit in candidate])
                if consistent:
                    return False
            if not candidate:
                return True
            checker.add_clause(candidate)
    return False


def solve(n, readers, width, motif, mask, check, *, limited=True, certify=True):
    from pysat.solvers import Glucose4

    artifacts = encode(n, readers, width, motif, mask, check)
    f = artifacts[0]
    with Glucose4(bootstrap_with=f.clauses, with_proof=certify) as solver:
        check()
        if limited:
            solver.conf_budget(CONFLICT_BUDGET)
            status = solver.solve_limited()
        else:
            status = solver.solve()
        check()
        if status is True:
            return "FEASIBLE", decode(n, artifacts, solver.get_model())
        if status is None:
            return "CONFLICT_CAP", None
        if not certify:
            return "UNSAT", None
        proof = solver.get_proof() or ["0"]
    if not check_proof(f.clauses, proof, f.variables, check):
        return "UNCHECKED_EXCLUSION", None
    return "VERIFIED_EXCLUSION", dict(clauses=f.clauses, variables=f.variables, proof=proof)
