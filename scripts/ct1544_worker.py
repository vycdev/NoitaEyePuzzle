"""Append copy equalities to E+P and check the encoding on practice puzzles."""
from array import array
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from random import Random
import sys
from unittest.mock import patch

from pysat.solvers import Cadical300

from cl1466_checks import toy_root
from cl1466_engine import load_case
from ds1484_checks import banks, brute, signature
from ds1484_packets import decrypt, encrypt, legal_row, replay
from kn25_1493_checks import assumptions, check_key, extract
import kn25_1493_eager as eager
from sc1409_replay_io import Case, read, text_hash, verify, write
from sc1409_replay_sat import FALSE, TRUE, awake
from sc1409_sat import SEED

WORK = Path('generated/ct1544')
OUT = Path('results/copytie29_1544_20261121')
ARCHIVE = Path('results/agree360_1539_20261121')
ARM = 'E+P'


def ties():
    return read(OUT / 'TIES.json')['nonsingleton_classes']


def matches(text, groups):
    return all(len({text[b][t] for b, t in group}) == 1 for group in groups)


def add_equalities(model, groups):
    if not groups or model.names is None:
        return
    formula = model.formula
    with formula.section('copy_ties'):
        for (body, time), *partners in groups:
            anchor = model.letters[model.paths[body][time + 1]]
            for b, t in partners:
                other = model.letters[model.paths[b][t + 1]]
                # Each emission selects exactly one letter. Missing choices are false.
                for letter in sorted(anchor.keys() | other.keys()):
                    formula.equality(TRUE, anchor.get(letter, FALSE), other.get(letter, FALSE))


def tied_builder(base, groups):
    def build(solver, case, root, arm):
        model = base(solver, case, root, arm)
        add_equalities(model, groups)
        return model
    return build


def solve(packet, root, output, stop, invoked, tie_path, limit=400):
    started = awake()
    groups = read(tie_path)['nonsingleton_classes'] if tie_path else []
    with patch.object(eager, 'build', tied_builder(eager.build, groups)):
        eager.solve(load_case(packet), read(root), Path(output), stop, limit, started, invoked, ARM)


def toy_checks():
    rng = Random(1544007)
    n, a = 7, 2
    slots, readers = list(range(n)), (0, 3)
    results = []
    for attempt in range(100):
        moves = [list(rng.choice(rows)) for rows in banks(n, readers)]
        q = rng.sample(slots, n)
        names = {slot: q[slot] for slot in rng.sample(slots, 4)}
        text = [[1, 0], [1, 1, 0]]
        known = [[1, None], [1, None, None]]
        case = Case(n, a, names, {0: slots}, encrypt(text, q, moves, readers), known, '-', '-')
        choices = [[[0, 1], [1, 2]], [[0, 0], [1, 0], [1, 1]]]
        groups = [choices[len(results) % 2]]
        untied = brute(case)
        expected = {key: plain for key, plain in untied.items() if matches(plain, groups)}
        assert signature(q, moves) in expected
        if set(untied.values()) == set(expected.values()):
            continue
        actual = {}
        with Cadical300() as solver:
            model = tied_builder(eager.build, groups)(solver, case, toy_root(case), ARM)
            while solver.solve():
                key, pushes = extract(model, solver, 'eager')
                sig = signature(key['q'], key['T'])
                assert sig not in actual
                actual[sig] = tuple(map(tuple, key['plaintext']))
                model.block(key, pushes)
        assert actual == expected
        assert set(actual.values()) == set(expected.values())
        results.append(dict(attempt=attempt, ties=groups, untied_keys=len(untied), tied_keys=len(actual),
                            untied_texts=len(set(untied.values())), tied_texts=len(set(actual.values()))))
        if len(results) == 6:
            break
    assert len(results) == 6
    # Also exercise a contradictory equality between two known letters.
    case = replace(case, crib=[[1, 0], [1, None, None]])
    with Cadical300() as solver:
        tied_builder(eager.build, [[[0, 0], [0, 1]]])(solver, case, toy_root(case), ARM)
        assert not solver.solve()
    return dict(seed=1544007, cases=results, contradictory_known_letters='UNSAT')


class ClauseDigest:
    """Hash ordered clauses as native signed integers with zero delimiters."""

    def __init__(self):
        self.hash = sha256()
        self.buffer = array('i')

    def add_clause(self, clause):
        self.buffer.extend(clause)
        self.buffer.append(0)
        if len(self.buffer) >= 16384:
            self.hash.update(self.buffer)
            self.buffer = array('i')

    def set_phases(self, phases):
        pass

    def digest(self):
        self.hash.update(self.buffer)
        return self.hash.hexdigest()


def archive_specs():
    files = read(ARCHIVE / 'STAGE0.json')['files']['EN-B']
    seal = read(ARCHIVE / 'STAGE1_SEAL.json')['baseline-EN-B']
    return [verify(files['packet']), verify(files['root']), verify(seal['certificate_file'])]


def empty_digest():
    packet, root, _ = archive_specs()
    case, root_data = load_case(packet['path']), read(root['path'])
    observed = []
    for builder in (eager.build, tied_builder(eager.build, [])):
        sink = ClauseDigest()
        model = builder(sink, case, root_data, ARM)
        observed.append((model.formula.counts(), sink.digest()))
        del model
    expected = read(ARCHIVE / 'STAGE0.json')['supplied']['EN-B']['counts']
    assert observed[0] == observed[1] and observed[0][0] == expected
    return dict(native_sha256=observed[0][1], empty_ties_sha256=observed[1][1], counts=expected,
                stream='little-endian signed 32-bit literals with a zero after every clause',
                inputs=[packet, root])


def archive_replay(launched, stop):
    import json

    packet, root, certificates = archive_specs()
    dest = WORK / 'outputs/archive-trace.json'
    solve(packet['path'], root['path'], dest, stop - .8, launched, None, limit=1)
    raw = read(dest)
    assert raw['status'] == 'TEXT_LIMIT'
    [cert] = raw['certificates']
    with Path(certificates['path']).open() as stream:
        prior = json.loads(stream.readline())
    assert (cert['witness'], cert['text_sha256']) == (prior['witness'], prior['text_sha256'])
    case = load_case(packet['path'])
    flat = replay(case.packet(), cert['witness'])
    assert len(flat) == 1027
    return dict(input=packet, root=root, archive_pool=certificates, text_sha256=cert['text_sha256'],
                witness_exact=True, messages=9, characters=len(flat),
                first_seconds=cert['seconds'] + raw['solver_startup_seconds'],
                archived_first_seconds=read(ARCHIVE / 'STAGE1_SEAL.json')['baseline-EN-B']
                ['first_certificate_seconds'])


def supplied(label, known):
    stem = f'{label}-{known}'
    case = load_case(WORK / 'inputs' / f'{stem}.txt')
    root = read(WORK / 'inputs' / f'{stem}.root.json')
    key = read(WORK / 'answers' / f'{label}.json')
    groups = ties()
    assert matches(key['plaintext'], groups)
    with Cadical300() as solver:
        solver.configure({'seed': SEED})
        model = tied_builder(eager.build, groups)(solver, case, root, ARM)
        check_key(model, solver, key, 'eager')
        extra = model.formula.family_counts()['copy_ties']
        assert extra['clauses'] > 0
        return dict(status='SAT', counts=model.formula.counts(), tie_clauses=extra, messages=9)


def wrong_row():
    groups = ties()
    rng = Random(15447030)
    for label in ('en0', 'en1', 'fi0', 'fi1'):
        case = load_case(WORK / 'inputs' / f'{label}-360.txt')
        key = read(WORK / 'answers' / f'{label}.json')
        sizes = [row.index(None) for row in case.crib]
        prefix = [row[:size] for row, size in zip(case.crib, sizes, strict=True)]
        cipher = [row[:size] for row, size in zip(case.ciphertext, sizes, strict=True)]
        candidate = None
        for attempt in range(6000):
            letter = 1 + attempt % (case.a - 1)
            row = list(range(case.n))
            a, b, c, d = rng.sample(row, 4)
            if attempt % 2:
                c = b
            row[a], row[b] = row[b], row[a]
            row[c], row[d] = row[d], row[c]
            if row == key['T'][letter] or not legal_row(row, letter, case.readers, case.n):
                continue
            moves = key['T'].copy()
            moves[letter] = row
            if decrypt(cipher, key['q'], moves, case.readers, prefix) != prefix:
                continue
            plain = decrypt(case.ciphertext, key['q'], moves, case.readers, case.crib)
            if plain is not None and matches(plain, groups):
                continue
            record = (attempt, letter, row, moves, plain)
            if candidate is None:
                candidate = record
            if plain is not None:
                candidate = record
                break
        if candidate is None:
            continue
        attempt, letter, row, moves, plain = candidate
        partial = replace(case, names=dict(enumerate(key['q'])),
                          moves={i: r for i, r in enumerate(key['T']) if i != letter})
        with Cadical300() as solver:
            model = tied_builder(eager.build, groups)(solver, partial, toy_root(partial), ARM)
            check_key(model, solver, key, 'eager')
            given = assumptions(model, dict(q=key['q'], T=moves))
            assert FALSE not in given and not solver.solve(assumptions=given)
        return dict(label=label, attempt=attempt, letter=letter, alternative_row=row, nominal_known=360,
                    known_reads_match=True, tied='UNSAT', untied_full_replay=plain is not None,
                    untied_text_sha256=text_hash(plain) if plain else None,
                    failed_tie_classes=sum(not matches(plain, [group]) for group in groups) if plain else None)
    raise AssertionError('No legal prefix-preserving wrong row was found')


if __name__ == '__main__':
    action, *args = sys.argv[1:]
    if action == 'solve':
        packet, root, output, stop, launched, *paths = args
        solve(packet, root, output, float(stop), float(launched), paths[0] if paths else None)
    else:
        output, *args = args
        if action == 'archive':
            value = archive_replay(*map(float, args))
        else:
            value = {'toys': toy_checks, 'digest': empty_digest, 'wrong': wrong_row,
                     'supplied': supplied}[action](*args)
        write(output, value)
