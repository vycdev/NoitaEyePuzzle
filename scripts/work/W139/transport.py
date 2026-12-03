"""Exact local bank-transport feasibility and independent arithmetic replay."""

from collections import Counter
from functools import lru_cache
from itertools import permutations, product

A, B, J = 1, 2, 4
ANY = A | B | J
AB = A | B
REVERSE = (0, B, A, AB, J, B | J, A | J, ANY)
HALL_STEPS = tuple(
    (part, part ^ step)
    for step in (1, 2, 4, 8, 16, 32)
    for part in range(64)
    if part & step
)


class Transports:
    """All full 3x3 tables, represented by their six possibly nonzero cells."""

    def __init__(self, capacity):
        self.capacity = capacity
        self.cards = 2 * capacity + 1
        self.all_bits = (1 << (2 * capacity)) - 1
        self.categories = {}
        self.tables = {}
        self.indices = {}
        self.requirement_bits = {}
        self.allowed_edges = {}
        for route, incoming in enumerate((A, B)):
            self.categories[incoming] = ((A, A), (A, B), (B, A), (B, B), (J, B), (incoming, J))
            a_to_j = int(incoming == A)
            b_to_j = int(incoming == B)
            self.tables[incoming] = [
                (k, capacity - a_to_j - k, capacity - k, k - b_to_j, 1, 1)
                for k in range(b_to_j, capacity + b_to_j)
            ]
            self.indices[incoming] = [1 << i for i in range(route * capacity, (route + 1) * capacity)]
            self.allowed_edges[incoming] = {
                (before, after): sum(
                    1 << i for i, (origin, destination) in enumerate(self.categories[incoming])
                    if before & origin and after & destination
                )
                for before, after in product(range(8), repeat=2)
            }
            subset_limits = []
            for part in range(64):
                limits = [
                    sum(amount for i, amount in enumerate(table) if part & (1 << i))
                    for table in self.tables[incoming]
                ]
                subset_limits.append([
                    sum(bit for bit, limit in zip(self.indices[incoming], limits) if limit >= count)
                    for count in range(self.cards + 1)
                ])
            self.requirement_bits[incoming] = subset_limits

    def matrix(self, incoming, table):
        matrix = [[0] * 3 for _ in range(3)]
        for (origin, destination), amount in zip(self.categories[incoming], table):
            matrix[origin.bit_length() - 1][destination.bit_length() - 1] = amount
        return matrix

    def bit_for_matrix(self, matrix):
        incoming = A if matrix[0][2] else B
        table = tuple(matrix[a.bit_length() - 1][b.bit_length() - 1]
                      for a, b in self.categories[incoming])
        i = self.tables[incoming].index(table)
        assert matrix == self.matrix(incoming, table)
        return self.indices[incoming][i]

    def catalog(self):
        return [self.matrix(incoming, table)
                for incoming in (A, B) for table in self.tables[incoming]]

    def hall_support(self, before, after):
        # Apply Hall's condition on the category side in its demand form:
        # cards confined to any subset must fit inside that subset's capacity.
        pairs = Counter(zip(before, after))
        support = 0
        for incoming in (A, B):
            confined = [0] * 64
            for pair, count in pairs.items():
                confined[self.allowed_edges[incoming][pair]] += count
            for part, smaller in HALL_STEPS:
                confined[part] += confined[smaller]
            feasible = sum(self.indices[incoming])
            for lower_bounds, required in zip(self.requirement_bits[incoming], confined):
                if required:
                    feasible &= lower_bounds[required]
                    if not feasible:
                        break
            support |= feasible
        return support


def constrain_run(glyphs, start, end, cards):
    """Bank domain at a run's start, with neighboring separator emissions."""
    owners = [ANY] * cards
    for i, card in enumerate(glyphs[start:end]):
        owners[card] &= A if i % 2 == 0 else B
    if start:
        owners[glyphs[start - 1]] &= B
    if end < len(glyphs):
        owners[glyphs[end]] &= J
    return owners


def bank_domains(glyphs, left, separator, right, cards):
    before = constrain_run(glyphs, left, separator, cards)
    if (separator - left) % 2:
        before = [REVERSE[owner] for owner in before]
    after = constrain_run(glyphs, separator + 1, right, cards)
    return before, after


def replay_domains(glyphs, left, separator, right, cards):
    before, after = [ANY] * cards, [ANY] * cards
    clock = B
    for index in range(separator - 1, left - 1, -1):
        before[glyphs[index]] &= clock
        clock = AB ^ clock
    if left:
        before[glyphs[left - 1]] &= clock
    card = glyphs[separator]
    before[card] &= J
    after[card] &= B
    clock = A
    for index in range(separator + 1, right):
        after[glyphs[index]] &= clock
        clock = AB ^ clock
    if right < len(glyphs):
        after[glyphs[right]] &= J
    return before, after


def four_cell_possible(cells, fixed, row_a, row_b, column_a, column_b):
    aa, ab, ba, bb = (amount - used for amount, used in zip(cells, fixed))
    if min(aa, ab, ba, bb) < 0:
        return False

    # Place the row-constrained cards first. x and y count the portions
    # placed into destination A by rows A and B. Column-constrained cards
    # fit iff the interval of possible x+y meets their residual demands.
    x_low, x_high = max(0, row_a - ab), min(row_a, aa)
    y_low, y_high = max(0, row_b - bb), min(row_b, ba)
    low = row_a + row_b + column_b - ab - bb
    high = aa + ba - column_a
    return (x_low <= x_high and y_low <= y_high
            and max(x_low + y_low, low) <= min(x_high + y_high, high))


def replay_support(menu, before, after):
    """Choose the J edge explicitly, then solve the remaining 2x2 assignment."""
    if 0 in before or 0 in after or before.count(J) != 1:
        return 0
    j_origin = before.index(J)
    if not after[j_origin] & B:
        return 0
    pinned_j = [i for i, owner in enumerate(after) if owner == J]
    if len(pinned_j) > 1:
        return 0
    eligible = pinned_j or [i for i, owner in enumerate(after) if owner & J]
    groups = Counter((origin & AB, destination & AB)
                     for i, (origin, destination) in enumerate(zip(before, after)) if i != j_origin)
    support = 0
    for incoming in (A, B):
        choices = {(before[i] & AB, after[i] & AB)
                   for i in eligible if i != j_origin and before[i] & incoming}
        for choice in choices:
            groups[choice] -= 1
            if not any(count for (_, destination), count in groups.items() if not destination):
                fixed = [groups[a, b] for a, b in product((A, B), repeat=2)]
                leftovers = groups[A, AB], groups[B, AB], groups[AB, A], groups[AB, B]
                for bit, table in zip(menu.indices[incoming], menu.tables[incoming]):
                    if not (support & bit) and four_cell_possible(table[:4], fixed, *leftovers):
                        support |= bit
            groups[choice] += 1
    return support


def mask_boundaries(glyphs, spaces):
    return zip((0, *(i + 1 for i in spaces)), spaces, (*spaces[1:], len(glyphs)))


@lru_cache(maxsize=None)
def small_decks(capacity):
    return sorted(set(permutations((A,) * capacity + (B,) * capacity + (J,))))


def brute_boundary(glyphs, left, separator, right, menu):
    """Enumerate both banks of every card and check emissions by forward swaps."""
    preceding, following = [], []
    for initial in small_decks(menu.capacity):
        if left == 0 or initial[glyphs[left - 1]] == B:
            state = initial
            for card in glyphs[left:separator]:
                if state[card] != A:
                    break
                state = tuple(REVERSE[bank] for bank in state)
            else:
                if state[glyphs[separator]] == J:
                    preceding.append(state)
        if initial[glyphs[separator]] == B:
            state = initial
            for card in glyphs[separator + 1:right]:
                if state[card] != A:
                    break
                state = tuple(REVERSE[bank] for bank in state)
            else:
                if right == len(glyphs) or state[glyphs[right]] == J:
                    following.append(initial)
    support = 0
    for before, after in product(preceding, following):
        matrix = [[0] * 3 for _ in range(3)]
        for origin, destination in zip(before, after):
            matrix[origin.bit_length() - 1][destination.bit_length() - 1] += 1
        support |= menu.bit_for_matrix(matrix)
    return support


def exhaustive_audit():
    comparisons = {}
    for capacity, max_width in ((1, 5), (2, 3)):
        menu = Transports(capacity)
        touched = 0
        unique = set()
        for width in range(1, max_width + 1):
            for glyphs in product(range(menu.cards), repeat=width):
                for left in range(width):
                    for separator in range(left, width):
                        for right in range(separator + 1, width + 1):
                            cells = (left, separator, right, menu.cards)
                            domains = bank_domains(glyphs, *cells)
                            assert domains == replay_domains(glyphs, *cells)
                            exact = brute_boundary(glyphs, left, separator, right, menu)
                            pair = tuple(map(tuple, domains))
                            unique.add(pair)
                            assert exact == menu.hall_support(*domains) == replay_support(menu, *domains), (
                                glyphs, cells, domains, exact
                            )
                            touched += 1
        comparisons[str(capacity)] = {"boundaries": touched, "distinct_domain_pairs": len(unique)}
    return comparisons
