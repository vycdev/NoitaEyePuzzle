"""Exact Separator puzzle constraints with shared opening cells and lazy move clauses."""

from collections import defaultdict
from itertools import combinations

from pysat.card import CardEnc, EncType
from pysat.solvers import Solver


class Formula:
    """Send clauses directly to CDCL without retaining a Python CNF copy."""

    def __init__(self, solver, archive=None):
        self.solver = solver
        self.archive = archive
        self.variables = 0
        self.clauses = 0

    def new(self, count=1):
        first = self.variables + 1
        self.variables += count
        return first if count == 1 else tuple(range(first, first + count))

    def add(self, lits):
        self.solver.add_clause(lits)
        if self.archive is not None:
            self.archive.write(" ".join(map(str, lits)) + " 0\n")
        self.clauses += 1

    def exactly_one(self, lits):
        self.add(lits)
        if len(lits) < 10:
            for a, b in combinations(lits, 2):
                self.add([-a, -b])
        else:
            self.cardinality(lits, 1, equals=False)

    def cardinality(self, lits, count, *, equals=True):
        encode = CardEnc.equals if equals else CardEnc.atmost
        cnf = encode(lits, bound=count, top_id=self.variables, encoding=EncType.seqcounter)
        self.variables = max(self.variables, cnf.nv)
        for clause in cnf.clauses:
            self.add(clause)

    def equal_bits(self, left, right, guards):
        for a, b in zip(left, right, strict=True):
            if a != b:
                self.add([*guards, -a, b])
                self.add([*guards, a, -b])


def opening_tree(ciphertext):
    arcs = {}
    cells = []
    paths = []
    for line in ciphertext:
        parent = -1
        path = []
        for glyph in line:
            k = parent, glyph
            if k not in arcs:
                arcs[k] = len(cells)
                cells.append(k)
            parent = arcs[k]
            path.append(parent)
        paths.append(path)
    internal = {p for p, _ in cells if p != -1}
    return cells, paths, internal


def decode_root(reset_map, model):
    return [next(glyph for glyph, var in row.items() if model[var]) for row in reset_map]


class Separator:
    """Bits encode the glyph at each site and Boolean matrices encode both key permutations.

    A space node pulls from the advanced deck by the global move. Fixed arcs and
    ordinary transitions are eager. Other guarded bit equalities are generated
    as needed, against the same full formula. Any accepted assignment satisfies
    every omitted equality; UNSAT of a subset also proves UNSAT of the full model.
    """

    def __init__(self, case, archive=None):
        self.n = n = case["n"]
        self.width = width = case["width"]
        self.bits = (n - 1).bit_length()
        self.sites = tuple(case["sites"])
        self.cells, self.paths, internal = opening_tree(case["ciphertext"])
        self.solver = Solver(name="cadical195")
        self.f = f = Formula(self.solver, archive)
        self.moves = self.add_move(case["move"])
        self.root = self.new_deck()
        self.reset_map = []
        for slot in range(n):
            row = {glyph: f.new() for glyph in range(n)}
            self.reset_map.append(row)
            f.exactly_one(list(row.values()))
            for glyph, var in row.items():
                self.require_glyph(var, self.root[slot], glyph)
        for glyph in range(n):
            f.exactly_one([row[glyph] for row in self.reset_map])

        self.reads = []
        self.transitions = []
        self.grounded = defaultdict(set)
        after = {}
        depth = {-1: 0}
        for i, (parent, glyph) in enumerate(self.cells):
            depth[i] = 1 + depth[parent]
            deck = self.root if parent == -1 else after[parent]
            reads = [f.new() for _ in self.sites]
            self.reads.append(reads)
            f.exactly_one(reads)
            for var, site in zip(reads, self.sites, strict=True):
                self.require_glyph(var, deck[site], glyph)
            if i not in internal:
                continue
            space = reads[-1]
            base = deck[1:] + deck[:1]
            out = self.add_advance(base, space)
            after[i] = out
            self.transitions.append((i, space, base, out))
            if depth[i] <= 4 or n <= 17 and len(self.cells) <= 70:
                for dest, row in enumerate(self.moves):
                    for source, var in row.items():
                        if dest != source and var is not None:
                            f.equal_bits(base[source], out[dest], [-space, -var])
                            self.grounded[dest, source].add(i)
        self.add_short_read_relations()

    def add_short_read_relations(self):
        # Project short rotations and one-space paths directly onto the read
        # choices and key. These are consequences of the deck constraints.
        by_site = {p: a for a, p in enumerate(self.sites)}
        pairs = set()
        for path in self.paths:
            for t, left in enumerate(path):
                for j in range(t + 1, min(len(path), t + 9)):
                    segment = tuple(path[t:j])
                    right = path[j]
                    pair = segment, right
                    if pair in pairs:
                        continue
                    pairs.add(pair)
                    gap = j - t
                    spaces = [self.reads[i][-1] for i in segment]
                    repeats = self.cells[left][1] == self.cells[right][1]
                    for a, p in enumerate(self.sites[:-1]):
                        b = by_site.get((p - gap) % self.n)
                        guards = [-self.reads[left][a], *spaces[1:]]
                        if repeats:
                            self.f.add(guards if b is None else [*guards, self.reads[right][b]])
                        elif b is not None:
                            self.f.add([*guards, -self.reads[right][b]])
                    if repeats and gap <= 3:
                        self.add_one_space_repeat(left, right, spaces, gap)

    def add_one_space_repeat(self, left, right, spaces, gap):
        for h, trigger in enumerate(spaces):
            guards = [s if s != trigger else -s for s in spaces]
            labels = [len(self.sites) - 1] if h == 0 else range(len(self.sites) - 1)
            for a in labels:
                old = (self.sites[a] - h - 1) % self.n
                for b, p in enumerate(self.sites):
                    dest = (p + gap - h - 1) % self.n
                    row = self.moves[dest]
                    if old in row and row[old] is None:
                        continue
                    clause = [*guards, -self.reads[left][a], -self.reads[right][b]]
                    self.f.add(clause if old not in row else [*clause, row[old]])

    def require_glyph(self, var, bits, glyph):
        for i, bit in enumerate(bits):
            self.f.add([-var, bit if glyph >> i & 1 else -bit])

    def new_deck(self):
        return [self.f.new(self.bits) for _ in range(self.n)]

    def add_move(self, supplied):
        n, f = self.n, self.f
        fixed = dict(supplied)
        occupied = set(fixed.values())
        if len(fixed) != len(supplied) or len(fixed) != len(occupied):
            raise ValueError("Supplied move arcs must form an injective partial permutation")
        if not all(0 <= x < n and 0 <= y < n for x, y in supplied):
            raise ValueError("Move arc outside deck")
        forced = {x for x, y in supplied if x != y} | {y for x, y in supplied if x != y}
        remaining = self.width - sum(x != y for x, y in supplied)
        if remaining < 0:
            raise ValueError("Too many supplied move arcs")
        if remaining == 0:
            for x in range(n):
                fixed.setdefault(x, x)
            if len(set(fixed.values())) != n:
                raise ValueError("Supplied complete move has the wrong support")
            return [{fixed[x]: None} for x in range(n)]
        # Any observed non-diagonal arc requires both endpoints to be moved.
        arcs = [{fixed[x]: None} if x in fixed else
                {y: f.new() for y in range(n) if y not in occupied and (x != y or x not in forced)}
                for x in range(n)]
        for row in arcs:
            if None not in row.values():
                f.exactly_one(list(row.values()))
        for y in range(n):
            if y not in occupied:
                f.exactly_one([row[y] for row in arcs if y in row])
        optional_fixed = [row[x] for x, row in enumerate(arcs) if x not in fixed and x in row]
        fixed_count = sum(x == y for x, y in fixed.items())
        f.cardinality(optional_fixed, n - self.width - fixed_count)
        return arcs

    def add_advance(self, base, space):
        out = []
        for d, row in enumerate(self.moves):
            if row == {d: None}:
                out.append(base[d])
                continue
            cell = self.f.new(self.bits)
            self.f.equal_bits(cell, base[d], [space])
            if None in row.values():
                source = next(iter(row))
                self.f.equal_bits(cell, base[source], [-space])
            elif d in row:
                self.f.equal_bits(cell, base[d], [-space, -row[d]])
            out.append(cell)
        return out

    def extract(self, model):
        reset = decode_root(self.reset_map, model)
        move = [next(s for s, var in row.items() if var is None or model[var]) for row in self.moves]
        labels = [next(a for a, var in enumerate(row) if model[var]) for row in self.reads]
        plain = [[labels[j] for j in path] for path in self.paths]
        return reset, move, plain

    def complete(self, model, move, cut_log=None):
        """Ground a violated arc wherever the selected space transitions need it."""
        additions = defaultdict(list)
        for i, space, base, out in self.transitions:
            if not model[space]:
                continue
            for dest, source in enumerate(move):
                if dest == source or self.moves[dest][source] is None:
                    continue
                if all(model[a] == model[b] for a, b in zip(out[dest], base[source], strict=True)):
                    continue
                additions[dest, source].append((i, space, base[source], out[dest]))

        for (dest, source), cuts in additions.items():
            sites = self.grounded[dest, source]
            flag = self.moves[dest][source]
            for i, space, source_bits, dest_bits in cuts:
                assert i not in sites
                self.f.equal_bits(source_bits, dest_bits, [-space, -flag])
                sites.add(i)
                if cut_log is not None:
                    cut_log.write(f"{i} {dest} {source}\n")
        return sum(map(len, additions.values()))

    def physical_prefix(self, reset, move):
        """Count consecutive valid trie reads in a rejected relaxed key."""
        after = {-1: reset}
        prefix = 0
        last_clock = 0
        depths = {-1: 0}
        for i, (p, glyph) in enumerate(self.cells):
            if p not in after:
                continue
            deck = after[p]
            slot = deck.index(glyph)
            if slot not in self.sites:
                continue
            prefix += 1
            depth = depths[p] + 1
            last_clock = max(last_clock, depth)
            depths[i] = depth
            base = deck[1:] + deck[:1]
            after[i] = [base[s] for s in move] if slot == self.sites[-1] else base
        return prefix, last_clock

    def block_key(self, reset, move, observed=None):
        self.f.add([-self.reset_map[slot][glyph] for slot, glyph in enumerate(reset)
                    if observed is None or glyph in observed] +
                   [-row[source] for row, source in zip(self.moves, move, strict=True)
                    if row[source] is not None])

    def block_replay(self, plain):
        # A class comprises all keys yielding this exact named plaintext.
        block = {-self.reads[i][a] for path, line in zip(self.paths, plain, strict=True)
                 for i, a in zip(path, line, strict=True)}
        self.f.add(sorted(block))

    def shape(self):
        return dict(cells=len(self.cells), transitions=len(self.transitions), variables=self.f.variables,
                    clauses=self.f.clauses, grounded_optional_arc_cells=sum(map(len, self.grounded.values())),
                    grounded_optional_arcs=len(self.grounded))
