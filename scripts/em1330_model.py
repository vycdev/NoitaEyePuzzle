"""Exact SAT constraints for synthetic letter-move card puzzles (step 1330).

No scores, corpora, or language probabilities enter this model. CaDiCaL is
single threaded. Binary card labels keep transitions compact; one-hot move
edges enforce exact bijections and permit a hard support cardinality bound.
"""
import itertools
import math
import time
from pysat.card import CardEnc, EncType
from pysat.engines import Propagator
from pysat.solvers import Cadical195


def readers(n, a):
    return [n*j//a for j in range(a)]


def legal(key, n, a, law):
    rs = readers(n, a)
    return (sorted(key['q']) == list(range(n)) and len(key['T']) == a
            and key['T'][0] == list(range(n))
            and all(sorted(p) == list(range(n))
                    and (law == 'free' or sum(i != v for i, v in enumerate(p)) <= int(law[1:]))
                    and all((p[r]+1) % n != rs[j] for r in rs)
                    for j, p in enumerate(key['T'])))


def encrypt(text, key, n, a):
    rs = readers(n, a)
    out = []
    for row in text:
        deck = key['q'][:]
        ct = []
        for x in row:
            ct.append(deck[rs[x]])
            deck = [deck[(v+1) % n] for v in key['T'][x]]
        out.append(ct)
    return out


def decrypt(ct, key, n, a):
    # Independent push orientation; round-trip checks catch a pull/rotation error.
    lookup = {r: j for j, r in enumerate(readers(n, a))}
    pushes = []
    for p in key['T']:
        push = [None]*n
        for r, v in enumerate(p):
            push[(v+1) % n] = r
        pushes.append(push)
    out = []
    for row in ct:
        pos = [None]*n
        for r, v in enumerate(key['q']):
            pos[v] = r
        text = []
        for y in row:
            if pos[y] not in lookup:
                return None
            x = lookup[pos[y]]
            text.append(x)
            pos = [pushes[x][r] for r in pos]
        out.append(text)
    return out


class Monitor(Propagator):
    """Diagnostic observer only: introduces no decisions, clauses or inference."""
    def __init__(self):
        super().__init__()
        self.depth = self.max_depth = 0
        self.fixed = {}

    def on_assignment(self, lit, fixed=False):
        if fixed:
            self.fixed[abs(lit)] = lit > 0

    def on_new_level(self):
        self.depth += 1
        self.max_depth = max(self.max_depth, self.depth)

    def on_backtrack(self, to):
        self.depth = to

    def check_model(self, model):
        return True

    def provide_reason(self, lit):
        raise AssertionError('diagnostic observer never propagates')

    def has_clause(self):
        return False

    def add_clause(self):
        return []


class Model:
    def __init__(self, packet, law, names=None, observe=True):
        self.packet, self.law = packet, law
        self.n, self.a = n, a = packet['n'], packet['a']
        self.rs = rs = readers(n, a)
        assert len(set(rs)) == a and a <= n
        assert all(x is not None for row in packet['crib'] for x in row)
        assert list(map(len, packet['crib'])) == list(map(len, packet['ciphertext']))
        self.s = Cadical195()
        self.s.configure({'seed': 1330})
        self.top, self.clauses = 1, 0
        self.s.add_clause([1])
        self.clauses = 1
        self.bits = bits = (n-1).bit_length()
        self.T = [None]*a
        for j in range(1, a):
            edges = [[self.var() for v in range(n)] for r in range(n)]
            self.T[j] = edges
            self.permutation(edges)
            # The generator's no-adjacent-equal-output law is a key constraint.
            for r in rs:
                self.add([-edges[r][(rs[j]-1) % n]])
            if law != 'free':
                cap = int(law[1:])
                if cap < n:
                    self.card([-edges[r][r] for r in range(n)], cap)
        self.monitor = Monitor() if observe else None
        if observe:
            self.s.connect_propagator(self.monitor)
            for matrix in self.T[1:]:
                for row in matrix:
                    for v in row:
                        self.s.observe(v)
        self.Q = None
        if names is None:
            self.Q = [[self.var() for v in range(n)] for r in range(n)]
            self.permutation(self.Q)
            deck = [[self.var() for b in range(bits)] for r in range(n)]
            for r in range(n):
                for v in range(n):
                    for b in range(bits):
                        self.add([-self.Q[r][v], deck[r][b] if v >> b & 1 else -deck[r][b]])
        else:
            assert sorted(names) == list(range(n))
            deck = [[1 if v >> b & 1 else -1 for b in range(bits)] for v in names]
        self.initial = deck
        self.states = {(): deck}
        self.transitions = 0
        # Intern identical known-text prefixes: resets share the same root.
        for text, ct in zip(packet['crib'], packet['ciphertext']):
            prefix = ()
            for clock, (x, y) in enumerate(zip(text, ct)):
                deck = self.states[prefix]
                for b in range(bits):
                    self.add([deck[rs[x]][b] if y >> b & 1 else -deck[rs[x]][b]])
                if clock == len(text)-1:
                    continue
                child = prefix+(x,)
                if child not in self.states:
                    if x == 0:
                        nxt = [deck[(r+1) % n] for r in range(n)]
                    else:
                        nxt = [[self.var() for b in range(bits)] for r in range(n)]
                        for r in range(n):
                            for v in range(n):
                                edge = self.T[x][r][v]
                                for b in range(bits):
                                    u, w = nxt[r][b], deck[(v+1) % n][b]
                                    self.add([-edge, -u, w])
                                    self.add([-edge, u, -w])
                        self.transitions += 1
                    self.states[child] = nxt
                prefix = child
        self.names = names

    def var(self):
        self.top += 1
        return self.top

    def add(self, clause):
        if 1 in clause:
            return
        clause = [v for v in clause if v != -1]
        self.s.add_clause(clause)
        self.clauses += 1

    def card(self, lits, bound):
        f = CardEnc.atmost(lits=lits, bound=bound, top_id=self.top, encoding=EncType.seqcounter)
        self.top = max(self.top, f.nv)
        for c in f.clauses:
            self.add(c)

    def exactly_one(self, lits):
        self.add(lits)
        self.card(lits, 1)

    def permutation(self, edges):
        for row in edges:
            self.exactly_one(row)
        for col in zip(*edges):
            self.exactly_one(list(col))

    def key_literals(self, key):
        out = [self.T[j][r][v] for j in range(1, self.a) for r, v in enumerate(key['T'][j])]
        if self.Q is not None:
            out += [self.Q[r][v] for r, v in enumerate(key['q'])]
        return out

    def decode_key(self):
        positive = set(v for v in self.s.get_model() if v > 0)
        T = [list(range(self.n))]
        for matrix in self.T[1:]:
            T.append([next(v for v, edge in enumerate(row) if edge in positive) for row in matrix])
        q = self.names if self.Q is None else [next(v for v, edge in enumerate(row) if edge in positive) for row in self.Q]
        return {'q': q, 'T': T}

    def stats(self):
        fixed = self.monitor.fixed if self.monitor else {}
        selected = sum(fixed.get(edge, False) for matrix in self.T[1:] for row in matrix for edge in row)
        return dict(variables=self.top, clauses_emitted=self.clauses,
                    live_solver_clauses=self.s.nof_clauses(), prefix_states=len(self.states),
                    nonidentity_transitions=self.transitions,
                    fixed_move_entries_lower_bound=self.n+selected,
                    move_entries_total=self.n*self.a,
                    fixed_includes_identity_row=self.n,
                    fixed_observed_edges=len(fixed),
                    max_decision_depth=self.monitor.max_depth if self.monitor else None,
                    sat=self.s.accum_stats())

    def close(self):
        self.s.delete()


def estimate(packet, law, names_known):
    n, a = packet['n'], packet['a']
    prefixes = set()
    for row in packet['crib']:
        prefixes.update(tuple(row[:i+1]) for i in range(len(row)-1) if row[i] != 0)
    k = len(prefixes)
    # Conservative planning bound: 160 bytes per emitted ternary clause,
    # plus 512MiB base/variables and 2x allowance for learned clauses.
    clauses = 2*k*n*n*(n-1).bit_length()+12*a*n*n
    bytes_est = clauses*160*2+512*1024**2
    return dict(nonidentity_prefix_edges=k, clauses_upper_estimate=clauses,
                estimated_peak_bytes=bytes_est, estimated_peak_GiB=bytes_est/1024**3,
                allowed_peak_GiB=12, allowed=bytes_est <= 12*1024**3,
                method='320 bytes/clause including learned-clause reserve +512MiB; streaming CNF, no Python formula copy',
                names_known=names_known)
