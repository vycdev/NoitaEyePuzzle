"""Sound arcs and conditional adjacent-glyph clauses for the symbolic reader."""
from unittest.mock import patch

from sc1409_replay_sat import FALSE, TRUE, Permutation, members
from sd1786_rule import allowed_mask, legal, observations
from sy1785_symbolic import SymbolicPool, symbolic_factor


class SoundPool(SymbolicPool):
    def __init__(self, formula, case, root, free, pairs):
        self.pairs = pairs
        super().__init__(formula, case, root, free)

    def keys(self, formula, case, domains):
        n = case.n
        names = Permutation(formula, domains[case.a * n:(case.a + 1) * n])
        moves = []
        with formula.section("symbolic_sites"):
            for letter in range(case.a):
                allowed = allowed_mask(n, letter, case.readers, self.pairs)
                domains_by_old = [0] * n
                for new, (left, right) in enumerate(zip(domains[letter*n:(letter+1)*n], allowed, strict=True)):
                    for old in members(left & right):
                        if letter or old == (new + 1) % n:
                            domains_by_old[old] |= 1 << new
                move = Permutation(formula, domains_by_old)
                if letter in self.free:
                    self.factors[move] = symbolic_factor(self, move)
                moves.append(move)
        return names, moves

    def emit(self, edge):
        first = edge not in self.letters
        choices = super().emit(edge)
        prev = edge[:-1]
        if first and prev and (prev not in self.known or edge not in self.known):
            assert prev in self.letters, "Suffix emissions must materialize in path order"
            same = prev[-1] == edge[-1]
            with self.formula.section("adjacent_glyphs"):
                for x, before in self.letters[prev].items():
                    for y, after in choices.items():
                        arc = self.moves[x].inverse[self.readers[y]].get(self.readers[x], FALSE)
                        required = arc if same else -arc
                        if required != TRUE:
                            self.formula.add(-before, -after, required)
                            self.topology["adjacent_clauses"] += 1
        return choices


def install_sound(case):
    """Bind the packet rule only within the owned reader process."""
    import rr1702_solver
    import sy1785_symbolic

    pairs = observations(case.crib, case.ciphertext, case.a)

    def compatible(row, x, readers, n):
        return legal(row, x, readers, n, pairs)

    def pool(formula, case, root, free):
        return SoundPool(formula, case, root, free, pairs)

    from contextlib import ExitStack

    stack = ExitStack()
    stack.enter_context(patch.object(sy1785_symbolic, "legal_row", compatible))
    stack.enter_context(patch.object(rr1702_solver, "legal_row", compatible))
    stack.enter_context(patch.object(sy1785_symbolic, "SymbolicPool", pool))
    return stack
