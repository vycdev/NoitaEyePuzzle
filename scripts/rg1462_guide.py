"""Five-gram beam whose prefixes carry concrete legal endpoint traces."""
from dataclasses import dataclass
from functools import cache
from itertools import combinations

from ortools.sat.python import cp_model

from er1459_model import cp_solver
from nm1399_run import legal_row
from rg1462_common import awake
from te1444_model import fixed
from to1442_search import record

WIDTH = 24
ROW_LIMIT = 48
GUIDE_SECONDS = 60
FEASIBILITY_SECONDS = 30


@dataclass
class Prefix:
    letters: tuple
    deck: tuple
    rows: tuple
    score: float
    code: int


def endpoint_rows(fill, letter, end):
    """Yield endpoint menu entries that fit the frozen projected row domains."""
    n = fill.n
    allowed = [set(fill.domain(variable)) for variable in fill.rows[letter]]
    identity = tuple(range(n))
    if all(i in allowed[i] for i in range(n)):
        yield identity
    if letter == 0:
        return
    support = [i for i, domain in enumerate(allowed) if domain - {i}]
    required = {i for i in support if i not in allowed[i]}

    def candidate(points, routes):
        if required.difference(points) or any(source not in allowed[dest]
                                              for dest, source in zip(points, routes, strict=True)):
            return None
        row = list(identity)
        for dest, source in zip(points, routes, strict=True):
            row[dest] = source
        return tuple(row) if legal_row(row, n, fill.case.readers, letter) else None

    for u, v, w in combinations(support, 3):
        if awake() >= end:
            return
        for routes in ((v, w, u), (w, u, v)):
            row = candidate((u, v, w), routes)
            if row is not None:
                yield row
    for u, v, w, z in combinations(support, 4):
        if awake() >= end:
            return
        for routes in ((v, u, z, w), (w, z, u, v), (z, w, v, u)):
            row = candidate((u, v, w, z), routes)
            if row is not None:
                yield row


def guide(fill, case, language, outside, seed, deadline):
    began = awake()
    end = min(began + GUIDE_SECONDS, deadline - 6)
    message, start = fill.message, fill.start
    notes = dict(width=WIDTH, row_limit=ROW_LIMIT, prefixes_checked=0, reached=0)
    if seed is None:
        cp = cp_solver(max(.001, min(FEASIBILITY_SECONDS, end - awake())))
        cp.parameters.stop_after_first_solution = True
        status = cp.solve(fill.model)
        assert status not in (cp_model.INFEASIBLE, cp_model.MODEL_INVALID), cp.response_stats()
        notes["initial_feasibility"] = cp.status_name(status)
        if status in (cp_model.FEASIBLE, cp_model.OPTIMAL):
            seed = fill.extract(cp)
            record(case, seed)
    if seed is None:
        return None, (), notes | {"seconds": awake() - began}

    n = case.n
    q = tuple(seed["q"])
    cipher, readers = case.ciphertext, case.readers
    letter_at = {site: x for x, site in enumerate(readers)}
    modulus = 27**5
    tables, offsets = language.tables[5], language.offsets[5]
    code = 0
    for letter in outside[message]:
        code = (code * 27 + letter) % modulus

    @cache
    def endpoints(row):
        return tuple((dest, (source + 1) % n) for dest, source in enumerate(row) if dest != source)

    def advance(deck, row):
        after = list(deck[1:]) + [deck[0]]
        for dest, source in endpoints(row):
            after[dest] = deck[source]
        return tuple(after)

    def trace(rows, m, letters):
        deck = q
        for x, glyph in zip(letters, cipher[m]):
            if deck[readers[x]] != glyph:
                return None
            deck = advance(deck, rows[x])
        return deck

    @cache
    def outside_legal(rows):
        return all(trace(rows, m, letters) is not None for m, letters in enumerate(outside))

    @cache
    def menu(letter):
        rows = []
        for row in endpoint_rows(fill, letter, end):
            rows.append(row)
            if len(rows) == ROW_LIMIT:
                break
        return rows

    initial_rows = tuple(tuple(row) for row in seed["T"])
    initial_deck = trace(initial_rows, message, outside[message])
    assert initial_deck is not None and outside_legal(initial_rows)
    beam = [Prefix((), initial_deck, initial_rows, 0.0, code)]
    for i in range(start, len(cipher[message])):
        if awake() >= end:
            break
        retained = {}
        glyph = cipher[message][i]
        for state in beam:
            x = letter_at.get(state.deck.index(glyph))
            if x is None:
                continue
            letters = state.letters + (x,)
            code = (state.code * 27 + x) % modulus
            score = state.score + float(tables[offsets[i] + code])
            for row in (state.rows[x], *menu(x)):
                if awake() >= end:
                    break
                rows = state.rows[:x] + (row,) + state.rows[x+1:]
                identity = letters, rows
                if identity in retained:
                    continue
                if row == state.rows[x]:
                    now = advance(state.deck, row)
                else:
                    notes["prefixes_checked"] += 1
                    if not outside_legal(rows):
                        continue
                    now = trace(rows, message, outside[message] + list(letters))
                    if now is None:
                        continue
                retained[identity] = Prefix(letters, now, rows, score, code)
        if not retained:
            break
        beam = sorted(retained.values(), key=lambda p: -p.score)[:WIDTH]
        notes["reached"] = len(beam[0].letters)
    preferred = beam[0].letters
    if len(preferred) == len(cipher[message]) - start:
        best = beam[0]
        complete = [list(line) for line in outside]
        complete[message].extend(best.letters)
        key = dict(q=list(q), T=list(map(list, best.rows)), plaintext=complete)
        record(case, key)
        if language.score(complete) > language.score(seed["plaintext"]):
            seed = key
    notes.update(seconds=awake() - began, beam_complete=len(preferred) == len(cipher[message]) - start,
                 beam_survivors=len(beam))
    return seed, preferred, notes


def branching_strategy(fill, preferred):
    """Try each witnessed letter first while retaining every other domain value."""
    choices = []
    for group, letter in zip(fill.groups, preferred):
        if fixed(group):
            assert group == letter
            continue
        assert letter in fill.domain(group)
        flag = fill.model.new_bool_var("guide_preference")
        fill.model.add(group == letter).only_enforce_if(flag)
        fill.model.add(group != letter).only_enforce_if(~flag)
        if group.index in fill.hints:
            fill.model.add_hint(flag, int(fill.hints[group.index] == letter))
        choices.append(flag)
    if choices:
        fill.model.add_decision_strategy(choices, cp_model.CHOOSE_FIRST, cp_model.SELECT_MAX_VALUE)
    return len(choices)
