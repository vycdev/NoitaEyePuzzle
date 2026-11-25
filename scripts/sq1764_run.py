"""Run the gated 83-card trim pilot with one worker and one optional Eye read."""

from collections import defaultdict
from hashlib import sha256
from itertools import combinations
import json
import os
import random
import subprocess
import sys
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

WORK = ROOT / 'generated/sqwidth_1764'
OUT = ROOT / 'results/sqwidth_1764_20261125'
HISTORY = ROOT / 'results/commtrim_1761_20261125'
N = 83
SITES = [N * letter // 27 for letter in range(27)]
IDENTITY = list(range(N))
RULE_COMMIT = 'ae647dcb8830d93168f55682501b16536a1acb28'
INPUTS = ('scripts/sq1764_run.py', 'scripts/sq1764_measure.py',
          'scripts/ct1761_measure.py', 'scripts/ct1761_run.py',
          'scripts/cz1759_model.py', 'scripts/cz1759_packets.py', 'scripts/cz1759_sources.py',
          'scripts/cz1760_packets.py', 'scripts/eg1279_generator.py', 'scripts/eg1279_detect.cpp',
          'scripts/fm1577_common.py', 'scripts/ls1748_data.py', 'scripts/tq1283_common.py',
          'scripts/w83_1758_common.py', 'scripts/wd1259_model.py', 'scripts/cb1252_common.py',
          'scripts/tp1057_commute.py', 'scripts/cr1413_common.py', 'scripts/jp1746_model.py',
          'scripts/ft1578_runtime.py', 'results/commtrim_1761_20261125/RULE.json',
          'results/commtrim_1761_20261125/STAGE3.json',
          'results/commtrim_1761_20261125/PROTOCOL.json',
          'results/commtrim_1761_20261125/SOURCES.json')


def cpu():
    times = os.times()
    return times.user + times.system + times.children_user + times.children_system


def elapsed():
    return awake() - read(OUT / 'START.json')['start_awake']


def remaining():
    left = read(OUT / 'START.json')['hard_awake_seconds'] - elapsed()
    if left <= 0:
        raise TimeoutError('SQWIDTH exceeded 9,000 awake seconds')
    return left


def record(name, **fields):
    remaining()
    result = dict(utc=utc(), awake_seconds=round(elapsed(), 3), cpu_seconds=round(cpu(), 3), **fields)
    write(OUT / f'{name}.json', result)
    print(name, result.get('status', ''), result['cpu_seconds'], 'CPU s', flush=True)
    return result


def begin(stage, **fields):
    path = OUT / f'{stage}_START.json'
    assert not path.exists(), f'{stage} already started'
    return record(stage + '_START', status='RUNNING', free_bytes=free_disk(), **fields)


def invoke(*args):
    free_disk()
    return subprocess.check_output(args, cwd=ROOT, timeout=remaining(), text=True).strip()


def detector():
    import cz1759_packets

    path = WORK / 'bin/detect.dylib'
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        invoke('clang++', '-O3', '-std=c++17', '-dynamiclib', 'scripts/eg1279_detect.cpp', '-o', str(path))

    def detect(cipher):
        with patch.object(cz1759_packets, 'WORK', WORK):
            return cz1759_packets.detector(cipher)

    return detect


def seed(label):
    return int.from_bytes(sha256(f'SQWIDTH_1764/{label}'.encode()).digest()[:8], 'big')


class Plants:
    def __init__(self):
        from cr1413_common import definitions
        from cz1760_packets import practice_recipe

        self.frame = read(HISTORY / 'PROTOCOL.json')['framing']
        self.copies = [tuple(x) for x in self.frame['planted_windows']]
        self.pairs = [tuple(x) for x in self.frame['opening_pairs']]
        tree = [(depth, list(map(tuple, groups))) for depth, groups in self.frame['opening_tree']]
        self.recipe = practice_recipe(self.pairs, tree)
        self.books = read(HISTORY / 'SOURCES.json')['books']
        for book in self.books.values():
            verify(book['raw'])
        # Load only the archived drawing and row-predicate code.
        tc = dict(random=random, readers=lambda n, a: SITES)
        definitions(ROOT / 'scripts/tq1283_common.py', {'defect', 'legal', 'keygen'}, tc)
        wide = dict(random=random, banks=lambda n, a: SITES)
        definitions(ROOT / 'scripts/wd1259_model.py', {'wide_key', 'wide_legal', 'wide_local'}, wide)
        definitions(ROOT / 'scripts/w83_1758_common.py', {'legal_row'}, wide)
        self.tc = tc['keygen']
        self.wide = wide['wide_key']
        self.legal_width = wide['legal_row']

    def source(self, label, book):
        import cz1759_packets as previous

        with patch.multiple(previous, seed=seed, recipe=lambda: self.recipe):
            return previous.source(N, label, self.books[book], self.copies)

    def plant(self, law, text, key_seed):
        from cz1759_model import physical_windows, prefix_lengths
        from cz1759_packets import replay
        from fm1577_common import encrypt, legal

        if law in ('L1249', 'free'):
            key, attempts = self.tc(key_seed, N, law='C0nd' if law == 'free' else law)
        else:
            key = self.wide(key_seed, int(law[1:]))
            attempts = key.pop('rejection_attempts')
        key['plaintext'] = text
        assert len(key['T']) == len(SITES) and sorted(key['q']) == IDENTITY
        widths = [sum(i != old for i, old in enumerate(row)) for row in key['T']]
        narrow = [j for j, row in enumerate(key['T']) if not legal(row, j, SITES, 'L1249', N)]
        if law == 'L1249':
            assert not narrow and max(widths) <= 4
        elif law == 'free':
            assert narrow and max(widths) > 8
        else:
            width = int(law[1:])
            assert widths == [0] + [width] * (len(SITES) - 1) and narrow
            assert all(self.legal_width(row, j, SITES, N, width)
                       for j, row in enumerate(key['T']))
            assert all(not self.legal_width(row, j, SITES, N, width - 1)
                       for j, row in enumerate(key['T']) if j)
        cipher = encrypt(text, key['q'], key['T'], SITES)
        assert list(map(len, cipher)) == self.frame['lengths']
        assert prefix_lengths(cipher) == self.pairs
        assert all(x != y for body in cipher for x, y in zip(body, body[1:]))
        packet = dict(n=N, sites=SITES, ciphertext=cipher)
        if law == 'free':
            # The archived replay enforces an identity first row, so check the
            # free law independently with the push-based inverse encoder.
            from fm1577_common import decrypt

            assert all(sorted(row) == IDENTITY and
                       all((row[dest] + 1) % N != SITES[j] for dest in SITES)
                       for j, row in enumerate(key['T']))
            assert decrypt(cipher, key['q'], key['T'], SITES) == text
        else:
            replay(packet, key, 'plant' if law == 'L1249' else 'wide')
        assert not physical_windows(packet, key, self.copies)
        return packet, key, dict(widths=widths, rejected_L1249_rows=len(narrow),
                                 rejected_draws=sum(attempts) - len(attempts))


def saved_squares():
    from ct1761_measure import trim
    from sq1764_measure import TRIM

    rule = read(HISTORY / 'RULE.json')
    saved = read(HISTORY / 'STAGE3.json')
    assert saved['rule_commit'] == RULE_COMMIT and tuple(rule['trim']) == TRIM
    kept = [list(w) for w in trim(saved['maximal'], *TRIM)]
    assert kept == saved['trimmed'] and len(kept) == 18
    maps, cells = defaultdict(dict), {}
    for witness in saved['witnesses']:
        for (index, x, y), positions in zip(witness['arrows'], witness['coordinates'], strict=True):
            assert maps[index].setdefault(x, y) == y and positions
            i, s, j, t, width = kept[index]
            for left, right in positions:
                assert (left[0], right[0]) == (i, j) and 0 <= left[1] - s == right[1] - t < width
                assert cells.setdefault(tuple(left), x) == x and cells.setdefault(tuple(right), y) == y
    failures = [(i, j, x, f[g[x]], g[f[x]])
                for (i, f), (j, g) in combinations(sorted(maps.items()), 2)
                for x in sorted(f.keys() & g.keys())
                if g[x] in f and f[x] in g and f[g[x]] != g[f[x]]]
    assert failures == [(a, b, w['x'], w['fg'], w['gf']) for w in saved['witnesses']
                        for a, b in [w['maps']]]
    assert (len(failures), saved['defined']) == (9, 12)
    return dict(failed_from_saved_coordinates=len(failures), defined_from_saved_total=saved['defined'],
                agreeing_coordinates_published=False, glyph_source_reads=0)


def stage0():
    from sq1764_measure import LANGUAGES, LAWS, TRIM

    begin('STAGE0')
    audit = invoke(sys.executable, '-B', 'scripts/ct1761_audit.py', '--verify-only')
    fixtures = {row['label']: [row['cases'][0][k] for k in ('failed', 'defined')]
                for row in read(HISTORY / 'STAGE2.json')['rows']}
    assert len(fixtures) == 8
    plants = Plants()
    controls = []
    for lang in LANGUAGES:
        label = f'development/{lang}'
        text, _ = plants.source(label, f'{lang}0')
        for law in LAWS:
            _, _, evidence = plants.plant(law, text, seed(f'{label}/{law}/key'))
            controls.append(dict(language=lang, law=law, **evidence))
    detector()
    record('STAGE0', status='PASS', frozen_trim=list(TRIM), earlier_exact_test=False,
           ledger=['notes/IDEAS.md', 'data/research-map.json'],
           prior=['FIXEDPTS1271', 'EDITDRIFT1286', 'RETWIDTH1264', 'WIDTHSPEC1262',
                  'GLYPHEVEN1658', 'COMMTRIM1761'], audit=audit, fixture_squares=fixtures,
           eye=saved_squares(), generator_controls=controls, solver_runs=0)


def freeze():
    from ct1761_run import EYE_FRAMED_SHA, EYE_NAMES, EYE_SOURCE_SHA, PUBLIC_EYE
    from sq1764_measure import FEATURES, LANGUAGES, LAWS, PAIRS, SCALE_FLOORS, TRIM

    assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
    assert not (OUT / 'PROTOCOL.json').exists() and not (OUT / 'STAGE2_START.json').exists()
    begin('STAGE1')
    record('PROTOCOL', status='FROZEN', trim=list(TRIM), trim_commit=RULE_COMMIT,
           languages=LANGUAGES, laws=LAWS, pairs=PAIRS, calibration_per_law_language=40,
           heldout_per_law_language=10, workers=1, solver_runs=0, hard_awake_seconds=9000,
           deadline_start=pin(OUT / 'START.json'), setup=pin(OUT / 'STAGE0.json'),
           drawing='Use the four reservation-checked 1761 editions. Alternate the two books per language, pairing all four laws on each source draw. New case-specific sources and keys, one draw per case. Source is the middle-half opening-tree prose projection and all 18 literal copies from 1761.',
           key_laws='Use 1761 L1249; 1758 exact support 4 or 8 on nonzero rows and identity on row 0; or independent uniform permutations for every row including 0. Every row is conditioned on preventing adjacent glyph repeats for all reader pairs. All use floor readers and one uniformly labelled reset per packet.',
           seed='First 64 bits of SHA256(SQWIDTH_1764/<fold>/<lang>/<zero-based index>/text) and SHA256(SQWIDTH_1764/<fold>/<lang>/<zero-based index>/<law>/key), big endian.',
           feature_order=FEATURES,
           measurement='Core751 maximal hits from the native detector checked against the independent equality scan. Crop 9 glyphs off each end. Use distinct forward glyph arrows per window. Count fully defined squares across unordered window pairs. Open path joins count internal vertices on open chains. Nontrivial cycles have at least two arrows. Aggregate arrow shares over all maps, and use zero for an empty denominator.',
           classifier='For each pair and language, fit equal-prior LDA on the two groups of 40. Use pooled within-law covariance with off-diagonal terms halved and diagonal floors equal to the squared scale floors. Positive/negative margins name the second/first law, with abstention for absolute margin <=1e-12.',
           scale_floors=SCALE_FLOORS, gate='Each of the four law-language cells in a pair must have >=8 correct and <=2 wrong calls out of 10 held-out plants. No powered pair means no width verdict from trimmed squares and zero public glyph reads.',
           eye=dict(source=PUBLIC_EYE, sha256=EYE_SOURCE_SHA, names=EYE_NAMES, framed_sha256=EYE_FRAMED_SHA,
                    prior='All nine lengths, opening tree and 18 candidate copies are public. Step 1761 already reports 9/12 and retained window lengths, while this joint four-law comparison is unmeasured.',
                    rank='Only powered pairs. Midrank percentiles for raw features and signed pair margins in each relevant law and language, relative to its 40 calibration plants.',
                    rule='For each language the nearest law must have a two-sided tied plus-one tail >.10 and the opposing law must have a tied plus-one tail <=.10 in the direction favoring the nearest law. A pair separates only if the same law qualifies in both languages. These placements are descriptive under the frozen priors.',
                    max_reads=1, key_fit=False, solver=False),
           dependencies=[pin(ROOT / path) for path in INPUTS])


def pushed_protocol():
    path = OUT / 'PROTOCOL.json'
    rel = str(path.relative_to(ROOT))
    assert invoke('git', 'rev-parse', f'origin/main:{rel}') == invoke('git', 'hash-object', rel)
    frozen = read(path)
    for spec in [frozen['deadline_start'], frozen['setup'], *frozen['dependencies']]:
        verify(spec)
    commit = invoke('git', 'log', '-1', '--format=%H', 'origin/main', '--', rel)
    return frozen, commit


def stage2():
    from sq1764_measure import LANGUAGES, LAWS, measure, pilot

    protocol, commit = pushed_protocol()
    begin('STAGE2', protocol_commit=commit)
    plants, detect = Plants(), detector()
    paths, folds, texts, key_seeds, cipher_hashes = {}, {}, set(), set(), set()
    heldout = []
    for fold, count in [('calibration', protocol['calibration_per_law_language']),
                        ('holdout', protocol['heldout_per_law_language'])]:
        rows = []
        for lang in LANGUAGES:
            for ordinal in range(count):
                remaining()
                label = f'{fold}/{lang}/{ordinal}'
                book = f'{lang}{ordinal % 2}'
                text, offsets = plants.source(label, book)
                text_hash = sha256(bytes(x for body in text for x in body)).hexdigest()
                assert text_hash not in texts
                texts.add(text_hash)
                for law in LAWS:
                    tag = f'{label}/{law}'
                    key_seed = seed(tag + '/key')
                    assert key_seed not in key_seeds
                    key_seeds.add(key_seed)
                    packet, key, checks = plants.plant(law, text, key_seed)
                    cipher = packet['ciphertext']
                    cipher_hash = sha256(bytes(x for body in cipher for x in body)).hexdigest()
                    assert cipher_hash not in cipher_hashes
                    cipher_hashes.add(cipher_hash)
                    maximal = detect(cipher)
                    row = dict(tag=tag, language=lang, law=law, book=plants.books[book]['id'],
                               source_seed=seed(label + '/text'), key_seed=key_seed, offsets=offsets,
                               text_sha256=text_hash, ciphertext_sha256=cipher_hash,
                               stats=measure(cipher, maximal), checks=checks)
                    rows.append(row)
                    if fold == 'holdout':
                        heldout.append(dict(tag=tag, packet=packet, key=key, maximal=maximal))
        path = WORK / f'{fold}.json'
        write(path, rows)
        paths[fold] = pin(path)
        folds[fold] = rows
    path = WORK / 'fresh_packets.json'
    write(path, heldout)
    paths['fresh_packets'] = pin(path)
    trials = pilot(folds['calibration'], folds['holdout'])
    powered = [trial['pair'] for trial in trials if trial['powered']]
    record('STAGE2', status='POWERED' if powered else 'NO_POWER', protocol_commit=commit,
           calibration=len(folds['calibration']), holdout=len(folds['holdout']),
           exact_replays=len(cipher_hashes), unique_source_draws=len(texts), unique_keys=len(key_seeds),
           fitting='40 calibration rows per language/law; all 80 held-out measurements saved before grading.',
           trials=trials, powered=powered, eye_source_reads=0, solver_runs=0, generated=paths)


def stage3():
    from sq1764_measure import TRIM, eye_placements, measure, trim

    protocol, commit = pushed_protocol()
    pilot_result = read(OUT / 'STAGE2.json')
    assert pilot_result['protocol_commit'] == commit
    if pilot_result['status'] == 'NO_POWER':
        return record('STAGE3', status='SKIP', reason='No powered width pair', eye_source_reads=0)
    assert pilot_result['status'] == 'POWERED' and pilot_result['powered']
    source = protocol['eye']
    sample = pilot_result['generated']['calibration']
    verify(sample)
    calibration = read(ROOT / sample['path'])
    detect = detector()
    begin('STAGE3', protocol_commit=commit, powered=pilot_result['powered'])
    raw = (ROOT / source['source']).read_bytes()
    assert sha256(raw).hexdigest() == source['sha256']
    messages = json.loads(raw)['messages']
    cipher = [messages[name]['values'][1:] for name in source['names']]
    framed = (json.dumps(dict(ciphertext=cipher), indent=2, sort_keys=True) + '\n').encode()
    assert sha256(framed).hexdigest() == source['framed_sha256']
    maximal = detect(cipher)
    saved = read(HISTORY / 'STAGE3.json')
    assert [list(w) for w in trim(maximal, *TRIM)] == saved['trimmed']
    measurements = measure(cipher, maximal)
    assert [measurements['failed'], measurements['defined']] == [saved['failed'], saved['defined']]
    record('STAGE3', status='COMPLETE', protocol_commit=commit, measurement=measurements,
           **eye_placements(measurements, calibration, pilot_result['trials']),
           eye_source_reads=1, key_fit=False, solver_runs=0)


if __name__ == '__main__':
    free_disk()
    environment(WORK / 'cache')
    {name: globals()[name] for name in ('stage0', 'freeze', 'stage2', 'stage3')}[sys.argv[1]]()
