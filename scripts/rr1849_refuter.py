"""Refute reader sites using same-glyph trajectories and shared move supports."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from time import process_time
import os

import pysolvers
from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical300, Minisat22, Solver

from cw1656_worker import timed_solver
from ft1578_runtime import awake

TRUE, FALSE = 1, -1
EXACT_GAP = 12
BRANCH_CPU = 4.9
NATIVE_OPTIONS = dict(seed=1849, inprocessing=0, lucky=0, walk=0, probe=0, elim=0,
                      subsume=0, vivify=0, ternary=0, decompose=0, transred=0,
                      factor=0, deduplicate=0)


class ReturnFormula:
    """A projection of a legal key onto reader sites and shared move rows."""

    def __init__(self, packet, fixed_sites):
        self.n, self.a = packet["n"], packet["a"]
        self.width = (self.n - 1).bit_length()
        self.top = 1
        self.cnf = [[TRUE]]
        self.sites = [self.onehot() for _ in range(self.a)]
        self.site_bits = {}
        self.move_bits = {}
        self.walks = {}
        self.tally = Counter()
        for x, p in fixed_sites.items():
            self.add(self.sites[x][p])
        for p in range(self.n):
            self.cardinality([choices[j] for choices in self.sites
                              for j in (p, (p + 1) % self.n)], 1)

        fixed_moves = dict(packet["moves"])
        fixed_moves.setdefault(0, list(range(self.n)))
        self.factors, self.supports = [], []
        for x in range(self.a):
            if x in fixed_moves:
                row = fixed_moves[x]
                inverse = [row.index(p) for p in range(self.n)]
                self.factors.append(None)
                self.supports.append(tuple(TRUE if i != p else FALSE for p, i in enumerate(inverse)))
            else:
                self.variable_move()
        self.fixed_maps = {x: tuple(row.index(p) for p in range(self.n))
                           for x, row in fixed_moves.items()}
        self.returns(packet)

    def fresh(self):
        self.top += 1
        return self.top

    def add(self, *lits):
        if TRUE in lits:
            return
        unique = dict.fromkeys(x for x in lits if x != FALSE)
        if not any(-x in unique for x in unique):
            self.cnf.append(list(unique))

    def cardinality(self, lits, bound):
        enc = CardEnc.atmost(lits, bound=bound, top_id=self.top, encoding=EncType.seqcounter)
        self.cnf.extend(enc.clauses)
        self.top = max(self.top, enc.nv)

    def onehot(self):
        choices = tuple(self.fresh() for _ in range(self.n))
        self.add(*choices)
        self.cardinality(choices, 1)
        return choices

    def either(self, *lits):
        unique = tuple(dict.fromkeys(x for x in lits if x != FALSE))
        if not unique:
            return FALSE
        if TRUE in unique or any(-x in unique for x in unique):
            return TRUE
        if len(unique) == 1:
            return unique[0]
        out = self.fresh()
        self.add(-out, *unique)
        for x in unique:
            self.add(out, -x)
        return out

    def equal(self, x, y):
        if x == y:
            return TRUE
        if x == -y:
            return FALSE
        if abs(x) == TRUE:
            return x * y
        if abs(y) == TRUE:
            return y * x
        same = self.fresh()
        self.add(-same, -x, y)
        self.add(-same, x, -y)
        self.add(same, x, y)
        self.add(same, -x, -y)
        return same

    def implies_equal(self, guard, left, right):
        for x, y in zip(left, right, strict=True):
            self.add(-guard, -x, y)
            self.add(-guard, x, -y)

    def less(self, guard, left, right):
        smaller = FALSE
        for a, b in zip(left, right, strict=True):
            smaller = self.either(smaller, b)
            self.add(-guard, -a, -smaller)

    def variable_move(self):
        active = self.fresh()
        factors = tuple(self.onehot() for _ in range(4))
        a, b, c, d = factors
        for endpoint in factors:
            self.add(active, endpoint[0])
        self.less(active, a, b)
        self.less(active, c, d)
        self.less(active, b, d)
        support = tuple(self.fresh() for _ in range(self.n))
        for i, lit in enumerate(support):
            at = [endpoint[i] for endpoint in factors]
            self.add(-lit, active)
            self.add(-lit, *at)
            for x in at:
                self.add(-active, -x, lit)
        self.cardinality(support, 4)
        self.factors.append(factors)
        self.supports.append(support)

    def bits(self, choices, codes):
        return tuple(self.either(*(lit for lit, value in zip(choices, codes, strict=True)
                                   if value & (1 << bit))) for bit in range(self.width))

    def shift(self, offset):
        return [(p + offset) % self.n for p in range(self.n)]

    def site(self, x, offset):
        key = x, offset % self.n
        if key not in self.site_bits:
            self.site_bits[key] = self.bits(self.sites[x], self.shift(offset))
        return self.site_bits[key]

    def endpoints(self, x, offset):
        key = x, offset % self.n
        if key not in self.move_bits:
            codes = self.shift(offset)
            self.move_bits[key] = tuple(self.bits(ep, codes) for ep in self.factors[x])
        return self.move_bits[key]

    def same(self, left, right):
        return -self.either(*(-self.equal(x, y) for x, y in zip(left, right, strict=True)))

    def swap(self, position, left, right):
        at_left, at_right = self.same(position, left), self.same(position, right)
        output = tuple(self.fresh() for _ in range(self.width))
        self.implies_equal(at_left, output, right)
        self.implies_equal(at_right, output, left)
        self.implies_equal(-self.either(at_left, at_right), output, position)
        return output

    def walk(self, x, initial, moves, reverse=False):
        if not moves:
            return self.site(x, initial)
        key = x, initial, moves, reverse
        if key not in self.walks:
            previous = self.walk(x, initial, moves[:-1], reverse)
            letter = moves[-1]
            offset = initial - len(moves) + 1 if reverse else initial + len(moves)
            if self.factors[letter] is not None:
                a, b, c, d = self.endpoints(letter, offset)
                p, q, r, s = (c, d, a, b) if reverse else (a, b, c, d)
                result = self.swap(self.swap(previous, p, q), r, s)
            else:
                result = self.fixed_step(previous, letter, offset, reverse=reverse)
            self.walks[key] = result
        return self.walks[key]

    def code(self, value):
        return tuple(TRUE if value & (1 << bit) else FALSE for bit in range(self.width))

    def returns(self, packet):
        patterns = {}
        for m, (text, glyphs) in enumerate(zip(packet["crib"], packet["ciphertext"], strict=True)):
            seen = defaultdict(list)
            for t, (x, glyph) in enumerate(zip(text, glyphs, strict=True)):
                if x is None:
                    seen.clear()
                    continue
                for s in seen[glyph]:
                    pattern = x, tuple(text[s:t])
                    patterns.setdefault(pattern, (m, s, t))
                    self.tally["pairs"] += 1
                seen[glyph].append(t)
        for x, word in patterns:
            start = word[0]
            g = len(word)
            for p in range(self.n):
                forward = (p - g) % self.n
                touches = [self.supports[xi][(p - j) % self.n]
                           for j, xi in enumerate(word, 1)]
                self.add(-self.sites[start][p], self.sites[x][forward], *touches)

                backward = (p + g) % self.n
                touches = [self.supports[xi][(p + g - j) % self.n]
                           for j, xi in enumerate(word, 1)]
                self.add(-self.sites[x][p], self.sites[start][backward], *touches)
            if g <= EXACT_GAP:
                # Join the two exact routes at a midpoint in the same rotating frame.
                # Forward coordinates start at clock 0. Reverse coordinates start
                # at clock g and must use that same origin for all swaps.
                mid = (g + 1) // 2
                left = self.walk(start, 0, word[:mid])
                # Right half has a separate expression cache keyed by the initial offset.
                right = self.walk(x, g, word[mid:][::-1], reverse=True)
                self.implies_equal(TRUE, left, right)
                self.tally["exact"] += 1
        self.tally["patterns"] = len(patterns)

    def fixed_step(self, previous, letter, offset, *, reverse=False):
        mapping = self.fixed_maps[letter]
        if all(p == q for p, q in enumerate(mapping)):
            return previous
        if reverse:
            mapping = tuple(mapping.index(p) for p in range(self.n))
        output = tuple(self.fresh() for _ in range(self.width))
        for old, new in enumerate(mapping):
            guard = self.same(previous, self.code((old + offset) % self.n))
            self.implies_equal(guard, output, self.code((new + offset) % self.n))
        return output

    def assumptions(self, partial):
        if any(not 0 <= x < self.a or not 0 <= p < self.n for x, p in partial.items()):
            raise ValueError("Site assignment outside the declared alphabet or deck")
        return [self.sites[x][p] for x, p in sorted(partial.items())]

    def physical_pins(self, key):
        from fs1795_reader import corners

        pins = self.assumptions(dict(enumerate(key["sites"])))
        for row, factors in zip(key["T"], self.factors, strict=True):
            if factors is not None:
                pins.extend(ep[p] for ep, p in zip(factors, corners(row), strict=True))
        return pins

    def fingerprint(self):
        digest = sha256()
        for clause in self.cnf:
            digest.update((" ".join(map(str, clause)) + " 0\n").encode("ascii"))
        return dict(variables=self.top, clauses=len(self.cnf), sha256=digest.hexdigest(),
                    **self.tally)


class ReturnProbe:
    """Incremental bounded SAT and independently checked RUP certificates."""

    def __init__(self, formula, bridge, stop, proof_stream=None):
        self.formula, self.bridge, self.stop = formula, bridge, stop
        self.proof_stream = proof_stream
        self.offset = self.additions = 0
        self.prover = Cadical300(with_proof=True)
        self.prover.configure(NATIVE_OPTIONS)
        self.prover.append_formula(formula.cnf)
        self.checker = Minisat22(bootstrap_with=formula.cnf)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.checker.delete()
        self.prover.delete()

    def sync(self):
        pysolvers.flushpr(self.prover.prfp)
        fd = self.prover.prfile.fileno()
        current = os.fstat(fd).st_size
        assert current >= self.offset
        block = os.pread(fd, current - self.offset, self.offset)
        for line in Solver._proof_bin2text(block):
            if line.startswith("d "):
                continue  # RUP remains valid in the stronger database.
            clause = [int(x) for x in line.split()[:-1]]
            if self.checker.propagate(assumptions=[-x for x in clause])[0]:
                raise ValueError(f"Proof addition {self.additions + 1} failed RUP")
            self.checker.add_clause(clause)
            if self.proof_stream is not None:
                self.proof_stream.write(line + "\n")
            self.additions += 1
        self.offset = current

    def check(self, partial, *, propagation_only=False):
        start = process_time()
        if awake() >= self.stop:
            raise TimeoutError("Step 1849 awake-time limit reached")
        pins = self.formula.assumptions(partial)
        certificate = None
        if not self.checker.propagate(assumptions=pins)[0]:
            detail = "propagation"
        elif propagation_only:
            detail = "propagation-open"
        else:
            with timed_solver(self.prover, self.bridge) as (timer, _):
                timer(min(self.stop, awake() + BRANCH_CPU))
                verdict = self.prover.solve_limited(assumptions=pins)
            if verdict is False:
                self.sync()
                if self.checker.propagate(assumptions=pins)[0]:
                    raise ValueError("Proof did not certify the queried assumptions")
                detail = "proved-unsat"
            else:
                detail = "relaxation-sat" if verdict else "cap"
        if detail in ("propagation", "proved-unsat"):
            certificate = dict(assumptions=pins, rup_additions=self.additions)
        return dict(partial=sorted(partial.items()), status="REFUTED" if certificate else "SURVIVES",
                    detail=detail, certificate=certificate,
                    cpu_seconds=round(process_time() - start, 8))
