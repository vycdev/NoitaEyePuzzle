"""Exact W4 transport with an injective one-hot reader map in ring coordinates."""
from collections import Counter
from itertools import permutations
from random import Random

from cg1426_pool import MeteredFormula, ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase
from fm1577_common import awake, encrypt, replay
from sc1409_replay_sat import TRUE
from sc1409_sat import FixedValues
from wl1585_coordinates import CoordinatePool, keys
from wr1580_toys import brute

TOY_SEED = 1587007


def histories(case):
    """Require a bijection between text and glyph histories on observed prefixes."""
    paths, known, ciphertext_for = [], {}, {(): ()}
    states = set()
    consistent = True
    adjacent = {}
    for text, glyphs in zip(case.crib, case.ciphertext, strict=True):
        assert None not in text and len(text) == len(glyphs) > 0
        path = [()]
        for i, (letter, glyph) in enumerate(zip(text, glyphs, strict=True)):
            states.add(path[-1])
            edge = path[-1] + (glyph,)
            path.append(edge)
            consistent &= known.setdefault(edge, letter) == letter
            consistent &= ciphertext_for.setdefault(tuple(text[:i+1]), edge) == edge
            if i:
                pair = text[i-1], letter
                equal = glyphs[i-1] == glyph
                consistent &= adjacent.setdefault(pair, equal) == equal
        paths.append(path)
    return paths, known, states, adjacent, consistent


class FreePool(CoordinatePool):
    """Use R1's W4 key matrices and bit-deck copies with a fixed cyclic advance."""

    def __init__(self, formula, case):
        self.law, self.formula, self.case = "W4", formula, case
        self.n, self.a = n, a = case.n, case.a
        assert 0 < a <= n and case.sites is None
        self.advance = list(range(1, n)) + [0]
        self.factors, self.deferred_copies = {}, []
        self.topology = Counter()
        self.blocked, self.deferred = {}, {}
        self.crib_phases, self.late_known, self.stock_links = None, set(), 0
        self.paths, self.known, states, adjacent, consistent = histories(case)
        if not consistent:
            formula.add()
            self.names, self.moves, self.decks, self.letters = None, [], {}, {}
            return

        full = (1 << n) - 1
        domains = [full] * ((a+1)*n)
        for letter, row in case.moves.items():
            assert sorted(row) == list(range(n)) and sum(i != v for i, v in enumerate(row)) <= 4
            domains[letter*n:(letter+1)*n] = [1 << self.advance[old] for old in row]
        for slot, glyph in case.names.items():
            domains[a*n+slot] = 1 << glyph
        self.names, self.moves = keys(formula, case, domains, self.advance)
        self.constant_route = [
            move.selected(set(), inverse=True)
            if all(len(row) == 1 for row in move.forward) and all(len(row) == 1 for row in move.inverse)
            else None
            for move in self.moves
        ]

        with formula.section("free_readers"):
            self.reader = [[formula.fresh() for _ in range(n)] for _ in range(a)]
            for row in self.reader:
                formula.exactly_one(row)
            for column in zip(*self.reader, strict=True):
                formula.amo(column)
        self.build_prefix([full] * (len(states)*n))
        self.prepare("A")
        self.add_adjacent(adjacent)
        assert not self.deferred_copies

    def emit(self, edge):
        if edge not in self.letters:
            letter, glyph = self.known[edge], edge[-1]
            deck = self.decks[edge[:-1]]
            with self.formula.section("free_emissions"):
                for slot, choice in enumerate(self.reader[letter]):
                    deck.observe(slot, glyph, choice)
            self.letters[edge] = {letter: TRUE}
            self.topology["emissions"] += 1
        return self.letters[edge]

    def add_adjacent(self, adjacent):
        # The same glyph returns iff the selected old reader moves to the
        # selected new reader. Its truth is independent of the starting deck.
        with self.formula.section("free_adjacent"):
            for (previous, current), equal in sorted(adjacent.items()):
                move = self.moves[previous]
                for old, before in enumerate(self.reader[previous]):
                    for new, after in enumerate(self.reader[current]):
                        if (previous == current) != (old == new):
                            continue
                        arc = move.forward[old].get(new, -TRUE)
                        observation = arc if equal else -arc
                        if before == after:
                            self.formula.add(-before, observation)
                        else:
                            self.formula.add(-before, -after, observation)
        self.topology["free_adjacent_pairs"] = len(adjacent)

    def extract(self, values):
        cert, _ = self.candidate(values)
        cert["plaintext"] = self.case.crib
        cert["readers"] = [next(slot for slot, lit in enumerate(row) if lit in values)
                           for row in self.reader]
        return cert

    def block_key(self, cert):
        named = [row[glyph] for row, glyph in zip(self.names.forward, cert["q"], strict=True)]
        arcs = [move.inverse[dest][self.advance[old]]
                for move, row in zip(self.moves, cert["T"], strict=True)
                for dest, old in enumerate(row)]
        readers = [row[slot] for row, slot in zip(self.reader, cert["readers"], strict=True)]
        self.formula.add(*(-lit for lit in (*named, *arcs, *readers)))


def free_pool(solver, packet):
    case = LayoutCase(**(packet | {field: dict(packet[field]) for field in ("moves", "names")}))
    pool = FreePool(MeteredFormula(solver), case)
    solver.attach(pool)
    return pool


def signature(key):
    return tuple(key["readers"]), tuple(key["q"]), tuple(map(tuple, key["T"]))


def sat_keys(packet):
    with CheckedCadical() as solver:
        pool = free_pool(solver, packet)
        values = ProjectedModel(FixedValues(solver))
        observed = set()
        while solver.solve():
            key = pool.extract(values)
            assert replay(packet | {"sites": key["readers"]}, key, "W4") == len(packet["crib"])
            item = signature(key)
            assert item not in observed
            observed.add(item)
            pool.block_key(key)
    return observed


def toys():
    rng = Random(TOY_SEED)
    results = []
    for n in (5, 6, 7):
        start = awake()
        reader_maps = list(permutations(range(n), 2))
        moves = [(row, tuple((old+1) % n for old in row))
                 for row in permutations(range(n))
                 if sum(dest != old for dest, old in enumerate(row)) <= 4]
        q = rng.sample(range(n), n)
        rows = [list(range(n)), list(rng.choice(moves)[0])]
        text = [[rng.randrange(2) for _ in range(2*n+2)] for _ in range(4)]
        plant = dict(n=n, a=2, names=[], moves=[], crib=text, sites=None, lm="-",
                     source_model="-", ciphertext=encrypt(text, q, rows, rng.choice(reader_maps)))
        trials = [("plant", plant)]
        if n == 5:
            # Keep the same first letter for two messages and change one
            # first glyph, making an exact, easily checked contradiction.
            a, b = next((i, j) for i in range(len(text)) for j in range(i) if text[i][0] == text[j][0])
            conflict = [body[:] for body in plant["ciphertext"]]
            assert conflict[a][0] == conflict[b][0]
            conflict[a][0] = (conflict[a][0]+1) % n
            trials.append(("conflict", plant | {"ciphertext": conflict}))
        for label, packet in trials:
            expected = {(sites, reset, rows) for sites, keys_for_layout in
                        zip(reader_maps, brute(n, reader_maps, text, packet["ciphertext"], moves),
                            strict=True) for reset, rows in keys_for_layout}
            observed = sat_keys(packet)
            assert observed == expected, (n, label, len(expected-observed), len(observed-expected))
            assert bool(observed) == (label == "plant")
            results.append(dict(cards=n, label=label, reader_maps=len(reader_maps),
                                legal_move_rows=len(moves), row_pairs=len(reader_maps)*len(moves)**2,
                                models=len(observed), elapsed_from_size_start=awake()-start))
    return dict(status="PASS", seed=TOY_SEED, trials=results,
                total_row_pairs=sum(row["row_pairs"] for row in results))
