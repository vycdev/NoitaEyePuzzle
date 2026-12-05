"""Literal small decks and seeded full-size controls for the two solvers."""

from collections import Counter
from itertools import permutations, product
from random import Random
from time import process_time

from model import Model, check_witness, physical_rows
from replay import rebuild, replay
from solve import search


SEED = 20261205357


def canonical(*rows):
    seen = {}
    return tuple(tuple(seen.setdefault(x, len(seen)) for x in row) for row in rows)


def direct_trace(word, deck_size, moves):
    deck = tuple(range(deck_size))
    trace = []
    for action in word:
        deck = tuple(deck[i] for i in moves[action])
        trace.append(deck[0])
    return tuple(trace)


def literal_oracle(prime):
    words = tuple(tuple(bits) for size in range(1, 4) for bits in product(range(2), repeat=size))
    menus = tuple(product(range(len(words)), repeat=2))
    possible = {menu: set() for menu in menus}
    dihedral = {menu: set() for menu in menus}
    permitted = {tuple((sign * x + b) % prime for x in range(prime))
                 for sign, b in product((-1, 1), range(prime))}
    for moves in product(tuple(permutations(range(prime))), repeat=2):
        traces = [direct_trace(word, prime, moves) for word in words]
        legal = all(move in permitted for move in moves)
        for i, j in menus:
            key = canonical(traces[i], traces[j])
            if max(map(max, key)) < 1:
                continue
            possible[i, j].add(key)
            if legal:
                dihedral[i, j].add(key)
    return words, possible, dihedral


def chart_oracle(words, rows, prime):
    count = len(set().union(*rows))
    for extra in permutations(range(2, prime), count - 2):
        coords = (0, 1, *extra)
        for top in range(prime):
            observed = {0: set(), 1: set()}
            for word, row in zip(words, rows):
                positions = (top, *(coords[c] for c in row))
                for a, old, new in zip(word, positions, positions[1:]):
                    distance = min((old - new) % prime, (new - old) % prime)
                    observed[a].add(distance)
            if max(map(len, observed.values())) <= 1:
                return True
    return False


def tiny(prime):
    words, possible, dihedral = literal_oracle(prime)
    counts = Counter()
    distinctions = {}
    for (i, j), traces in possible.items():
        pair = (words[i], words[j])
        for rows in sorted(traces):
            model = Model(pair, rows, prime)
            independent = rebuild(pair, rows, prime)
            assert model.steps == independent.steps and model.clauses == independent.clauses
            expected = chart_oracle(pair, rows, prime)
            relaxed = search(model, False)
            replay(independent, relaxed, False)
            assert (relaxed['status'] == 'FEASIBLE') == expected
            counts['relaxed_yes' if expected else 'relaxed_no'] += 1
            coupled = search(model, True)
            replay(independent, coupled, True)
            full = rows in dihedral[i, j]
            assert (coupled['status'] == 'FEASIBLE') == full, (prime, pair, rows, coupled)
            counts['full_yes' if full else 'full_no'] += 1
            counts['relaxed_only'] += expected and not full
            counts['all_sites'] += len(model.cards) == prime
            if expected and not full and 'relaxed_only_example' not in distinctions:
                distinctions['relaxed_only_example'] = {
                    'words': pair, 'rows': rows, 'relaxation': relaxed, 'full': coupled}
            if full and coupled['witness']['start'] in coupled['witness']['coordinates'].values():
                counts['start_coincides'] += 1
            if full and any(step.previous == step.current for step in model.steps):
                counts['zero_displacement'] += 1
    assert counts['start_coincides'] and counts['zero_displacement']
    assert bool(counts['relaxed_only']) == (prime == 5)
    return {'menu_word_pairs': len(possible), **counts, **distinctions}


def normalized_witness(deck, top, shifts, rows, prime):
    used = sorted(set().union(*rows))
    sites = {glyph: x for x, glyph in enumerate(deck)}
    a, b = map(sites.__getitem__, used[:2])
    scale = pow((b - a) % prime, -1, prime)
    return {'coordinates': {glyph: ((sites[glyph] - a) * scale) % prime for glyph in used},
            'start': (top - a) * scale % prime,
            'moves': {action: [sign, (shift + (sign - 1) * a) * scale % prime]
                      for action, (sign, shift) in shifts.items()}}


def full_size():
    prime = 83
    rng = Random(SEED)
    receipts = []
    for index in range(4):
        words = tuple(tuple(rng.randrange(5) for _ in range(114)) for _ in range(9))
        deck = rng.sample(range(prime), prime)
        top = rng.randrange(prime)
        shifts = {action: [(-1) ** ((action + index) % 2), rng.randrange(1, prime)] for action in range(5)}
        dihedral = {a: [(sign * x + shift) % prime for x in range(prime)]
                    for a, (sign, shift) in shifts.items()}
        arbitrary = {a: rng.sample(range(prime), prime) for a in range(5)}
        for name, actions in (('dihedral', dihedral), ('arbitrary', arbitrary)):
            started = process_time()
            rows = physical_rows(words, deck, actions, top)
            assert len(set().union(*rows)) == prime
            model = Model(words, rows, prime)
            independent = rebuild(words, rows, prime)
            assert model.steps == independent.steps and model.clauses == independent.clauses
            for word, row in zip(words, rows):
                state, observed = deck[:], []
                for action in word:
                    state = [state[i] for i in actions[action]]
                    observed.append(state[top])
                assert tuple(observed) == row
            relaxed = search(model, False, started + 25)
            relaxed_check = replay(independent, relaxed, False, started + 30)
            if name == 'dihedral':
                planted = normalized_witness(deck, top, shifts, rows, prime)
                supplied = check_witness(words, rows, prime, planted, True)
                assert relaxed['status'] == 'FEASIBLE'
                full = search(model, True, started + 50)
                assert full['status'] == 'FEASIBLE'
                coupled = replay(independent, full, True, started + 60)
                if index == 0:
                    altered = normalized_witness(deck, top, shifts, rows, prime)
                    altered['moves'][0][1] = (altered['moves'][0][1] + 1) % prime
                    reject(lambda: check_witness(words, rows, prime, altered, True))
            else:
                assert relaxed['status'] == 'UNSAT'
                supplied = coupled = full = None
                if index == 0:
                    assert 'geometry' in relaxed
                    kind, used, vertices = relaxed['geometry']
                    reject(lambda: replay(model, {**relaxed, 'geometry': [kind, used, vertices[:-1]]}, False))
            receipts.append({'index': index, 'kind': name, 'relaxation': relaxed, 'replay': relaxed_check,
                             'planted_replay': supplied, 'full': full, 'coupled_replay': coupled,
                             'cpu_seconds': process_time() - started})
    return receipts


def reject(operation):
    try:
        operation()
    except (AssertionError, ValueError):
        return
    raise AssertionError('corruption passed')


def controls():
    started = process_time()
    return {'seed': SEED, 'tiny': {p: tiny(p) for p in (3, 5)}, 'full_size': full_size(),
            'corruptions_rejected': 2, 'cpu_seconds': process_time() - started}
