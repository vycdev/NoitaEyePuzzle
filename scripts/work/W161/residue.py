"""Exact mod-three phase constraints and bounded assignment of letter names."""

import time
from itertools import product


ZERO = (0, 0)
VECTOR_CAP = 1024
COLOR_CAP = 2048


def add(left, right):
    """Store coefficients of 1 and 2 as disjoint bit sets."""
    a, b = left
    c, d = right
    neither_left = ~(a | b)
    neither_right = ~(c | d)
    return ((a & neither_right) | (c & neither_left) | (b & d),
            (b & neither_right) | (d & neither_left) | (a & c))


def subtract(left, right):
    return add(left, right[::-1])


def base3(code, length):
    digits = []
    for _ in range(length):
        code, remainder = divmod(code, 3)
        digits.append(remainder)
    return digits


def value(form, vector):
    ones, twos = form
    x, y = vector
    return (bin((ones & x) | (twos & y)).count("1")
            + 2 * bin((ones & y) | (twos & x)).count("1")) % 3


class Basis:
    """Row echelon form over rank-residue variables."""

    def __init__(self, rows):
        self.rows = {}
        for row in rows:
            while row != ZERO:
                used = row[0] | row[1]
                pivot = used & -used
                if pivot not in self.rows:
                    self.rows[pivot] = row if row[0] & pivot else row[::-1]
                    break
                other = self.rows[pivot]
                row = subtract(row, other if row[0] & pivot else other[::-1])
        self.pivots = sorted(self.rows)

    def express(self, form):
        """Return its remaining free form and its coefficients on basis rows."""
        coefficients = []
        for index, pivot in enumerate(self.pivots):
            if form[0] & pivot:
                coefficients.append((index, 1))
                form = subtract(form, self.rows[pivot])
            elif form[1] & pivot:
                coefficients.append((index, 2))
                form = add(form, self.rows[pivot])
        return form, coefficients

    def complete(self, variable, rhs):
        """Fill pivot values in reverse order after free values are fixed."""
        ones, twos = variable
        for pivot, output in zip(reversed(self.pivots), reversed(rhs)):
            digit = (output - value(self.rows[pivot], (ones, twos))) % 3
            if digit == 1:
                ones |= pivot
            elif digit == 2:
                twos |= pivot
        return ones, twos


class Residues:
    def __init__(self, size, equal, unequal, deadline):
        self.equal = Basis(equal)
        free_forms = [self.equal.express(form)[0] for form in unequal]
        self.unequal = Basis(free_forms)
        span = [self.unequal.express(form)[1] for form in free_forms]
        self.free = [1 << col for col in range(size)
                     if 1 << col not in self.equal.rows and 1 << col not in self.unequal.rows]
        self.free_count = 3 ** len(self.free)
        self.outputs, self.capped = [], False
        if ZERO in free_forms:
            return
        for choices in product(range(3), repeat=len(self.unequal.pivots)):
            if time.process_time() >= deadline:
                self.capped = True
                break
            if all(sum(choices[i] * scale for i, scale in expr) % 3 for expr in span):
                self.outputs.append(choices)

    @property
    def count(self):
        return len(self.outputs) * self.free_count

    def vector(self, index):
        output_index, free_code = divmod(index, self.free_count)
        digits = base3(free_code, len(self.free))
        bits = tuple(sum(pos for pos, digit in zip(self.free, digits) if digit == level)
                     for level in (1, 2))
        bits = self.unequal.complete(bits, self.outputs[output_index])
        return self.equal.complete(bits, [0] * len(self.equal.pivots))

    def indices(self, rng):
        if self.count <= VECTOR_CAP:
            yield from range(self.count)
        else:
            seen = set()
            while len(seen) < VECTOR_CAP:
                index = rng.randrange(self.count)
                if index not in seen:
                    seen.add(index)
                    yield index


def letter_assignment(residues, masks, slots, clauses, deadline, phase_count=3):
    """Place group phase masks into letter slots of the required rank residue."""
    for residue in range(3):
        for phase in range(phase_count):
            if sum(bool(mask & (1 << phase)) for rank, mask in zip(residues, masks)
                   if rank == residue) > len(slots[residue]):
                return None, False
    degree = [0] * len(masks)
    adjacent = [[] for _ in masks]
    for clause in clauses:
        for member in {index for pair in clause for index in pair}:
            degree[member] += 1
            adjacent[member].append(clause)
    order = sorted(range(len(masks)), key=lambda g: (-bool(degree[g]), -bin(masks[g]).count("1"), -degree[g]))
    assignment = [None] * len(masks)
    occupied = {letter: 0 for bucket in slots for letter in bucket}
    dead_states = set()
    attempts, capped = 0, False

    def visit(depth):
        nonlocal attempts, capped
        if depth == len(order):
            return True
        attempts += 1
        if attempts > COLOR_CAP or time.process_time() >= deadline:
            capped = True
            return False
        group = order[depth]
        mask, special = masks[group], bool(degree[group])
        state = None
        if not special:
            state = (depth, tuple(tuple(sorted(occupied[x] for x in bucket)) for bucket in slots))
            if state in dead_states:
                return False
        tried = set()
        for letter in slots[residues[group]]:
            previous = occupied[letter]
            if mask & previous or ((not special or previous == 0) and previous in tried):
                continue
            tried.add(previous)
            assignment[group] = letter
            occupied[letter] |= mask
            valid = all(not all(assignment[i] is not None and assignment[i] == assignment[j] for i, j in clause)
                        for clause in adjacent[group])
            if valid and visit(depth + 1):
                return True
            assignment[group] = None
            occupied[letter] = previous
            if capped:
                return False
        if state is not None:
            dead_states.add(state)
        return False

    if visit(0):
        return assignment, False
    return None, capped
