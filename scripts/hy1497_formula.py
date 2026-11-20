"""Exact SAT encodings for the synthetic L1249 deck puzzle."""
from itertools import combinations
import time

from pysat.card import CardEnc, EncType

TRUE, FALSE = 1, -1


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def members(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def mask_for(values):
    return sum(1 << value for value in values)


def trie(case):
    """Keep exactly the same prefix-state order as the independent decoder."""
    prefixes = {(): 0}
    edges = []
    for text in case.crib:
        prefix = ()
        for letter in text[:-1]:
            child = prefix + (letter,)
            if child not in prefixes:
                prefixes[child] = len(prefixes)
                edges.append((prefixes[prefix], prefixes[child], letter))
            prefix = child
    return edges


class Formula:
    def __init__(self, solver):
        self.solver = solver
        self.variables = 1
        self.clauses = 1
        self.literals = 1
        self.solver.add_clause([TRUE])
        self.phases = []

    def fresh(self):
        self.variables += 1
        return self.variables

    def add(self, *literals):
        if TRUE in literals:
            return
        self.raw([lit for lit in literals if lit != FALSE])

    def raw(self, clause):
        self.clauses += 1
        self.literals += len(clause)
        self.solver.add_clause(clause)

    def amo(self, choices):
        if len(choices) <= 5:
            for x, y in combinations(choices, 2):
                self.add(-x, -y)
            return
        prev = FALSE
        for x in choices[:-1]:
            following = self.fresh()
            self.add(-prev, following)
            self.add(-x, following)
            self.add(-prev, -x)
            prev = following
        self.add(-prev, -choices[-1])

    def exactly_one(self, choices):
        self.add(*choices)
        self.amo(choices)

    def guarded_count(self, choices, k, guard):
        k -= choices.count(TRUE)
        choices = [lit for lit in choices if abs(lit) > 1]
        if not 0 <= k <= len(choices):
            self.add(-guard)
            return
        constraint = CardEnc.equals(choices, bound=k, top_id=self.variables, encoding=EncType.seqcounter)
        self.variables = max(constraint.nv, self.variables)
        for clause in constraint.clauses:
            self.add(-guard, *clause)

    def bits(self, choices, width):
        result = []
        for offset in range(width):
            values = {bool((index >> offset) & 1) for index in choices}
            if len(values) == 1:
                result.append(TRUE if values.pop() else FALSE)
                continue
            bit = self.fresh()
            for index, selected in choices.items():
                self.add(-selected, bit if (index >> offset) & 1 else -bit)
            result.append(bit)
        return result

    def equality(self, guard, left, right):
        if guard == FALSE or left == right:
            return
        self.add(-guard, -left, right)
        self.add(-guard, left, -right)

    def counts(self):
        return dict(variables=self.variables, clauses=self.clauses, literals=self.literals)


class Permutation:
    """Exactly one value in each row and column of a bitmask domain."""
    def __init__(self, formula, domains):
        self.formula = formula
        self.width = (len(domains) - 1).bit_length()
        self.forward = []
        self.inverse = [{} for _ in domains]
        self.bit_cache = {}
        for row, mask in enumerate(domains):
            single = mask.bit_count() == 1
            choices = {col: TRUE if single else formula.fresh() for col in members(mask)}
            self.forward.append(choices)
            formula.exactly_one(list(choices.values()))
            for col, lit in choices.items():
                self.inverse[col][row] = lit
        for choices in self.inverse:
            formula.exactly_one(list(choices.values()))

    def bits(self, inverse, index):
        k = (inverse, index)
        if k not in self.bit_cache:
            choices = self.inverse if inverse else self.forward
            self.bit_cache[k] = self.formula.bits(choices[index], self.width)
        return self.bit_cache[k]

    def selected(self, model, inverse=False):
        matrix = self.inverse if inverse else self.forward
        return [next(index for index, lit in row.items() if lit == TRUE or lit in model)
                for row in matrix]


def key_variables(formula, case, root):
    size = case.n
    names = Permutation(formula, root[case.a * size:(case.a + 1) * size])
    moves = []
    for x in range(case.a):
        offset = x * size
        masks = [0] * size
        for new, mask in enumerate(root[offset:offset + size]):
            for old in members(mask):
                masks[old] |= 1 << new
        move = Permutation(formula, masks)
        moves.append(move)
        if all(mask.bit_count() == 1 for mask in masks):
            continue
        # A nonbaseline arc is in the unadvanced permutation. Exactly 3 moved
        # sites force a directed triangle. On 4 moved sites enforce reciprocity.
        diagonal = [move.forward[(new + 1) % size].get(new, FALSE) for new in range(size)]
        formula.phases += [lit for lit in diagonal if lit > 1]
        identity, triangle, swaps = [formula.fresh() for _ in range(3)]
        formula.exactly_one([identity, triangle, swaps])
        formula.phases.append(identity)
        for lit in diagonal:
            formula.add(-identity, lit)
        formula.guarded_count([-lit for lit in diagonal], 3, triangle)
        formula.guarded_count([-lit for lit in diagonal], 4, swaps)
        for old, row in enumerate(move.forward):
            for new, lit in row.items():
                src = (old - 1) % size
                if new == src:
                    continue
                reverse = move.forward[(new + 1) % size].get(src, FALSE)
                formula.add(-swaps, -lit, reverse)
                formula.add(-triangle, -lit, -reverse)
    return names, moves
