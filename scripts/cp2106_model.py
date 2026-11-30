"""Exact inverse-glyph transport for the Separator opening puzzle."""

from collections import defaultdict
from itertools import chain, combinations, pairwise
from time import process_time

from pysat.card import CardEnc, EncType


class Formula:
    def __init__(self, solver, stream):
        self.solver = solver
        self.stream = stream
        self.variables = self.clauses = 0
        stream.write(" " * 63 + "\n")
        self.true = self.new()
        self.add([self.true])

    def new(self):
        self.variables += 1
        return self.variables

    def row(self, length):
        return [self.new() for _ in range(length)]

    def add(self, clause):
        self.solver.add_clause(clause)
        self.stream.write(" ".join(map(str, clause)) + " 0\n")
        self.clauses += 1

    def count(self, literals, bound, *, exact=False):
        fn = CardEnc.equals if exact else CardEnc.atmost
        cnf = fn(literals, bound=bound, top_id=self.variables, encoding=EncType.seqcounter)
        self.variables = max(self.variables, cnf.nv)
        for clause in cnf.clauses:
            self.add(clause)

    def one(self, row):
        self.add(row)
        if len(row) <= 6:
            for a, b in combinations(row, 2):
                self.add([-a, -b])
        else:
            self.count(row, 1)

    def finish(self):
        self.stream.seek(0)
        self.stream.write(f"p cnf {self.variables} {self.clauses}".ljust(63) + "\n")
        self.stream.flush()


def trie(ciphertext, patterns):
    """Index the common observation paths and their crib labels."""
    nodes, paths, labels = [], [], {}
    edges = {}
    clash = False
    for line, pattern in zip(ciphertext, patterns, strict=True):
        if len(pattern) > len(line):
            raise ValueError("Crib extends past the sheet")
        parent = -1
        path = []
        for t, g in enumerate(line):
            k = parent, g
            i = edges.get(k)
            if i is None:
                i = edges[k] = len(nodes)
                nodes.append((parent, g, t))
            if t < len(pattern):
                clash |= labels.setdefault(i, pattern[t]) != pattern[t]
            path.append(i)
            parent = i
        paths.append(path)
    return nodes, paths, labels, clash


class Transport:
    """Each observed glyph has one reset slot and a deterministic slot orbit."""
    def __init__(self, case, formula, deadline):
        self.f = f = formula
        self.n = n = case["n"]
        width = case["width"]
        self.check = deadline
        self.bits = (n - 1).bit_length()
        self.space = space = case["reader_count"] - 1
        self.nodes, self.paths, self.labels, clash = trie(case["ciphertext"], case["pattern"])
        if not all(0 <= g < n for _, g, _ in self.nodes):
            raise ValueError("Glyph outside the deck")
        if not all(0 <= a <= space for a in self.labels.values()):
            raise ValueError("Crib token outside the reader bank")
        self.anchors = set()
        self.extra = []
        self.transits = 0
        self.touch = {}
        if clash:
            f.add([])
            self.clash = True
            return
        self.clash = False
        # Reader names absent from the crib are represented just by the remaining
        # occupied sites. They can be named arbitrarily after a legal replay.
        self.bank = f.row(n)
        f.add([self.bank[0]])
        f.count(self.bank, space + 1, exact=True)
        for p in range(n):
            f.add([-self.bank[p], -self.bank[(p + 1) % n]])
        names = sorted(set(self.labels.values()) - {space})
        self.sites = {a: f.row(n) for a in names}
        self.sites[space] = [f.true, *([-f.true] * (n - 1))]
        for a in names:
            row = self.sites[a]
            f.one(row)
            f.add([-row[0]])
            for hit, enabled in zip(row, self.bank, strict=True):
                f.add([-hit, enabled])
        for p in range(n):
            if len(names) > 1:
                f.count([self.sites[a][p] for a in names], 1)
        # Key is a shared forward image of each advanced slot. A diagonal means
        # the card is outside the support. The space card starts at n-1.
        self.forward = [f.row(n) for _ in range(n)]
        self.fixed = [row[p] for p, row in enumerate(self.forward)]
        f.count([-v for v in self.fixed], width, exact=True)
        for p in range(n):
            f.one(self.forward[p])
            f.one([row[p] for row in self.forward])
            f.add([-self.forward[n - 1][p], -self.bank[p]])
        self.forward_bits = [self.binary(row) for row in self.forward]
        # Reset slots are inverse placements, indexed by glyph.
        self.reset = [f.row(n) for _ in range(n)]
        for p in range(n):
            f.one(self.reset[p])
            f.one([row[p] for row in self.reset])
        self.positions = {}
        self.hits = []
        self.previous = []
        self.histories = [(None, 0, f.true)]
        histories = {}
        outgoing = []
        for i, (parent, _, t) in enumerate(self.nodes):
            board = outgoing[parent] if parent >= 0 else 0
            self.previous.append(board)
            name = self.labels.get(i)
            if name is None:
                row = f.row(n)
                f.one(row)
                for hit, enabled in zip(row, self.bank, strict=True):
                    f.add([-hit, enabled])
            else:
                row = self.sites[name]
            self.hits.append(row)
            gate = row[0]
            if name is not None and name != space:
                outgoing.append(board)
            else:
                # Exact same clock histories share a state even across forks.
                k = board, t + 1, gate
                if k not in histories:
                    histories[k] = len(self.histories)
                    self.histories.append(k)
                outgoing.append(histories[k])
        for i in self.labels:
            self.anchor(i)
        self.short_relations()

    def binary(self, row):
        """Use a binary view to route a selected key image without a ternary table."""
        bits = self.f.row(self.bits)
        for p, lit in enumerate(row):
            for i, bit in enumerate(bits):
                self.f.add([-lit, bit if p >> i & 1 else -bit])
        return bits

    def position(self, g, history):
        if history == 0:
            return self.reset[g]
        k = g, history
        if k in self.positions:
            return self.positions[k]
        self.check()
        f = self.f
        n = self.n
        older, t, gate = self.histories[history]
        base = self.position(g, older)
        dt = t - self.histories[older][1]
        advanced = [base[(p + dt) % n] for p in range(n)]
        out = self.positions[k] = f.row(n)
        f.one(out)
        bits = self.binary(out)
        for p, hit in enumerate(advanced):
            same = out[p]
            fixed = self.fixed[p]
            if gate != f.true:
                f.add([gate, -hit, same])
                f.add([gate, hit, -same])
            f.add([-fixed, -hit, same])
            f.add([-fixed, hit, -same])
            guards = [-hit, fixed] if gate == f.true else [-hit, fixed, -gate]
            for x, y in zip(self.forward_bits[p], bits, strict=True):
                f.add([*guards, -x, y])
                f.add([*guards, x, -y])
        self.transits += 1
        return out

    def anchor(self, i):
        if i in self.anchors:
            return
        self.anchors.add(i)
        _, g, t = self.nodes[i]
        h = self.previous[i]
        place = self.position(g, h)
        shift = t - self.histories[h][1]
        for p, hit in enumerate(self.hits[i]):
            slot = place[(p + shift) % self.n]
            self.f.add([-hit, slot])
            self.f.add([hit, -slot])

    def active_touch(self, i, p):
        """A card in advanced slot p can change only when this read is space."""
        f = self.f
        z = self.hits[i][0]
        if i in self.labels:
            return -self.fixed[p] if self.labels[i] == self.space else -f.true
        k = i, p
        if k not in self.touch:
            v = self.touch[k] = f.new()
            f.add([-v, z])
            f.add([-v, -self.fixed[p]])
            f.add([v, -z, self.fixed[p]])
        return self.touch[k]

    def relation(self, i, j, events):
        """Transport at the common clean coordinate when no event touches it."""
        g, t = self.nodes[i][1:]
        h, u = self.nodes[j][1:]
        n = self.n
        earlier = self.hits[i]
        later = self.hits[j]
        for p in range(n):
            q = (p + t - u) % n
            a, b = earlier[p], later[q]
            if a == -self.f.true or b == -self.f.true and g != h:
                continue
            guards = [self.active_touch(k, (p + t - self.nodes[k][2] - 1) % n)
                      for k in events]
            guards = list(dict.fromkeys(v for v in guards if v != -self.f.true))
            if g == h:
                if a != b:
                    self.f.add([-a, b, *guards])
                    self.f.add([a, -b, *guards])
            elif a != -b:
                self.f.add([-a, -b, *guards])

    def short_relations(self):
        """Use short windows from the entire suffix, including both sides of a fork."""
        done = set()
        for path in self.paths:
            last = {}
            for t, j in enumerate(path):
                if j not in self.labels:
                    js = set(range(max(0, t - 4), t))
                    g = self.nodes[j][1]
                    if g in last and t - last[g] <= 14:
                        js.add(last[g])
                    for u in sorted(js):
                        i = path[u]
                        if (i, j) not in done:
                            self.relation(i, j, path[u:t])
                            done.add((i, j))
                last[self.nodes[j][1]] = t
            self.check()
        for a, b in combinations(self.paths, 2):
            first = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
            for i in range(first, min(first + 4, len(a))):
                for j in range(first, min(first + 4, len(b))):
                    x, y = a[i], b[j]
                    if (x in self.labels and y in self.labels) or (x, y) in done:
                        continue
                    self.relation(x, y, a[first:i] + b[first:j])
                    done.add((x, y))
            self.check()

    @staticmethod
    def selected(row, positive):
        return next(p for p, lit in enumerate(row) if (lit in positive if lit > 0 else -lit not in positive))

    def inspect(self, assignment):
        """Replay the whole sheet; locate missing inverse-placement anchors."""
        yes = {x for x in assignment if x > 0}
        position = [self.selected(row, yes) for row in self.reset]
        move = [self.selected(row, yes) for row in self.forward]
        starts = [self.selected(row, yes) for row in self.hits]
        n = self.n
        reset = [0] * n
        for g, p in enumerate(position):
            reset[p] = g
        boards = []
        conflicts = []
        for i, (parent, g, t) in enumerate(self.nodes):
            deck = reset if parent < 0 else boards[parent]
            p = starts[i]
            if deck[p] != g:
                assert i not in self.anchors
                conflicts.append((t, i))
            advance = deck[1:] + deck[:1]
            if p != 0:
                boards.append(advance)
            else:
                out = [0] * n
                for src, dst in enumerate(move):
                    out[dst] = advance[src]
                boards.append(out)
        conflicts.sort()
        if conflicts:
            return None, [i for _, i in conflicts[:12]]
        sites = {a: self.selected(row, yes) for a, row in self.sites.items()}
        unused = sorted(p for p, v in enumerate(self.bank) if v in yes and p not in sites.values())
        for a, p in zip((a for a in range(self.space) if a not in sites), unused, strict=True):
            sites[a] = p
        inverse = [0] * n
        for src, dst in enumerate(move):
            inverse[dst] = src
        names = {p: a for a, p in sites.items()}
        return dict(q=reset, separator_row=inverse, sites=[sites[a] for a in range(self.space + 1)],
                    plaintext=[[names[starts[i]] for i in path] for path in self.paths]), []

    def refine(self, i):
        if i not in self.anchors:
            self.anchor(i)
            self.extra.append(i)

    def shape(self):
        return dict(variables=self.f.variables, clauses=self.f.clauses, anchors=len(self.anchors),
                    transports=self.transits, added_anchors=len(self.extra))
