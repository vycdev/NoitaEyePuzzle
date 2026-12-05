"""Exact prefix and adjacent-difference systems for prime-size fixed-top traces."""

from collections import Counter, defaultdict
from itertools import combinations, product
from time import process_time


class BudgetReached(Exception):
    """The CPU limit leaves the unfinished inference unknown."""


def checkpoint(deadline):
    if process_time() >= deadline:
        raise BudgetReached


def add_scaled(target, source, scale, prime):
    for column, value in source.items():
        coefficient = (target.get(column, 0) + scale * value) % prime
        if coefficient:
            target[column] = coefficient
        else:
            target.pop(column, None)


class Echelon:
    """Sparse descending-pivot elimination, optionally with original-row lineage."""

    def __init__(self, prime):
        self.prime = prime
        self.pivots = {}

    def insert(self, row, origin=None):
        proof = {} if origin is None else {origin: 1}
        while row:
            pivot = max(row)
            assert pivot >= 0, "inconsistent gauge"
            previous = self.pivots.get(pivot)
            if previous is None:
                scale = pow(row[pivot], -1, self.prime)
                self.pivots[pivot] = (
                    {col: value * scale % self.prime for col, value in row.items()},
                    {index: value * scale % self.prime for index, value in proof.items()},
                )
                return
            previous_row, previous_proof = previous
            scale = -row[pivot]
            add_scaled(row, previous_row, scale, self.prime)
            if origin is not None:
                add_scaled(proof, previous_proof, scale, self.prime)

    def reduce(self, row):
        """Return the residual and the original rows subtracted from the query."""
        proof = {}
        residual = {}
        while row:
            pivot = max(row)
            previous = self.pivots.get(pivot)
            if previous is None:
                residual[pivot] = row.pop(pivot)
                continue
            previous_row, previous_proof = previous
            scale = row[pivot]
            add_scaled(row, previous_row, -scale, self.prime)
            add_scaled(proof, previous_proof, scale, self.prime)
        return residual, proof


def inventory(words, rows):
    assert len(words) == len(rows) and all(len(w) == len(r) for w, r in zip(words, rows))
    cards = tuple(sorted(set().union(*rows)))
    actions = tuple(dict.fromkeys(action for word in words for action in word))
    return cards, actions


def prefix_system(words, rows, prime, deadline=float("inf")):
    cards, actions = inventory(words, rows)
    card_index = {card: i for i, card in enumerate(cards, 1)}
    action_index = {action: i for i, action in enumerate(actions, len(cards) + 1)}
    system = Echelon(prime)
    for panel, (word, row) in enumerate(zip(words, rows)):
        negative_counts = {}
        for t, (action, card) in enumerate(zip(word, row), 1):
            checkpoint(deadline)
            col = action_index[action]
            add_scaled(negative_counts, {col: 1}, -1, prime)
            system.insert({**negative_counts, 0: prime - 1, card_index[card]: 1}, (panel, t))
    assert all(col in system.pivots for col in action_index.values())
    return system, cards, actions


def prefix_collisions(system, cards):
    """Evaluate every pair and certify enough edges to span each equality class."""
    groups = []
    pairs = set()
    certificates = []
    for first, second in combinations(range(1, len(cards) + 1), 2):
        residual, proof = system.reduce({first: 1, second: system.prime - 1})
        if not residual:
            pairs.add((cards[first - 1], cards[second - 1]))
            if not any(second in group for group in groups):
                group = next((group for group in groups if first in group), None)
                if group is None:
                    group = {first}
                    groups.append(group)
                group.add(second)
                certificates.append({
                    "cards": [cards[first - 1], cards[second - 1]],
                    "terms": [[p, t, coeff] for (p, t), coeff in sorted(proof.items())],
                })
    return pairs, certificates, [sorted(cards[col - 1] for col in group) for group in groups]


def independent_prefix_replay(certificates, words, rows, prime):
    """Combine literal prefix counts over the rederived CSV action words."""
    checked = set()
    term_count = 0
    for certificate in certificates:
        first, second = certificate["cards"]
        assert first != second and (first, second) not in checked
        combination = Counter()
        observed_cells = set()
        for panel, t, coefficient in certificate["terms"]:
            assert 0 < coefficient < prime and 0 <= panel < len(rows)
            assert 1 <= t <= len(rows[panel]) and (panel, t) not in observed_cells
            observed_cells.add((panel, t))
            combination["start", None] -= coefficient
            combination["glyph", rows[panel][t - 1]] += coefficient
            for action, count in Counter(words[panel][:t]).items():
                combination["action", action] -= coefficient * count
            term_count += 1
        remainder = {col: value % prime for col, value in combination.items() if value % prime}
        assert remainder == {("glyph", first): 1, ("glyph", second): prime - 1}
        checked.add((first, second))
    return term_count


def difference_rows(words, rows, cards, prime):
    """Use one representative displacement per action and no prefix sums."""
    index = {glyph: i for i, glyph in enumerate(cards, 1)}
    representatives = {}
    matrix = []
    for word, row in zip(words, rows):
        previous = 0
        for action, glyph in zip(word, row):
            current = index[glyph]
            earlier_previous, earlier_current = representatives.setdefault(action, (previous, current))
            if (previous, current) != (earlier_previous, earlier_current):
                equation = [0] * (len(cards) + 1)
                for col, signed in ((current, 1), (previous, -1),
                                    (earlier_current, -1), (earlier_previous, 1)):
                    equation[col] = (equation[col] + signed) % prime
                matrix.append(equation)
            previous = current
    return matrix


def dense_rref(matrix, columns, prime):
    """Independent ascending-pivot Gauss–Jordan elimination."""
    pivot_cols = []
    for col in range(columns):
        r = len(pivot_cols)
        pivot_at = next((i for i in range(r, len(matrix)) if matrix[i][col]), None)
        if pivot_at is None:
            continue
        matrix[r], matrix[pivot_at] = matrix[pivot_at], matrix[r]
        scale = pow(matrix[r][col], -1, prime)
        pivot_row = [value * scale % prime for value in matrix[r]]
        matrix[r] = pivot_row
        for i, values in enumerate(matrix):
            weight = values[col]
            if i != r and weight:
                matrix[i] = [(value - weight * v) % prime for value, v in zip(values, pivot_row)]
        pivot_cols.append(col)
    assert all(not any(row) for row in matrix[len(pivot_cols):]), "inconsistent gauge"
    return matrix[:len(pivot_cols)], pivot_cols


def independent_collisions(words, rows, cards, prime):
    equations = difference_rows(words, rows, cards, prime)
    reduced, pivots = dense_rref(equations, len(cards) + 1, prime)
    free = sorted(set(range(len(cards) + 1)) - set(pivots))
    forms = {col: tuple(int(col == parameter) for parameter in free) for col in free}
    for col, row in zip(pivots, reduced):
        forms[col] = tuple(-row[parameter] % prime for parameter in free)
    pairs = {(first, second) for i, first in enumerate(cards, 1)
             for j, second in enumerate(cards, 1) if i < j and forms[i] == forms[j]}
    return pairs, len(pivots)


def gauged_forms(system, card_count):
    """Use the glyph-only pivots plus the affine gauge, in free coefficients."""
    gauged = Echelon(system.prime)
    for pivot, (row, _) in system.pivots.items():
        if pivot <= card_count:
            gauged.insert(row.copy())
    gauged.insert({1: 1})
    gauged.insert({2: 1, -1: gauged.prime - 1})
    free = sorted(set(range(card_count + 1)) - set(gauged.pivots))
    column = {coord: idx for idx, coord in enumerate(free, 1)}
    forms = []
    for coord in range(card_count + 1):
        residual, _ = gauged.reduce({coord: 1})
        form = [0] * (len(free) + 1)
        for var, coeff in residual.items():
            idx = 0 if var == -1 else column[var]
            form[idx] = coeff
        forms.append(form)
    return forms


def evaluate(forms, coefficients, prime):
    return [sum(c * a for c, a in zip((1, *coefficients), form)) % prime for form in forms]


def find_injective(forms, prime, deadline=float("inf")):
    """Backtrack on free coefficients, pruning only a fully determined equality."""
    dimension = len(forms[0]) - 1
    constraints = defaultdict(list)
    for a, b in combinations(forms[1:], 2):
        difference = [(x - y) % prime for x, y in zip(a, b)]
        last = next((i for i in range(dimension, 0, -1) if difference[i]), 0)
        if not last:
            if not difference[0]:
                return None, 0
            continue
        scale = -pow(difference[last], -1, prime)
        constraint = (scale * difference[0] % prime,
                      tuple((i - 1, scale * difference[i] % prime)
                            for i in range(1, last) if difference[i]))
        constraints[last - 1].append(constraint)
    assignment = [0] * dimension
    nodes = 0

    def visit(depth):
        nonlocal nodes
        nodes += 1
        if nodes % 64 == 1:
            checkpoint(deadline)
        if depth == dimension:
            return tuple(assignment)
        forbidden = {(constant + sum(assignment[i] * c for i, c in terms)) % prime
                     for constant, terms in constraints[depth]}
        for value in range(prime):
            if value not in forbidden:
                assignment[depth] = value
                result = visit(depth + 1)
                if result is not None:
                    return result
        return None

    return visit(0), nodes


def independent_exhaustion(words, rows, cards, prime, deadline=float("inf")):
    """Enumerate a separately reduced, affine-gauged system without DFS pruning."""
    width = len(cards) + 1
    equations = [row + [0] for row in difference_rows(words, rows, cards, prime)]
    anchor = [0] * (width + 1)
    anchor[1] = 1
    unit = [0] * (width + 1)
    unit[2] = unit[-1] = 1
    reduced, pivots = dense_rref(equations + [anchor, unit], width, prime)
    return enumerate_gauge(reduced, pivots, width, prime, deadline)


def enumerate_gauge(reduced, pivots, width, prime, deadline=float("inf")):
    free = sorted(set(range(width)) - set(pivots))
    for count, values in enumerate(product(range(prime), repeat=len(free)), 1):
        if count % 64 == 1:
            checkpoint(deadline)
        coordinates = dict(zip(free, values))
        for col, row in zip(pivots, reduced):
            coordinates[col] = (row[-1] - sum(row[i] * coordinates[i] for i in free)) % prime
        if len({coordinates[col] for col in range(1, width)}) == width - 1:
            return False, count
    return True, prime ** len(free)


def scalar_witness(values, cards, words, rows, prime):
    start = values[0]
    coords = dict(zip(cards, values[1:]))
    translations = {}
    for word, row in zip(words, rows):
        previous = start
        for action, card in zip(word, row):
            current = coords[card]
            shift = (current - previous) % prime
            assert translations.setdefault(action, shift) == shift
            previous = current
    return start, coords, translations


def replay_deck(witness, words, rows, prime):
    """Move a complete deck by pullbacks and independently sum reverse prefixes."""
    start, coords, translations = witness
    assert 0 <= start < prime
    assert len(coords) == prime and set(coords.values()) == set(range(prime))
    assert set(translations) == set().union(*words)
    assert all(0 <= shift < prime for shift in translations.values())
    reset = [glyph for glyph, _ in sorted(coords.items(), key=lambda item: item[1])]
    checks = reverse_actions = 0
    for word, row in zip(words, rows):
        deck = reset[:]
        for i, (action, glyph) in enumerate(zip(word, row), 1):
            shift = translations[action]
            deck = deck[shift:] + deck[:shift]
            reverse_actions += i
            reverse_position = (start + sum(translations[a] for a in reversed(word[:i]))) % prime
            assert deck[start] == reset[reverse_position] == glyph
            checks += 1
    return {"physical_observations": checks, "reverse_actions": reverse_actions}
