"""Count projected Separator moves and prove crib backbones by SAT counterexamples."""
from hashlib import sha256
from itertools import chain, combinations, permutations
from time import process_time

from cc2123_common import awake
from sb2005_model import BoundJoin, build

COUNT_CAP = 10_000


class LegalOpening(BoundJoin):
    """Add universal no-double rules to the shared exact opening formula."""
    def __init__(self, case, geometry, preparation, mode):
        super().__init__(case, geometry, preparation, mode)
        n, s = self.n, self.space_site
        for location, occupied in self.bank.items():
            neighbor = self.bank.get((location + 1) % n)
            if neighbor is not None:
                self.f.add([-occupied, -neighbor])
            source = (s - 1) % n
            if source in self.moves[location]:
                wire = self.moves[location][source]
                self.f.add([-occupied] if wire is None else [-occupied, -wire])


def make_case(ciphertext, prefixes, n, readers, width):
    assert len(ciphertext) == len(prefixes)
    clipped = [row[:len(pre)] for row, pre in zip(ciphertext, prefixes, strict=True)]
    return dict(n=n, reader_count=readers, space_site=0, width=width,
                ciphertext=clipped, prefixes=prefixes)


def valid_bank(case, sites, move):
    n, s = case['n'], case['space_site']
    bank = set(sites)
    return (len(bank) == len(sites) == case['reader_count'] and sites[-1] == s
            and all((p + 1) % n not in bank and move[p] != (s - 1) % n for p in bank))


def verify_opening(case, deck, sites, move):
    n = case['n']
    assert sorted(deck) == sorted(move) == list(range(n))
    assert sum(p != q for p, q in enumerate(move)) == case['width']
    assert valid_bank(case, sites, move)
    for text, cipher in zip(case['prefixes'], case['ciphertext'], strict=True):
        state = list(deck)
        for token, glyph in zip(text, cipher, strict=True):
            assert state[sites[token]] == glyph
            state = state[1:] + state[:1]
            if token == len(sites) - 1:
                state = [state[p] for p in move]


def alternative_moves(case, sites, move, tick):
    """Enumerate an exact subfamily by keeping every wire a crib read follows."""
    n, space = case['n'], len(sites) - 1
    touched = set()
    for text in case['prefixes']:
        for i, token in enumerate(text):
            slot = sites[token]
            for earlier in reversed(text[:i]):
                if earlier == space:
                    touched.add(slot)
                    slot = move[slot]
                slot = (slot + 1) % n
    destinations = set(range(n)) - touched
    sources = set(range(n)) - {move[d] for d in touched}
    shared = destinations & sources
    required_dst = destinations - shared
    required_src = sources - shared
    needed = case['width'] - sum(move[d] != d for d in touched) - len(required_dst)
    bank = set(sites)
    bad = (sites[-1] - 1) % n
    row = list(move)
    for moved in combinations(sorted(shared), needed):
        tick()
        active = set(moved)
        for d in shared - active:
            row[d] = d
        remaining = tuple(sorted(required_src | active))
        choices = {d: set(remaining) - {d} - ({bad} if d in bank else set())
                   for d in required_dst | active}
        order = sorted(choices, key=lambda d: (len(choices[d]), d))

        def assign(index, origins):
            if index == len(order):
                yield tuple(row)
                return
            d = order[index]
            for src in sorted(choices[d] & origins):
                row[d] = src
                yield from assign(index + 1, origins - {src})

        if all(d not in bank or d != bad for d in shared - active):
            yield from assign(0, set(remaining))


def brute(case):
    """Independent small physical oracle, covering all deck fills and legal keys."""
    slots = tuple(range(case['n']))
    datasets = {}
    for sites_front in permutations(slots[1:], case['reader_count'] - 1):
        sites = (*sites_front, 0)
        if any((p + 1) % case['n'] in sites for p in sites):
            continue
        for move in permutations(slots):
            if (sum(a != b for a, b in zip(slots, move, strict=True)) != case['width']
                    or any(move[p] == case['n'] - 1 for p in sites)):
                continue
            cards = {}
            consistent = True
            for crib, cipher in zip(case['prefixes'], case['ciphertext'], strict=True):
                state = slots
                for token, glyph in zip(crib, cipher, strict=True):
                    origin = state[sites[token]]
                    if origin in cards and cards[origin] != glyph:
                        consistent = False
                        break
                    cards[origin] = glyph
                    state = state[1:] + state[:1]
                    if token == len(sites) - 1:
                        state = tuple(state[p] for p in move)
                if not consistent:
                    break
            if not consistent or len(set(cards.values())) != len(cards):
                continue
            for fill in permutations(set(slots) - set(cards.values())):
                filled = cards | dict(zip(sorted(set(slots) - set(cards)), fill, strict=True))
                deck = tuple(filled[p] for p in slots)
                datasets.setdefault(move, set()).add(deck)
    return datasets


def projection_backbone(rows):
    rows = iter(rows)
    first = next(rows, ())
    forced = dict(enumerate(first))
    for row in rows:
        for i in list(forced):
            if row[i] != forced[i]:
                del forced[i]
    return forced


class Cutoff(Exception):
    pass


class Census:
    def __init__(self, case, end, cpu_limit):
        self.case = case
        self.start = process_time()
        self.end = end
        self.deadline_cpu = self.start + cpu_limit
        self.total_calls = 0
        self.model = build(case, 'second', model_type=LegalOpening)
        self.solver = self.model.solver

    def close(self):
        self.solver.delete()

    def tick(self, limit=None):
        if process_time() >= min(self.deadline_cpu, limit or float('inf')) or awake() >= self.end:
            raise Cutoff

    def solve(self, limit=None, assumptions=()):
        while True:
            self.tick(limit)
            self.total_calls += 1
            self.solver.conf_budget(500)
            status = self.solver.solve_limited(assumptions=list(assumptions))
            if status is False:
                return None
            if status is True:
                values = set(lit for lit in self.solver.get_model() if lit > 0)
                model = self.model
                deck = tuple(next(g for g, var in row.items() if var in values) for row in model.reset_map)
                move = tuple(next(s for s, var in row.items() if var is None or var in values) for row in model.moves)
                sites = tuple(next(s for s, var in row.items() if var in values) for row in model.site)
                verify_opening(self.case, deck, sites, move)
                return deck, sites, move

    def wire_literals(self, move):
        return [row[s] for row, s in zip(self.model.moves, move, strict=True) if row[s] is not None]

    def differences(self, group, limit):
        """One UNSAT query proves every remaining literal in a group forced."""
        if not group:
            return None
        selector = self.model.f.new()
        self.model.f.add([-selector, *[-var for var in group]])
        try:
            return self.solve(limit, (selector,))
        finally:
            self.model.f.add([-selector])

    def measure(self, count_cap=COUNT_CAP, *, keep_moves=False):
        info = dict(status='UNKNOWN', count_status='UNKNOWN', count=0)
        total = self.deadline_cpu - self.start
        try:
            first = self.solve(self.start + .55 * total)
        except Cutoff:
            return info
        if first is None:
            return dict(status='UNSAT', count_status='EXACT', count=0)
        info['status'] = 'SAT'
        deck, sites, move = first
        deck_keep = dict(enumerate(deck))
        wire_keep = dict(enumerate(move))
        deck_forced, wire_forced = {}, {}
        all_rows = set()
        witness_hasher = sha256()
        model = self.model

        def register(q, row):
            for i in list(deck_keep):
                if q[i] != deck_keep[i]:
                    del deck_keep[i]
            for i in list(wire_keep):
                if row[i] != wire_keep[i]:
                    del wire_keep[i]

        def add(move_row):
            if move_row not in all_rows:
                all_rows.add(move_row)
                witness_hasher.update(bytes(move_row))
                register(deck, move_row)
                return True
            return False

        # Interchange unseen glyphs in the reset witness. They cannot change
        # a crib observation and therefore cannot be a forced reset card.
        missing = set(deck) - set(chain.from_iterable(self.case['ciphertext']))
        if len(missing) > 1:
            for i in list(deck_keep):
                if deck_keep[i] in missing:
                    del deck_keep[i]
        for i, s in list(wire_keep.items()):
            if model.moves[i][s] is None:
                wire_forced[i] = wire_keep.pop(i)
        add(move)
        try:
            for row in alternative_moves(self.case, sites, move,
                                         lambda: self.tick(self.start + .65 * total)):
                if len(all_rows) >= count_cap:
                    break
                if add(row):
                    verify_opening(self.case, deck, sites, row)
        except Cutoff:
            pass
        for remaining, settled, index, max_fraction in (
            (deck_keep, deck_forced, 0, .77),
            (wire_keep, wire_forced, 2, .88),
        ):
            limits = self.start + max_fraction * total
            try:
                while remaining:
                    lits = [(model.reset_map[i][v] if index == 0 else model.moves[i][v])
                            for i, v in remaining.items()]
                    counter = self.differences(lits, limits)
                    if counter is None:
                        settled.update(remaining)
                        remaining.clear()
                        break
                    q, _, alt = counter
                    register(q, alt)
            except Cutoff:
                pass
        if len(all_rows) < count_cap:
            for row in sorted(all_rows):
                model.f.add([-v for v in self.wire_literals(row)])
            try:
                while len(all_rows) < count_cap:
                    nxt = self.solve()
                    if nxt is None:
                        info['count_status'] = 'EXACT'
                        break
                    q, _, row = nxt
                    assert row not in all_rows
                    all_rows.add(row)
                    witness_hasher.update(bytes(row))
                    register(q, row)
                    model.f.add([-v for v in self.wire_literals(row)])
            except Cutoff:
                pass
        if len(all_rows) == count_cap:
            info['count_status'] = 'COUNT_CAP'
        info.update(count=len(all_rows), witness_moves_sha256=witness_hasher.hexdigest(),
                    forced_cards=deck_forced, unresolved_cards=sorted(deck_keep),
                    forced_wires=wire_forced, unresolved_wires=sorted(wire_keep),
                    example=dict(deck=deck, sites=sites, move=move), absolute_space_sites=self.case['n'])
        if keep_moves:
            info['moves'] = sorted(all_rows)
        return info
