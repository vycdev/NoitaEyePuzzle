"""Compare the W4 reader's legal semantic keys with direct finite enumeration."""

from functools import cache
from hashlib import sha256
from itertools import combinations, permutations, product
from random import Random
from sys import argv
from time import process_time

from sw1853_run import OUT, WORK, begin, checked, checkpoint, setup

if __name__ == '__main__':
    setup()

from cg1426_pool import MeteredFormula
from fs1811_repair import prefix
from ft1578_runtime import awake, pin, read
from sw1853_reader import Paths, certify, complete, discrepancies, move_shape, requirements, search, seed
from wt1694_solver import solver_for

TOY_SEED = 18530071
SHUFFLE_SEED = 18530073


@cache
def direct_rows(n):
    row = tuple(range(n))
    rows = []
    for size in range(5):
        for changed in combinations(row, size):
            for source in permutations(changed):
                if all(dst != src for dst, src in zip(changed, source, strict=True)):
                    correspondence = dict(zip(changed, source, strict=True))
                    rows.append(tuple(correspondence.get(i, i) for i in row))
    return tuple(rows)


def direct_encode(text, reset, rows, sites):
    result = []
    for body in text:
        deck, emitted = reset, []
        for letter in body:
            emitted.append(deck[sites[letter]])
            advanced = deck[1:] + deck[:1]
            deck = tuple(advanced[before] for before in rows[letter])
        result.append(emitted)
    return result


def direct_reads(packet, sites, reset, row):
    n = packet['n']
    for knowns, glyphs in zip(packet['crib'], packet['ciphertext'], strict=True):
        deck = reset
        for known, glyph in zip(knowns, glyphs, strict=True):
            if deck[sites[0]] == glyph:
                letter = 0
            elif deck[sites[1]] == glyph:
                letter = 1
            else:
                return False
            if known is not None and known != letter:
                return False
            advanced = deck[1:] + deck[:1]
            deck = tuple(advanced[i] for i in row) if letter else advanced
    return True


def oracle(packet, menus):
    n = packet['n']
    names = dict(packet['names'])
    vacant = [i for i in range(n) if i not in names]
    glyphs = sorted(set(range(n)) - set(names.values()))
    resets = []
    for rest in permutations(glyphs):
        filled = names | dict(zip(vacant, rest, strict=True))
        resets.append(tuple(filled[i] for i in range(n)))
    return {(sites, reset, row) for sites in product(*menus) if (sites[0] - sites[1]) % n not in (0, 1, n - 1)
            for reset in resets for row in direct_rows(n) if direct_reads(packet, sites, reset, row)}


def reader_keys(packet, menus, *, bootstrap=True):
    supplied = prefix(packet)
    required = requirements(supplied)
    seen, refinements = set(), 0
    with solver_for('stock') as solver:
        formula = MeteredFormula(solver)
        paths = Paths(formula, packet, menus)
        if bootstrap:
            seed(paths, supplied, required)
        while solver.solve():
            key, signature = paths.key(solver.get_model())
            added = discrepancies(paths, supplied, key, required)
            refinements += added
            if added:
                continue
            if found := complete(packet, key):
                certify(packet, found)
                semantic = tuple(key['sites']), tuple(key['q']), tuple(key['T'][1])
                assert semantic not in seen
                seen.add(semantic)
            formula.add(*(-lit for lit in signature))
    return seen, refinements


def toy_input(n, rng, trial, sites):
    row = rng.choice(direct_rows(n))
    degree = (0, 2, 3, 4)[trial % 4]
    while sum(i != j for i, j in enumerate(row)) != degree:
        row = rng.choice(direct_rows(n))
    reset = tuple(rng.sample(range(n), n))
    rows = (tuple(range(n)), row)
    omitted = set(rng.sample(range(n), 2 + trial % 2))
    names = [[i, glyph] for i, glyph in enumerate(reset) if i not in omitted]
    length = 5 + trial % 7
    text = [[rng.randrange(2) for _ in range(length)] for _ in range(3)]
    cipher = direct_encode(text, reset, rows, sites)
    if trial % 5 == 0:
        at = rng.randrange(length)
        cipher[0][at] = (cipher[0][at] + 1) % n
    if trial % 5 == 1:
        text[2][-2:] = [None, None]
    return dict(a=2, n=n, names=names, moves=[], crib=text, ciphertext=cipher)


def toys():
    end = begin(1)
    rng = Random(TOY_SEED)
    digest, cases, matched, positive, refinements = sha256(), [], 0, 0, 0
    for n in (7, 9, 11, 13):
        layouts = [(i, j) for i, j in product(range(n), repeat=2) if (i - j) % n not in (0, 1, n - 1)]
        fixed_cases = []
        for trial, sites in enumerate(rng.sample(layouts, min(32, len(layouts)))):
            assert awake() < end
            packet = toy_input(n, rng, trial, sites)
            fixed_cases.append((packet, [[s] for s in sites]))
        for trial, (packet, menus) in enumerate(fixed_cases):
            for check, choices in [('fixed', menus), *([('free', [list(range(n))] * 2)]
                                                        if trial < 2 and n <= 9 else [])]:
                expected = oracle(packet, choices)
                found, added = reader_keys(packet, choices, bootstrap=check == 'fixed')
                assert found == expected, (n, trial, check, found - expected, expected - found)
                digest.update(repr(sorted(found)).encode())
                matched += check == 'fixed'
                positive += bool(found)
                refinements += added
                cases.append(dict(n=n, trial=trial, check=check, legal_keys=len(found), added_paths=added))
        print('toy deck', n, 'matched', matched, flush=True)
    assert matched >= 100 and refinements > 0
    checkpoint('STAGE1_TOYS', status='PASS', fixed_layouts=matched, free_site_packets=len(cases) - matched,
               feasible=positive, keyless=len(cases) - positive, lazy_refinements=refinements,
               key_sets_sha256=digest.hexdigest(), seed=TOY_SEED, cases=cases)


def shuffle(packet, seed_value):
    rng = Random(seed_value)
    bodies = [row.copy() for row in packet['ciphertext']]
    for row in bodies:
        rng.shuffle(row)
    assert bodies != packet['ciphertext']
    return packet | dict(ciphertext=bodies)


def archive():
    from sw1853_run import ROOT

    record = read(ROOT / 'results/w4repair_1784_20261125/DECISION_en-B.json')
    roots = (ROOT, ROOT.parent / 'NoitaEyePuzzle')
    archived = checked(record['packet'], roots)
    key = checked(record['witness'], roots)
    packet = {k: archived[k] for k in ('n', 'a', 'names', 'moves', 'ciphertext')}
    packet['crib'] = key['plaintext']
    key['sites'] = archived['sites']
    assert certify(packet, key)['letters'] == 1027
    return packet, key, record


def witness():
    from cw1656_worker import timed_solver
    from fs1811_repair import solve

    end = begin(1)
    packet, key, record = archive()
    supplied = prefix(packet)
    required = requirements(supplied)
    began = process_time()
    with solver_for('stock') as solver, timed_solver(solver, WORK / 'deadline.dylib') as (timer, _):
        formula = MeteredFormula(solver)
        paths = Paths(formula, packet, [list(range(packet['n']))] * packet['a'])
        seed(paths, supplied, required)
        for _, route, *_ in required[-8:]:
            paths.relation(route, True)
        assert solve(solver, timer, paths.witness_pins(key), end, began + 180) is True
        actual, _ = paths.key(solver.get_model())
        assert complete(packet, actual) == key
        counts = formula.counts()
    checkpoint('STAGE1_W4_WITNESS', status='PASS', packet=record['packet'], witness=record['witness'],
               replay=certify(packet, key), shape_count=len({move_shape(row)[1] for row in key['T']}),
               longest_checked_hops=required[-1][0], formula=counts, cpu_seconds=round(process_time() - began, 6))


def control():
    end = begin(1)
    packet, _, record = archive()
    changed = shuffle(packet, SHUFFLE_SEED)
    result = WORK / 'workers/control-shuffle.json'
    started = process_time()
    search(changed, result, end, 120, WORK / 'deadline.dylib')
    outcome = read(result)
    assert outcome['status'] == 'PROVED_KEYLESS' and 'key' not in outcome
    before, after = outcome['proof']['positions']
    m, t = before
    j, u = after
    assert t == u and changed['crib'][m][:t] == changed['crib'][j][:u]
    x, y = changed['crib'][m][t], changed['crib'][j][u]
    g, h = changed['ciphertext'][m][t], changed['ciphertext'][j][u]
    assert (x == y) != (g == h)
    checkpoint('STAGE1_SHUFFLE', status='PASS', seed=SHUFFLE_SEED, control_source=record['packet'],
               proof=outcome['proof'], cpu_seconds=round(process_time() - started, 6), output=pin(result))


if __name__ == '__main__':
    {'toys': toys, 'control': control, 'witness': witness}[argv[1]]()
