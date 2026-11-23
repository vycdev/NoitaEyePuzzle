"""Native integer model for the practice deck's width-four move law."""
from dataclasses import dataclass
from itertools import permutations

from ortools.sat.python import cp_model


WIDTH = 4
SEED = 1671
PATTERNS = [
    (k, *order, *range(k, WIDTH))
    for k in range(WIDTH + 1)
    for order in permutations(range(k))
    if all(i != j for i, j in enumerate(order))
]


def first_use(packet):
    return list(dict.fromkeys(x for body in packet['crib'] for x in body if x is not None))


def row_parameters(row):
    support = [site for site, source in enumerate(row) if site != source]
    count = len(support)
    return [count, *support, *([len(row)] * (WIDTH-count)),
            *(support.index(row[site]) for site in support), *range(count, WIDTH)]


@dataclass
class Move:
    count: object
    sites: list
    pattern: list
    moved: list

    @property
    def parameters(self):
        return [self.count, *self.sites, *self.pattern]


class PrefixModel:
    def __init__(self, packet):
        self.packet = packet
        self.n = n = packet['n']
        a, readers = packet['a'], packet['sites']
        assert readers == [n*x//a for x in range(a)]
        self.model = m = cp_model.CpModel()
        self.used = first_use(packet)
        self.reset, reset_positions = self.deck('reset')
        self.rows = [self.move(x) for x in range(a)]
        self.latent = [[] for _ in packet['crib']]
        for site, glyph in packet['names']:
            m.add(self.reset[site] == glyph)
        for x, row in packet['moves']:
            self.pin_row(x, row)

        for body, (plain, cipher) in enumerate(zip(packet['crib'], packet['ciphertext'], strict=True)):
            deck, positions = self.reset, reset_positions
            for t, (known, glyph) in enumerate(zip(plain, cipher, strict=True)):
                label = f'b{body}_t{t}'
                if known is None:
                    # Historical tiny controls also exercise masked reads.
                    letter = m.new_int_var(0, a-1, f'{label}_letter')
                    self.latent[body].append(letter)
                    site = m.new_int_var_from_domain(cp_model.Domain.from_values(readers), f'{label}_reader')
                    m.add_element(letter, readers, site)
                    move = None
                else:
                    site = readers[known]
                    move = self.rows[known]
                m.add_element(site, deck, glyph)
                m.add_element(glyph, positions, site)
                if t + 1 < len(plain):
                    next_deck, next_positions = self.deck(f'b{body}_t{t+1}')
                    self.advance(deck, next_deck, move if move is not None else self.choose_move(letter, label), label)
                    deck, positions = next_deck, next_positions

        order = self.used + [x for x in range(a) if x not in self.used]
        m.add_decision_strategy([var for x in self.used for var in self.rows[x].parameters],
                                cp_model.CHOOSE_FIRST, cp_model.SELECT_MIN_VALUE)
        m.add_decision_strategy(self.reset, cp_model.CHOOSE_FIRST, cp_model.SELECT_MIN_VALUE)
        if len(order) > len(self.used):
            m.add_decision_strategy([var for x in order[len(self.used):] for var in self.rows[x].parameters],
                                    cp_model.CHOOSE_FIRST, cp_model.SELECT_MIN_VALUE)

    def deck(self, name):
        m, n = self.model, self.n
        cards = [m.new_int_var(0, n-1, f'{name}_card{i}') for i in range(n)]
        positions = [m.new_int_var(0, n-1, f'{name}_pos{i}') for i in range(n)]
        m.add_all_different(cards)
        m.add_inverse(cards, positions)
        return cards, positions

    def move(self, x):
        m, n = self.model, self.n
        count = m.new_int_var_from_domain(cp_model.Domain.from_values([0, *range(2, min(n, WIDTH)+1)]), f'x{x}_width')
        moved = [m.new_bool_var(f'x{x}_moved{i}') for i in range(n)]
        sites = [m.new_int_var(0, n, f'x{x}_site{i}') for i in range(WIDTH)]
        pattern = [m.new_int_var(0, WIDTH-1, f'x{x}_source{i}') for i in range(WIDTH)]
        m.add_allowed_assignments([count, *pattern], PATTERNS)
        m.add(sum(moved) == count)
        for i, site in enumerate(sites):
            active = m.new_bool_var(f'x{x}_active{i}')
            m.add(count >= i+1).only_enforce_if(active)
            m.add(count <= i).only_enforce_if(~active)
            m.add(site < n).only_enforce_if(active)
            m.add(site == n).only_enforce_if(~active)
            if i:
                m.add(sites[i-1] < site).only_enforce_if(active)
            m.add_element(site, [*moved, 1], 1)
        return Move(count, sites, pattern, moved)

    def choose_move(self, letter, name):
        m, n = self.model, self.n
        sites = [m.new_int_var(0, n, f'{name}_site{i}') for i in range(WIDTH)]
        pattern = [m.new_int_var(0, WIDTH-1, f'{name}_source{i}') for i in range(WIDTH)]
        moved = [m.new_bool_var(f'{name}_moved{i}') for i in range(n)]
        for destinations, field in ((sites, 'sites'), (pattern, 'pattern'), (moved, 'moved')):
            for i, destination in enumerate(destinations):
                m.add_element(letter, [getattr(row, field)[i] for row in self.rows], destination)
        return Move(None, sites, pattern, moved)

    def advance(self, prev, next_deck, move, name):
        m, n = self.model, self.n
        rotated = prev[1:] + prev[:1]
        incoming = [m.new_int_var(0, n, f'{name}_patch{i}_in') for i in range(WIDTH)]
        for i, (site, source_index) in enumerate(zip(move.sites, move.pattern, strict=True)):
            outgoing = m.new_int_var(0, n, f'{name}_patch{i}_out')
            m.add_element(site, [*rotated, n], incoming[i])
            m.add_element(source_index, incoming, outgoing)
            m.add_element(site, [*next_deck, n], outgoing)
        for old_card, new_card, moved in zip(rotated, next_deck, move.moved, strict=True):
            m.add(new_card == old_card).only_enforce_if(~moved)

    def pin_row(self, x, row):
        for var, val in zip(self.rows[x].parameters, row_parameters(row), strict=True):
            self.model.add(var == val)

    def pin_key(self, key):
        for var, val in zip(self.reset, key['q'], strict=True):
            self.model.add(var == val)
        for x, row in enumerate(key['T']):
            self.pin_row(x, row)

    def exclude_used_rows(self, key):
        self.model.add_forbidden_assignments(
            [var for x in self.used for var in self.rows[x].parameters],
            [[val for x in self.used for val in row_parameters(key['T'][x])]],
        )

    def key(self, solution):
        rows = []
        for move in self.rows:
            count = solution.value(move.count)
            sites = [solution.value(var) for var in move.sites[:count]]
            row = list(range(self.n))
            for site, source in zip(sites, move.pattern[:count], strict=True):
                row[site] = sites[solution.value(source)]
            rows.append(row)
        text = [
            [next(unknown) if x is None else x for x in body]
            for body, unknown in zip(self.packet['crib'],
                                     (iter(solution.value(var) for var in row) for row in self.latent),
                                     strict=True)
        ]
        return dict(q=[solution.value(var) for var in self.reset], T=rows,
                    plaintext=text, sites=self.packet['sites'])


def new_solver(seconds, *, enumerate_all=False, verbose=False):
    solver = cp_model.CpSolver()
    params = solver.parameters
    params.num_workers = 1
    params.random_seed = SEED
    params.search_branching = cp_model.FIXED_SEARCH
    params.cp_model_probing_level = 0
    params.max_time_in_seconds = max(0.001, seconds)
    params.max_memory_in_mb = 6144
    params.enumerate_all_solutions = enumerate_all
    params.log_search_progress = verbose
    return solver
