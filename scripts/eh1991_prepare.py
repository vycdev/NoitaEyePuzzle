"""Prepare the step 1991 input packets and exhaustive toy checks."""

import argparse
import json
from hashlib import sha1, sha256
from pathlib import Path
from random import Random
import re
import subprocess
import sys

from eh1991_run import (ROOT, atomic, awake, digest, read, require,
                        scheduled, utc, verify_key)
from os1967_filter import Census

OUT = ROOT / 'results/eyeharness_1991_20261128'
WORK = OUT / 'generated'
CONFIG = OUT / 'CONFIG.json'
PLAN = OUT / 'PANEL_FREEZE.json'
STEP1980 = ROOT / 'results/spacerefute_1980_20261128/generated'
HANDOFF = ROOT / 'results/opensched_1967_20261128/HANDOFF.json'
RULE917 = ROOT / 'results/small_key_longjob_20261102'
EYE_BLOB = '1692167dbf64cd33fdd2ecff856624df33f04e6e'
EYE_FILE = ROOT / 'data/derived/trigrams.csv'


def start_stage(name, reserve=0):
    start = read(OUT / 'START.json')
    end = start['deadline_awake'] - reserve
    require(awake() < end, f'Awake budget exhausted before {name}')
    atomic(OUT / f'{name}_START.json', dict(utc=utc(), elapsed_awake_seconds=awake() - start['start_awake'],
                                           deadline_awake=end))
    return end


def checkpoint(name, **data):
    start = read(OUT / 'START.json')
    atomic(OUT / f'{name}.json', dict(**data, utc=utc(), elapsed_awake_seconds=awake() - start['start_awake']))


def rel(path):
    return str(path.relative_to(ROOT))


def file_pin(path):
    return dict(path=rel(path), sha256=digest(path), bytes=path.stat().st_size)


def packet(kind, cipher, *, n=83, a=27, width=16, move=None):
    body = dict(format='separator16-bodies-v1', kind=kind, n=n, a=a, width=width, ciphertext=cipher)
    if move is not None:
        body['separator_row'] = move
    return body


def setup():
    from shutil import copyfile

    start_stage('STAGE1', 180)
    require(read(OUT / 'STAGE0.json')['status'] == 'PASS', 'Stage 0 has not passed')
    bundle = WORK / 'dependencies'
    bundle.mkdir(exist_ok=True)
    intake = read(OUT / 'STAGE0.json')
    launcher = bundle / 'sr1980_limit'
    reader = bundle / 'cc1976-v1'
    for target, expected in ((launcher, intake['launcher_sha256']), (reader, intake['reader_sha256'])):
        copyfile(STEP1980 / target.name, target)
        require(digest(target) == expected, f'Unpinned {target.name}')
        target.chmod(0o755)
    score_archive = RULE917 / 'generated/pins/books'
    score_pins = {'lm27.npy': '80e170ca40f8420c3098cf767158461e2ac0fc6bc856ca96decd92b19a95f1db',
                  'text11.txt': 'c7172a25460df6168670a3ac6c778482feb23546fabf24d05ba9d19dbb9256c8',
                  'text84.txt': 'be90ec7c7437871c4440f4a40f56e89665876053089719d049c35dfa8637779f'}
    for name, expected in score_pins.items():
        copyfile(score_archive / name, bundle / name)
        require(digest(bundle / name) == expected, f'Unpinned A27 v3 asset {name}')
    rule = RULE917 / 'READABILITY_V3.md'
    require(digest(rule) == 'cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69',
            'Unpinned A27 v3 thresholds')
    sources = [RULE917 / name for name in ('source917.py', 'readability917.py')]
    historic = read(RULE917 / 'READABILITY_FREEZE.json')['source_pins']
    require(all(digest(path) == historic[path.name] for path in sources), 'Unpinned A27 v3 equations')
    files = [launcher, reader, HANDOFF, ROOT / 'scripts/os1967_filter.py',
             ROOT / 'scripts/eh1991_run.py', ROOT / 'scripts/eh1991_cc1976.py']
    atomic(CONFIG, dict(version='eh1991-v1', purpose='rehearsal', launcher=rel(launcher),
                        reader=['{python}', '-B', '{root}/scripts/eh1991_cc1976.py',
                                '{root}/' + rel(reader)], handoff=rel(HANDOFF),
                        reader_status_aliases={'KEY_LIMIT': 'read', 'EXHAUSTED_WITH_KEYS': 'read',
                                               'KEYLESS': 'refuted', 'CAPPED': 'capped'},
                        pins={rel(path): digest(path) for path in files},
                        readability=dict(rule=file_pin(rule), sources=list(map(file_pin, sources)),
                                         books=[file_pin(bundle / name) for name in ('text11.txt', 'text84.txt')],
                                         table=file_pin(bundle / 'lm27.npy'))))
    from os1967_cases import CORPORA
    corpora = {lang: file_pin(ROOT / name) for lang, name in CORPORA.items()}
    atomic(PLAN, dict(protocol='eh1991-v1', depth=18, cpu_cap=45, guesses=80,
                      seeds={'en': 199111280137, 'fi': 199111280239, 'en_shuffle': 199111280311,
                             'fi_shuffle': 199111280419, 'w4': 199111280503},
                      insert_at={'en': 7, 'fi': 11}, priors={'en': 'EN12', 'fi': 'FI12'},
                      matched_streams={'en_shuffle': 'en', 'fi_shuffle': 'fi', 'w4': 'fi'},
                      kill_trial='fi', kill_awake_seconds=300,
                      kill_replay_prefix='All committed ranks at interruption plus the next rank, at most 80',
                      corpora=corpora, ranked_rule='Insert once at the fixed rank and skip its native duplicate.',
                      source='Frozen 1967 corpus trie for the Eye-shaped prefix. Each branch extends '
                             'from a seeded occurrence of its current partial word in contiguous corpus text.',
                      ship_success='Both planted guesses yield verified reads, all three controls yield zero, '
                                   'and the resumed prefix matches uninterrupted replay without relaunching a committed rank.'))


def eye():
    from nc1957_run import parse
    from os1967_run import opening_labels, setup as frame_from_rule

    require(awake() < read(OUT / 'STAGE1_START.json')['deadline_awake'], 'Stage 1 awake deadline')
    committed = subprocess.check_output(['git', 'ls-tree', 'HEAD', rel(EYE_FILE)], text=True, cwd=ROOT).split()
    require(committed[2] == EYE_BLOB, 'Current committed Eye file differs from the step 1967 pin')
    raw = EYE_FILE.read_bytes()
    git_blob = sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()
    require(git_blob == EYE_BLOB, 'Eye working-tree bytes do not match the committed blob')
    frame = frame_from_rule(read(HANDOFF.with_name('RULE.json')))
    bodies = parse(raw, frame)
    handoff = read(HANDOFF)
    require(opening_labels(bodies) == handoff['canonical_openings'], 'Eye openings disagree with the handoff')
    target = WORK / 'eye-input.json'
    atomic(target, packet('eye', bodies))
    require(read(target)['ciphertext'] == bodies, 'Eye packet serialization mismatch')
    receipt = dict(status='BUILT_HASH_CHECKED', cipher_file=rel(EYE_FILE), git_blob_sha1=git_blob,
                   source_sha256=sha256(raw).hexdigest(), packet=file_pin(target), body_order=handoff['body_order'],
                   lengths=list(map(len, bodies)), framing='Drop the one indexed frame cell per message.',
                   independent_opening_check='All nine 24-cell opening labels agree with step 1967.',
                   reader_calls=0)
    checkpoint('EYE_PACKET', **receipt)


def command(trial, packet_path, *, prior, depth, limit, cap, end, insert=None, rank_packet=None):
    argv = [sys.executable, '-B', str(ROOT / 'scripts/eh1991_run.py'), '--config', str(CONFIG),
            '--name', OUT.name, '--trial', trial, '--packet', str(packet_path), '--prior', prior,
            '--depth', str(depth), '--limit', str(limit), '--cpu-cap', str(cap),
            '--awake-deadline', str(end)]
    if insert:
        argv.extend(('--insert', str(insert)))
    if rank_packet:
        argv.extend(('--rank-packet', str(rank_packet)))
    return argv


def toy_cipher(words, sites, reset, move):
    rows = []
    for word in words:
        glyphs = []
        deck = reset
        for symbol in word:
            glyphs.append(deck[sites[symbol]])
            advanced = deck[1:] + deck[:1]
            deck = [advanced[p] for p in move] if symbol == len(sites) - 1 else advanced
        rows.append(glyphs)
    return rows


def toys():
    from cc1976_toys import exhaustive
    from sf1965_toys import signature

    end = read(OUT / 'STAGE1_START.json')['deadline_awake']
    data = []
    handoff = read(HANDOFF)
    for seed in (199101, 199102, 199103):
        require(awake() < end, 'Stage 1 awake deadline')
        rng = Random(seed)
        n, a, move = 6, 2, [0, 4, 2, 3, 1, 5]
        sites, reset = [0, 3], rng.sample(range(n), n)
        words = []
        for _ in range(9):
            word = [0]
            for _ in range(5):
                word.append(0 if word[-1] == a - 1 else rng.randrange(a))
            words.append(word)
        cipher = toy_cipher(words, sites, reset, move)
        body = packet('toy', cipher, n=n, a=a, width=2, move=move)
        label = f'toy_{seed}'
        path = WORK / f'{label}.json'
        atomic(path, body)
        names = {}
        openings = [[names.setdefault(g, len(names)) for g in row][:4] for row in cipher]
        census = Census(openings, handoff['rankings']['EN12'], lambda: None)
        limit = min(12, sum(census.coefficients(census.roots)))
        require(limit > 0, 'Toy generator emitted no schedules')
        insert = WORK / f'{label}_insert.json'
        atomic(insert, dict(rank=3, spaces=[[i for i, symbol in enumerate(word[:4]) if symbol == a - 1]
                                            for word in words]))
        planned = argparse.Namespace(rank_packet=None, depth=4, insert=insert, prior='EN12',
                                     eye_admission=None, first=1, limit=limit)
        guesses = list(scheduled(planned, body, handoff, lambda: None))
        argv = command(label, path, prior='EN12', depth=4, limit=limit, cap=4, end=end, insert=insert)
        subprocess.run(argv, cwd=ROOT, check=True, timeout=end - awake())
        journal = WORK / label / 'VERDICTS.jsonl'
        stream = [json.loads(line) for line in journal.read_bytes().splitlines()]
        by_guess = []
        for guess, row in zip(guesses, stream, strict=True):
            crib = [[-1 if t >= 4 else a - 1 if t in spaces else -2 for t in range(len(line))]
                    for line, spaces in zip(cipher, guess['spaces'], strict=True)]
            oracle = body | {'crib': [[None if x == -1 else x for x in line] for line in crib],
                             'q': [-1] * n, 'sites': [-1] * a}
            keys, named, _ = exhaustive(oracle)
            require(row['verdict'] == ('read' if keys else 'refuted'), 'Toy verdict disagrees with oracle')
            if keys:
                key = row['key']
                require(signature(oracle, key['q'], key['sites']) in keys, 'Toy key missing from oracle')
                verify_key(body, guess, key)
            by_guess.append(dict(rank=guess['rank'], mechanical_keys=len(keys), named_keys=named,
                                 verdict=row['verdict']))
        data.append(dict(seed=seed, cases=by_guess, result=read(WORK / label / 'RESULT.json')))
    results = [row['verdict'] for item in data for row in item['cases']]
    require({'read', 'refuted'} <= set(results), 'Toys must exercise both decisive verdicts')
    checkpoint('STAGE1', status='PASS', toy_decks=len(data), toy_guesses=len(results), cases=data,
               config=file_pin(CONFIG), eye_receipt=file_pin(OUT / 'EYE_PACKET.json'))


def practice_words(frame, tokens, rng, end):
    from os1967_cases import make_opening, prefix_options

    choices = prefix_options(tokens)
    openings = make_opening(frame, choices, rng, end)
    corpus = ' ' + ' '.join(word for word in tokens if len(word) <= 12) + ' '
    rows, offsets = [], []
    for prefix, length in zip(openings, frame.lengths, strict=True):
        tail = prefix.split(' ')[-1]
        starts = [m.end() for m in re.finditer(' ' + tail, corpus)
                  if m.end() + length - len(prefix) <= len(corpus)]
        require(starts, 'No public corpus continuation for the planted opening')
        offset = rng.choice(starts)
        text = prefix + corpus[offset:offset + length - len(prefix)]
        rows.append([26 if c == ' ' else ord(c) - 97 for c in text])
        offsets.append(offset)
    return rows, offsets


def draw():
    from bc1958_run import postfork_shuffle
    from cz1759_model import prefix_lengths
    from mk1961_practice import build_bank, decrypt, encrypt, make_key
    from os1967_cases import words
    from os1967_run import setup as frame_from_rule

    stop = read(OUT / 'STAGE2_START.json')['deadline_awake']
    panel, inputs, answers = read(PLAN), WORK / 'practice', WORK / 'answers'
    require(not (OUT / 'PRACTICE_INPUTS.json').exists(), 'Practice inputs already drawn')
    inputs.mkdir(exist_ok=True)
    answers.mkdir(exist_ok=True)
    frame = frame_from_rule(read(HANDOFF.with_name('RULE.json')))

    def end():
        require(awake() < stop, 'Stage 2 awake deadline')

    def encode(rows, rng, arm):
        for attempt in range(1, 201):
            end()
            key = make_key(arm, build_bank(rng), rng)
            cipher = [encrypt(row, key) for row in rows]
            if all(x != y for row in cipher for x, y in zip(row, row[1:])):
                require(prefix_lengths(rows) == prefix_lengths(cipher) == list(frame.forks),
                        'Fresh deck opening shape diverged')
                require([decrypt(row, key) for row in cipher] == rows, 'Generated deck fails inverse replay')
                return cipher, key, attempt
        raise RuntimeError(f'No zero-double {arm} key in 200 seeded draws')

    info = {}
    for lang in ('en', 'fi'):
        end()
        rng = Random(panel['seeds'][lang])
        spec = panel['corpora'][lang.upper()]
        source = ROOT / spec['path']
        require(digest(source) == spec['sha256'], 'Public corpus hash mismatch')
        rows, offsets = practice_words(frame, words(source), rng, end)
        cipher, key, attempt = encode(rows, rng, 'Separator16')
        body = packet('practice', cipher, move=key.space)
        true = dict(rank=panel['insert_at'][lang],
                    spaces=[[i for i, v in enumerate(row[:18]) if v == 26] for row in rows])
        answer = dict(q=key.reset, separator_row=key.space, sites=key.readers, plaintext=rows)
        verify_key(body, true | {'depth': 18}, answer)
        for path, value in ((inputs / f'{lang}.json', body), (inputs / f'{lang}_insert.json', true),
                            (answers / f'{lang}.json', answer)):
            atomic(path, value)
        shuffled, attempts = postfork_shuffle(body, 18, panel['seeds'][f'{lang}_shuffle'])
        require(all(x[:18] == y[:18] and sorted(x) == sorted(y)
                    for x, y in zip(cipher, shuffled, strict=True)), 'Shuffle lost matching constraints')
        atomic(inputs / f'{lang}_shuffle.json', packet('control', shuffled, move=key.space))
        info[lang] = dict(answer=file_pin(answers / f'{lang}.json'), offsets=offsets,
                          key_attempt=attempt, shuffle_attempts=attempts)
        if lang == 'fi':
            w4, _, w4_attempt = encode(rows, Random(panel['seeds']['w4']), 'W4')
            atomic(inputs / 'w4.json', packet('control', w4, move=key.space))
            info['w4'] = dict(source=lang, key_attempt=w4_attempt,
                              supplied_move='Same legal Separator16 move as the Finnish donor.')
    checkpoint('PRACTICE_INPUTS', status='FROZEN', draws=info,
               packets={path.name: file_pin(path) for path in sorted(inputs.glob('*.json'))})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('setup', 'eye', 'toys', 'draw'))
    globals()[parser.parse_args().action]()


if __name__ == '__main__':
    main()
