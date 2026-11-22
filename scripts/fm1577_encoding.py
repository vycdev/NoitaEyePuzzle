"""One exact bit-deck formula over direct move permutation matrices."""
from collections import Counter

from cg1426_pool import MeteredFormula, ThinPool
from ck1571_transport import CompactCopyPool
from fm1577_common import LAWS, legal
from pysat.card import CardEnc, EncType
from sc1409_replay_sat import FALSE, Permutation, key_variables, members
from w4r1482_paths import add_prefix_paths


def opening_root(case, law):
    """Prune only with deterministic prefix and single-transition facts."""
    n, a = case.n, case.a
    full = (1 << n) - 1
    matrices = [[full] * n for _ in range(a)]
    for x, row in case.moves.items():
        assert legal(row, x, case.readers, law, n)
        matrices[x] = [1 << ((old + 1) % n) for old in row]
    if law == "L1249":
        for x, move in enumerate(matrices):
            if x == 0:
                for new in range(n):
                    move[new] &= 1 << ((new + 1) % n)
            for new in case.readers:
                move[new] &= ~(1 << case.readers[x])

    nodes = {(): 0}
    histories = {(): ()}
    states = [[full] * n]
    for slot, glyph in case.names.items():
        states[0][slot] &= 1 << glyph
        for other in range(n):
            if other != slot:
                states[0][other] &= ~(1 << glyph)
    for cipher, crib in zip(case.ciphertext, case.crib, strict=True):
        end = crib.index(None) if None in crib else len(crib)
        prefix = ()
        for time in range(end):
            emitted = cipher[time]
            state = states[nodes[prefix]]
            slot = case.readers[crib[time]]
            state[slot] &= 1 << emitted
            for other in range(n):
                if other != slot:
                    state[other] &= ~(1 << emitted)
            if time + 1 == end:
                break
            after = case.readers[crib[time + 1]]
            move = matrices[crib[time]]
            if emitted == cipher[time + 1]:
                move[after] &= 1 << slot
                for other in range(n):
                    if other != after:
                        move[other] &= ~(1 << slot)
            else:
                move[after] &= ~(1 << slot)
            prefix = prefix + (emitted,)
            text = tuple(crib[:time + 1])
            # The same known plaintext history cannot emit two different
            # sequences, and decryption gives the converse for legal keys.
            if histories.setdefault(text, prefix) != prefix:
                return {"status": "UNSAT"}
            if prefix not in nodes:
                nodes[prefix] = len(states)
                states.append([full] * n)
    domains = [mask for matrix in matrices + states for mask in matrix]
    if not all(domains):
        return {"status": "UNSAT"}
    return {"status": "ROOT_COMPLETE", "root_domains": domains}


def keys(formula, case, domains, law):
    # The original L1249 clause order is retained for the control. Its type
    # selectors constrain the same (old slot, new slot) one-hot matrices.
    if law == "L1249":
        names, moves = key_variables(formula, case, domains)
        for x, move in enumerate(moves):
            if all(len(arcs) == 1 for arcs in move.inverse):
                row = [(next(iter(arcs)) - 1) % case.n for arcs in move.inverse]
                if not legal(row, x, case.readers, law, case.n):
                    formula.add()
        return names, moves
    n, a = case.n, case.a
    names = Permutation(formula, domains[a * n:(a + 1) * n])
    moves = []
    width = LAWS[law]
    for x in range(a):
        masks = [0] * n
        for new, mask in enumerate(domains[x * n:(x + 1) * n]):
            for old in members(mask):
                masks[old] |= 1 << new
        move = Permutation(formula, masks)
        moves.append(move)
        if width is None:
            continue
        diagonal = [move.inverse[new].get((new + 1) % n, FALSE) for new in range(n)]
        formula.phases.extend(lit for lit in diagonal if lit > 1)
        bound = width - diagonal.count(FALSE)
        displaced = [-lit for lit in diagonal if lit > 1]
        if bound < 0:
            formula.add()
        elif bound < len(displaced):
            cnf = CardEnc.atmost(displaced, bound=bound, top_id=formula.variables,
                                 encoding=EncType.seqcounter)
            formula.by_family[formula.family]["variables"] += max(0, cnf.nv - formula.variables)
            formula.variables = max(formula.variables, cnf.nv)
            for clause in cnf.clauses:
                formula.add(*clause)
    return names, moves


class MovePool(CompactCopyPool):
    """Extend compact E+P with general guarded copies of glyph bits."""
    def __init__(self, formula, case, root, law):
        self.law = law
        self.formula, self.case = formula, case
        self.n, self.a, self.readers = case.n, case.a, case.readers
        self.factors, self.deferred_copies = {}, []
        self.topology = Counter()
        self.paths, self.known = [], {}
        self.blocked, self.deferred = {}, {}
        self.crib_phases, self.late_known, self.stock_links = None, set(), 0
        conflicting_cipher_history = False
        for crib, cipher in zip(case.crib, case.ciphertext, strict=True):
            assert len(crib) == len(cipher)
            path = [()]
            for x, glyph in zip(crib, cipher, strict=True):
                path.append(path[-1] + (glyph,))
                if x is not None and self.known.setdefault(path[-1], x) != x:
                    conflicting_cipher_history = True
            # The task's cribs consist of a prefix followed by a hidden tail.
            if None in crib:
                assert all(x is None for x in crib[crib.index(None):])
            self.paths.append(path)
        if root["status"] == "UNSAT" or conflicting_cipher_history:
            formula.add()
            self.names, self.moves, self.decks, self.letters = None, [], {}, {}
            return
        assert root["status"] == "ROOT_COMPLETE"
        domains = root["root_domains"]
        self.names, self.moves = keys(formula, case, domains, law)
        self.constant_route = [
            move.selected(set(), inverse=True)
            if all(len(row) == 1 for row in move.forward) and all(len(row) == 1 for row in move.inverse)
            else None
            for move in self.moves
        ]
        self.build_prefix(domains[self.a * self.n:])
        self.prepare("A")
        add_prefix_paths(self, root)

    def move_deck(self, source, destination, move):
        # Two swaps are an exact lower-clause factorization of the selected
        # copies for L1249. Wider moves use those copies directly.
        if self.law == "L1249":
            super().move_deck(source, destination, move)
            return
        before, after = self.deck_bits(source), self.deck_bits(destination)
        formula = self.formula
        for dest, arcs in enumerate(move.inverse):
            for old, selected in arcs.items():
                for left, right in zip(before[old], after[dest], strict=True):
                    formula.equality(selected, left, right)
        self.topology["compact_direct_links"] += 1

    def suffix_transport(self, edge, choices):
        if self.law == "L1249":
            super().suffix_transport(edge, choices)
        elif len(choices) > 1:
            ThinPool.suffix_transport(self, edge, choices)
        else:
            # The inherited compact single-row path calls our direct copy.
            self.compact_suffix(edge, choices)


def build(solver, case, law, root=None):
    root = opening_root(case, law) if root is None else root
    pool = MovePool(MeteredFormula(solver), case, root, law)
    solver.attach(pool)
    return pool


def assumptions(pool, q, rows):
    selected = [pool.names.forward[slot].get(glyph, FALSE) for slot, glyph in enumerate(q)]
    for move, row in zip(pool.moves, rows, strict=True):
        selected.extend(move.inverse[new].get((old + 1) % pool.n, FALSE)
                        for new, old in enumerate(row))
    return selected


def witness(pool, values):
    key, pushes = pool.candidate(values)
    key["plaintext"] = [[next(x for x, lit in pool.letters[edge].items() if lit in values)
                         for edge in path[1:]] for path in pool.paths]
    return key, pushes
