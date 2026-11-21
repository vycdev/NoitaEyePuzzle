"""Add copy-entrance glyph relabellings to the synthetic E+P deck formula."""
from dataclasses import replace
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from random import Random
import sys
from unittest.mock import patch

from pysat.solvers import Cadical300

from cl1466_checks import toy_root
from cl1466_engine import load_case
from ct1544_worker import ARM, ClauseDigest, add_equalities, matches
from ds1484_checks import banks, brute, signature
from ds1484_packets import decrypt, encrypt, legal_row, replay
from kn25_1493_checks import assumptions, check_key, extract
import kn25_1493_eager as eager
from sc1409_replay_io import Case, read, text_hash, write
from sc1409_replay_sat import FALSE, TRUE, awake
from sc1409_sat import FixedValues, SEED

WORK = Path('generated/dl1548')
OUT = Path('results/decklink29_1548_20261121')
PRIOR = Path('results/copytie29_1544_20261121')
THIN_SEED = 1548036


def derive(cipher, geometry):
    """Use only ciphertext pairs from uninterrupted declared copies."""
    repaired = set(map(tuple, geometry['repaired_cells']))
    windows = []
    for w in geometry['windows']:
        i, j, s, t, n = (w[k] for k in ('i', 'j', 's', 't', 'n'))
        holes = [k for k in range(n) if (i, s + k) in repaired or (j, t + k) in repaired]
        segments = []
        for clean, offsets in groupby(range(n), key=lambda k: k not in holes):
            if not clean:
                continue
            offsets = list(offsets)
            start, length = offsets[0], len(offsets)
            pairs = sorted({(cipher[i][s + k], cipher[j][t + k]) for k in offsets})
            assert len({a for a, _ in pairs}) == len(pairs), (w['id'], start, pairs)
            assert len({b for _, b in pairs}) == len(pairs), (w['id'], start, pairs)
            segments.append(dict(left=[i, s + start], right=[j, t + start],
                                 offset=start, length=length, sigma=pairs))
        entrance_size = len(segments[0]['sigma']) if segments and segments[0]['offset'] == 0 else 0
        windows.append(dict(window=w['id'], start=[[i, s], [j, t]], length=n, holes=holes,
                            entrance_domain=entrance_size, segments=segments))
    return windows


def links(windows):
    return [segment for window in windows for segment in window['segments'] if segment['sigma']]


def thin(windows, rng):
    return [dict(w, segments=[dict(s, sigma=sorted(rng.sample(s['sigma'], (36 * len(s['sigma']) + 50) // 100)))
                              for s in w['segments']]) for w in windows]


def code(bits, glyph):
    return tuple(bit if glyph & (1 << offset) else -bit for offset, bit in enumerate(bits))


def imply_code(formula, source, target):
    if FALSE in source or all(bit in source or bit == TRUE for bit in target):
        return
    antecedent = tuple(-bit for bit in dict.fromkeys(source))
    for bit in target:
        if bit not in source:
            formula.add(*dict.fromkeys((*antecedent, bit)))


def add_links(model, segments):
    if not segments or model.names is None:
        return
    formula = model.formula
    before = formula.variables
    with formula.section('copy_start_links'):
        for segment in segments:
            (i, s), (j, t) = segment['left'], segment['right']
            left = model.decks[model.paths[i][s]]
            right = model.decks[model.paths[j][t]]
            for site in range(model.n):
                a, b = left.bits(site), right.bits(site)
                for g, h in segment['sigma']:
                    ca, cb = code(a, g), code(b, h)
                    imply_code(formula, ca, cb)
                    imply_code(formula, cb, ca)
    assert formula.variables == before, 'The archived copy entrances must already have deck bits'


def builder(base, groups, segments):
    def build(solver, case, root, arm):
        model = base(solver, case, root, arm)
        add_equalities(model, groups)
        add_links(model, segments)
        return model
    return build


def read_links(label, arm):
    if arm == 'tied':
        return []
    tag = label if label == 'shuffle-360' else label.rsplit('-', 1)[0]
    return links(read(OUT / 'LINKS.json')[arm][tag])


def solve(label, arm, output, begun, stop):
    started = awake()
    case, root = case_files(label)
    with patch.object(eager, 'build', builder(eager.build, groups(), read_links(label, arm))):
        eager.solve(case, root, Path(output), stop - .8, 400, started, begun, ARM)


def groups():
    return read(WORK / 'inputs' / 'TIES.json')['nonsingleton_classes']


def case_files(label):
    return load_case(WORK / 'inputs' / f'{label}.txt'), read(WORK / 'inputs' / f'{label}.root.json')


def answer(tag):
    return read(WORK / 'answers' / f'{tag}.json')


def physical_links(key, segments):
    """Independently replay entrance decks, then compare all position pairs."""
    n = len(key['q'])
    decks = []
    for text in key['plaintext']:
        states = [key['q']]
        for letter in text:
            rotated = states[-1][1:] + states[-1][:1]
            states.append([rotated[old] for old in key['T'][letter]])
        decks.append(states)
    for segment in segments:
        (i, s), (j, t) = segment['left'], segment['right']
        full = dict(zip(decks[i][s], decks[j][t], strict=True))
        if any(full[g] != h for g, h in segment['sigma']):
            return False
    return True


def toys():
    rng = Random(1548007)
    n, a = 7, 2
    slots, readers = list(range(n)), (0, 3)
    results = []
    for trial in range(6):
        moves = [list(rng.choice(rows)) for rows in banks(n, readers)]
        q = rng.sample(slots, n)
        names = {slot: q[slot] for slot in rng.sample(slots, 3 + (trial % 2))}
        copied = [rng.randrange(a) for _ in range(2 + trial % 3)]
        text = [[0, *copied, 1], [1, 0, *copied, 0]]
        known = [[x if t == 0 else None for t, x in enumerate(row)] for row in text]
        case = Case(n, a, names, {0: slots}, encrypt(text, q, moves, readers), known, '-', '-')
        span = len(copied)
        geometry = dict(repaired_cells=[], windows=[dict(id=0, i=0, s=1, j=1, t=2, n=span)])
        eq = [[[0, 1 + k], [1, 2 + k]] for k in range(span)]
        segments = links(derive(case.ciphertext, geometry))
        untied = brute(case)
        tied = {sig: plain for sig, plain in untied.items() if matches(plain, eq)}
        expected = {sig: plain for sig, plain in tied.items()
                    if physical_links(dict(q=list(sig[0]), T=sig[1], plaintext=plain), segments)}
        assert expected == tied and signature(q, moves) in expected
        actual = {}
        with Cadical300() as solver:
            model = builder(eager.build, eq, segments)(solver, case, toy_root(case), ARM)
            while solver.solve():
                key, pushes = extract(model, solver, 'eager')
                sig = signature(key['q'], key['T'])
                assert sig not in actual
                actual[sig] = tuple(map(tuple, key['plaintext']))
                model.block(key, pushes)
        assert actual == expected
        actual_texts = set(actual.values())
        assert actual_texts == set(expected.values())
        results.append(dict(trial=trial, domain_size=len(segments[0]['sigma']),
                            brute_untied_keys=len(untied), brute_tied_keys=len(tied),
                            linked_keys=len(actual), linked_texts=len(actual_texts)))
    return dict(seed=1548007, cases=results)


def digest():
    historical = read(PRIOR / 'STAGE0.json')['controls']['digest']

    def fingerprint(build, case, root):
        sink = ClauseDigest()
        model = build(sink, case, root, ARM)
        return dict(sha256=sink.digest(), counts=model.formula.counts())

    case, root = case_files('1539-EN-B')
    row = fingerprint(builder(eager.build, [], []), case, root)
    assert row == dict(sha256=historical['empty_ties_sha256'], counts=historical['counts'])
    case, root = case_files('en0-300')
    eq = groups()
    frozen = fingerprint(builder(eager.build, eq, []), case, root)
    from ct1544_worker import tied_builder
    reference = fingerprint(tied_builder(eager.build, eq), case, root)
    assert frozen == reference
    return dict(historical_no_ties=row, tied_1544=reference, tied_plus_empty_links=frozen)


def root_units(model, solver):
    consistent, implied = solver.propagate()
    assert consistent and not implied and solver.accum_stats()['decisions'] == 0
    fixed = FixedValues(solver)
    return {lit if value > 0 else -lit for lit in range(2, model.formula.variables + 1)
            if (value := fixed(lit))}


def supplied(label):
    case, root = case_files(label)
    tag = label.split('-')[0]
    key = answer(tag)
    segments = read_links(label, 'linked')
    assert matches(key['plaintext'], groups()) and physical_links(key, segments)
    with Cadical300() as solver:
        solver.configure({'seed': SEED})
        model = builder(eager.build, groups(), [])(solver, case, root, ARM)
        before = model.formula.counts()
        prior_units = root_units(model, solver)
        add_links(model, segments)
        after = model.formula.counts()
        linked_units = root_units(model, solver)
        assert prior_units <= linked_units
        assert not (after['variables'] - before['variables'])
        check_key(model, solver, key, 'eager')
        checksum = sha256(','.join(map(str, sorted(linked_units - prior_units))).encode()).hexdigest()
    return dict(status='SAT', messages=9, tied_cnf=before, linked_cnf=after,
                extra_clauses=after['clauses'] - before['clauses'], tied_root_fixed=len(prior_units),
                linked_root_fixed=len(linked_units), extra_root_fixed=len(linked_units - prior_units),
                extra_root_fixed_sha256=checksum)


def wrong():
    prior = read(PRIOR / 'STAGE0.json')['controls']['wrong']
    tag, letter, row = (prior[k] for k in ('label', 'letter', 'alternative_row'))
    label = f'{tag}-360'
    case, _ = case_files(label)
    key = answer(tag)
    wrong_moves = key['T'].copy()
    wrong_moves[letter] = row
    assert legal_row(row, letter, case.readers, case.n)
    sizes = [line.index(None) for line in case.crib]
    prefixes = [line[:size] for size, line in zip(sizes, case.crib, strict=True)]
    cipher = [line[:size] for size, line in zip(sizes, case.ciphertext, strict=True)]
    assert decrypt(cipher, key['q'], wrong_moves, case.readers, prefixes) == prefixes
    partial = replace(case, names=dict(enumerate(key['q'])),
                      moves={i: r for i, r in enumerate(key['T']) if i != letter})
    with Cadical300() as solver:
        model = builder(eager.build, groups(), read_links(label, 'linked'))(solver, partial, toy_root(partial), ARM)
        check_key(model, solver, key, 'eager')
        given = assumptions(model, dict(q=key['q'], T=wrong_moves))
        assert FALSE not in given and not solver.solve(assumptions=given)
    return dict(label=label, known_reads=360, legal_row=letter, attempt=prior['attempt'], status='UNSAT')


def archive():
    import json

    with (WORK / 'certificates' / '1544-main-en0-360-tied.jsonl').open() as stream:
        row = json.loads(stream.readline())
    case, _ = case_files('en0-360')
    witness = row['witness']
    assert text_hash(witness['plaintext']) == row['text_sha256']
    assert matches(witness['plaintext'], groups())
    assert physical_links(witness, read_links('en0-360', 'linked'))
    flat = replay(case.packet(), witness)
    assert len(flat) == 1027
    return dict(messages=9, characters=len(flat), text_sha256=row['text_sha256'], status='PASS')


if __name__ == '__main__':
    action, *args = sys.argv[1:]
    if action == 'solve':
        label, arm, output, begun, stop = args
        solve(label, arm, output, float(begun), float(stop))
    else:
        output, *args = args
        write(output, {'toys': toys, 'digest': digest, 'supplied': supplied,
                       'wrong': wrong, 'archive': archive}[action](*args))
