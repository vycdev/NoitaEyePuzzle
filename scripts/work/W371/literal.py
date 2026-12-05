"""Finite Boolean encoding of W357's unsigned and coupled displacement laws."""

from itertools import combinations


class Formula:
    def __init__(self):
        self.size = 0
        self.clauses = []
        self.gates = []

    def variable(self):
        self.size += 1
        return self.size

    def clause(self, *literals):
        if any(value is True for value in literals):
            return
        live = tuple(dict.fromkeys(value for value in literals if value is not False))
        if not any(-value in live for value in live):
            self.clauses.append(live)

    def gate(self, operation, a, b):
        if type(a) is bool:
            if operation == 'and':
                return b if a else False
            return negate(b) if a else b
        if type(b) is bool:
            return self.gate(operation, b, a)
        if a == b or a == -b:
            return False if operation == 'xor' and a == b else (
                True if operation == 'xor' else (a if a == b else False))
        out = self.variable()
        self.gates.append((out, operation, a, b))
        if operation == 'and':
            self.clause(-out, a)
            self.clause(-out, b)
            self.clause(out, -a, -b)
        else:
            self.clause(-out, a, b)
            self.clause(-out, -a, -b)
            self.clause(out, -a, b)
            self.clause(out, a, -b)
        return out

    def and_(self, a, b):
        return self.gate('and', a, b)

    def xor(self, a, b):
        return self.gate('xor', a, b)

    def or_(self, a, b):
        return negate(self.and_(negate(a), negate(b)))

    def count_up_to_one(self, inputs):
        prefix = False
        for value in inputs:
            self.clause(negate(prefix), negate(value))
            prefix = self.or_(prefix, value)
        return prefix

    def add(self, left, right, carry=False):
        assert len(left) == len(right)
        out = []
        for a, b in zip(left, right):
            different = self.xor(a, b)
            out.append(self.xor(different, carry))
            carry = self.or_(self.and_(a, b), self.and_(different, carry))
        return tuple(out), carry

    def bits_equal(self, left, right, if_true=True):
        for a, b in zip(left, right):
            self.clause(negate(if_true), negate(a), b)
            self.clause(negate(if_true), a, negate(b))

    def evaluate(self, inputs):
        assignment = inputs.copy()
        for out, operation, a, b in self.gates:
            x, y = (truth(assignment, lit) for lit in (a, b))
            assignment[out] = x and y if operation == 'and' else x != y
        return assignment

    def accepts(self, assignment):
        return all(any(truth(assignment, lit) for lit in row) for row in self.clauses)


def negate(lit):
    return not lit if type(lit) is bool else -lit


def truth(assignment, lit):
    if type(lit) is bool:
        return lit
    return assignment[abs(lit)] == (lit > 0)


def bits(value, width):
    return tuple(bool(value >> i & 1) for i in range(width))


def store(inputs, variables, value):
    for var, bit in zip(variables, bits(value, len(variables))):
        if type(var) is bool:
            assert var == bit
        else:
            assert var > 0
            inputs[var] = bit


def load(assignment, variables):
    return sum(int(truth(assignment, bit)) << i for i, bit in enumerate(variables))


def modular_difference(formula, a, b, prime):
    # a + p - b is in 1..2p-1 for legal input residues.
    width = len(a) + 1
    lifted, _ = formula.add((*a, False), bits(prime, width))
    difference, _ = formula.add(lifted, tuple(negate(x) for x in (*b, False)), True)
    reduced, nonnegative = formula.add(difference, bits((-prime) % (1 << width), width))
    return tuple(formula.xor(x, formula.and_(nonnegative, formula.xor(x, y)))
                 for x, y in zip(difference[:-1], reduced[:-1]))


class Literal:
    def __init__(self, model, full):
        self.model, self.full = model, full
        self.formula = formula = Formula()
        p = model.prime
        width = (p - 1).bit_length()
        self.coordinates = {card: (bits(i, width) if i < 2 else tuple(formula.variable() for _ in range(width)))
                            for i, card in enumerate((*model.cards, model.start))}
        self.action_bits = {}
        self.ties = []
        if full:
            self.action_bits = {action: formula.variable() for action in model.actions}
        locators = []
        for card, coordinate in self.coordinates.items():
            row = []
            for site in range(p):
                fits = True
                for variable, expected in zip(coordinate, bits(site, width)):
                    fits = formula.and_(fits, variable if expected else negate(variable))
                row.append(fits)
            formula.clause(*row)
            if card != model.start:
                locators.append(row)
        for column in zip(*locators):
            used = formula.count_up_to_one(column)
            if len(locators) == p:
                formula.clause(used)

        masks = {0: False}
        for i, action in enumerate(model.actions):
            if full:
                masks[1 << i] = self.action_bits[action]

        def parity(mask):
            if mask in masks:
                return masks[mask]
            # Build iteratively to support long exact prefix masks.
            missing = []
            while mask not in masks:
                missing.append(mask)
                mask ^= 1 << (mask.bit_length() - 1)
            for entry in reversed(missing):
                high = entry ^ mask
                masks[entry] = formula.xor(masks[mask], masks[high])
                mask = entry
            return masks[mask]

        differences = {}

        def delta(previous, current):
            key = previous, current
            if key not in differences:
                differences[key] = (bits(0, width) if previous == current else
                                    modular_difference(formula, self.coordinates[current], self.coordinates[previous], p))
            return differences[key]

        for left, right in model.clauses:
            a, b = model.steps[left], model.steps[right]
            selector = parity(a.prefix ^ b.prefix) if full else formula.variable()
            self.ties.append(selector)
            forward = delta(a.previous, a.current)
            backward = delta(a.current, a.previous)
            target = delta(b.previous, b.current)
            formula.bits_equal(target, forward, negate(selector))
            formula.bits_equal(target, backward, selector)

    def phases(self, chart):
        inputs = {}
        top = self.model.start
        for card, variables in self.coordinates.items():
            store(inputs, variables, chart['start'] if card == top else chart['coordinates'][card])
        if self.full and 'moves' in chart:
            inputs.update({v: chart['moves'][action][0] == -1 for action, v in self.action_bits.items()})
        return inputs

    def accept_witness(self, witness):
        inputs = self.phases(witness)
        if not self.full:
            chart = {**witness['coordinates'], self.model.start: witness['start']}
            for (i, j), var in zip(self.model.clauses, self.ties):
                a, b = self.model.steps[i], self.model.steps[j]
                first = chart[a.current] - chart[a.previous]
                second = chart[b.current] - chart[b.previous]
                inputs[var] = (first - second) % self.model.prime != 0
        return self.formula.accepts(self.formula.evaluate(inputs))

    def decode(self, assignment, primary):
        chart = {card: load(assignment, variables) for card, variables in self.coordinates.items()}
        signs = (sum(1 << i for i, action in enumerate(self.model.actions) if assignment[self.action_bits[action]])
                 if self.full else None)
        return primary.witness(chart, signs)


def write_dimacs(formula, path):
    with path.open('w') as stream:
        stream.write(f'p cnf {formula.size} {len(formula.clauses)}\n')
        stream.writelines(' '.join(map(str, (*row, 0))) + '\n' for row in formula.clauses)
