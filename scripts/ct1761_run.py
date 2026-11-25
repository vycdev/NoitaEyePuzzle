"""Stage-clamped measurements for the 83-card window-end trim experiment."""
from hashlib import sha256
import json
import random
import subprocess
import sys
from unittest.mock import patch

from cr1413_common import definitions
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

WORK = ROOT / 'generated/commtrim_1761'
OUT = ROOT / 'results/commtrim_1761_20261125'
PREVIOUS_OUT = ROOT / 'results/copytrim_1760_20261125'
LABELS = ('en0', 'en1', 'fi0', 'fi1')
N = 83
# Ascending left + right, ceilings chosen before the development scan.
MENU = ((4, 4), (6, 6), (6, 9), (9, 9), (9, 12), (12, 12))
PUBLIC_EYE = 'data/derived/messages.json'
EYE_SOURCE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
EYE_FRAMED_SHA = '92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
EYE_NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')


def seconds_left():
    start = read(OUT / 'START.json')
    return start['start_awake'] + start['hard_awake_seconds'] - awake()


def checkpoint(name, **fields):
    start = read(OUT / 'START.json')
    elapsed = awake() - start['start_awake']
    if elapsed >= start['hard_awake_seconds']:
        raise TimeoutError('Step 1761 exceeded 9,000 measured awake seconds')
    record = dict(utc=utc(), awake_seconds=round(elapsed, 3), **fields)
    write(OUT / f'{name}.json', record)
    print(name, record.get('status', ''), record['awake_seconds'], flush=True)
    return record


def start_stage(name, **fields):
    if seconds_left() <= 0:
        raise TimeoutError('Step 1761 has no remaining measured awake time')
    return checkpoint(f'{name}_START', status='RUNNING', free_bytes=free_disk(), **fields)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True,
                                   timeout=max(1, seconds_left())).strip()


def setup():
    free_disk()
    environment(WORK / 'cache')
    for directory in ('bin', 'packets', 'sources'):
        (WORK / directory).mkdir(exist_ok=True)


def stage0():
    start_stage('STAGE0', eye_reads=0)
    from ct1761_measure import toy_controls
    from cz1760_packets import framing
    from fm1577_common import LENGTHS

    copies, pairs, tree = framing()
    expected = read(PREVIOUS_OUT / 'STAGE3.json')
    assert expected['status'] == 'COMPLETE'
    archived = [row for row in expected['cases'] if row['kind'] == 'plant']
    assert [row['label'] for row in archived] == [f'83-{label}' for label in LABELS]
    for row in archived:
        for field in ('packet', 'key', 'windows'):
            verify(row[field])
        assert read(ROOT / row['windows']['path'])['planted'] == [list(w) for w in copies]
    write(OUT / 'PROTOCOL.json', dict(
        ordered_menu_left_right=MENU, baseline=[0, 0], minimum_remaining_length=1,
        selection='First eligible trim in ascending total removal; the untrimmed baseline is diagnostic.',
        development='Reuse the four step 1760 L1249 packets and re-encode their prose and copy geometry under independently drawn cyclic keys.',
        fresh='Four independent fresh books, two EN and two FI, paired by prose across the two move laws. One draw per book and law; no redraw based on detections.',
        development_gate=dict(commuting_zero_of_four_minimum=4, L1249_positive_of_four_minimum=3),
        validation_gate=dict(commuting_zero_of_four_minimum=3, L1249_positive_of_four_minimum=3),
        zero_defined='Counts as zero failures under the specified gate and is listed explicitly.',
        count='Each unordered pair of retained, forward, directly observed window maps. Count each input with both two-arrow compositions defined; fail if endpoints differ. No implied arrows, global completion or overlap-based exclusions.',
        detector='Unchanged step 1760 native Core751 plus its independent equality-signature replay.',
        key_laws='Step 1760 L1249 and powers of a uniformly labelled 83-cycle with a common reset and a uniform no-double exponent per letter, both using floor readers.',
        seed_namespace='First 64 bits of SHA-256(COMMTRIM1761/<case label>/<purpose>), big endian.',
        eye=dict(source=PUBLIC_EYE, sha256=EYE_SOURCE_SHA, framed_sha256=EYE_FRAMED_SHA,
                 prediction='Whether any jointly defined directly observed square remains unequal under the synthetic-selected fixed crop. Also trace all four historical fact 34 arrows.',
                 prior='Facts 13/14/34/35 and step 1760 overhangs. All nine message framing and earlier square results are published.',
                 reads_if_fresh_gate_passes=1, solver=False, key_fit=False),
        framing=dict(lengths=LENGTHS, opening_pairs=pairs, opening_tree=tree, planted_windows=copies)))
    checkpoint('STAGE0', status='PASS', earlier_exact_repeat=False, eye_reads=0,
               ledger_paths=['notes/IDEAS.md', 'notes/EYE_FACTS.md', 'data/research-map.json'],
               earlier_steps=dict(step1164='Fixed four-glyph CERTRULE1071 crop and distinct copy geometry and laws.',
                                  step1252='Closure-compatible backbone/undetected edits, without a maximal-hit end-trim scan.',
                                  step1314='Tie accuracy and retained coverage, without a commutation gate.',
                                  step1760='Maximal-hit overhangs and map legality, without commutation scoring.'),
               known_copy_controls=toy_controls(), protocol=pin(OUT / 'PROTOCOL.json'),
               archival_packets=[{field: row[field] for field in ('label', 'packet', 'key', 'windows')}
                                   for row in archived])


def seed(label):
    return int.from_bytes(sha256(f'COMMTRIM1761/{label}'.encode()).digest()[:8], 'big')


def cyclic_key(text, sites, label):
    namespace = {}
    definitions(ROOT / 'scripts/cb1252_common.py', {'permutation_compose', 'power'}, namespace)
    rng = random.Random(seed(label + '/key'))
    reset = rng.sample(range(N), N)
    cycle = rng.sample(range(N), N)
    generator = [0] * N
    for a, b in zip(cycle, cycle[1:] + cycle[:1], strict=True):
        generator[a] = b
    powers = [namespace['power'](generator, k) for k in range(N)]
    exponents = []
    rows = []
    for source in sites:
        allowed = [k for k, move in enumerate(powers) if all(move[dest] != source for dest in sites)]
        assert len(allowed) == N - len(sites) and 0 not in allowed
        k = rng.choice(allowed)
        exponents.append(k)
        # The reused physical encoder applies the common advance before T.
        rows.append([(old - 1) % N for old in powers[k]])
    assert all(namespace['power'](generator, k) == [(x + 1) % N for x in row]
               for k, row in zip(exponents, rows, strict=True))
    return dict(q=reset, T=rows, plaintext=text, generator=generator, exponents=exponents)


def detect(cipher):
    import cz1759_packets as previous
    import cz1760_packets as copytrim

    def invoke(args):
        free_disk()
        subprocess.run(args, cwd=ROOT, check=True, timeout=max(1, seconds_left()))

    with patch.multiple(copytrim, WORK=WORK, invoke=invoke):
        copytrim.build_detector()
    with patch.object(previous, 'WORK', WORK):
        return previous.detector(cipher)


def evaluate(label, kind, packet, key, windows, rules, archived=None, **metadata):
    from ct1761_measure import square_measure, trim
    from cz1759_model import physical_windows, prefix_lengths
    from cz1759_packets import replay, window_counts
    from fm1577_common import decrypt, encrypt
    from ls1748_data import readers

    cipher, sites = packet['ciphertext'], packet['sites']
    assert packet['n'] == N and sites == readers(N)
    assert all(g != h for body in cipher for g, h in zip(body, body[1:]))
    protocol = read(OUT / 'PROTOCOL.json')
    assert list(map(len, cipher)) == protocol['framing']['lengths']
    assert [list(x) for x in prefix_lengths(cipher)] == protocol['framing']['opening_pairs']
    assert encrypt(key['plaintext'], key['q'], key['T'], sites) == cipher
    assert decrypt(cipher, key['q'], key['T'], sites) == key['plaintext']
    assert all(sorted(row) == list(range(N)) and
               all((row[dest] + 1) % N != source for dest in sites)
               for source, row in zip(sites, key['T'], strict=True))
    if kind == 'L1249':
        replay(packet, key, 'plant')
    assert not physical_windows(packet, key, windows)
    truth = square_measure(cipher, windows)
    if kind == 'cyclic':
        assert truth['failed'] == 0
    maximal = detect(cipher)
    if archived is not None:
        assert [list(w) for w in maximal] == read(ROOT / archived['windows']['path'])['detected']
    cases = []
    for left, right in rules:
        retained = trim(maximal, left, right)
        result = square_measure(cipher, retained)
        conflicts = physical_windows(packet, key, retained)
        cases.append(dict(trim=[left, right], failed=result['failed'], defined=result['defined'],
                          windows=retained, wrong_letter_hits=sum(bool(w['wrong_letter_offsets'])
                                                                  for w in conflicts),
                          physical_conflict_hits=len(conflicts)))
    files = {}
    for name, value in [('packet', packet), ('key', key),
                        ('windows', dict(planted=windows, maximal=maximal, cases=cases))]:
        path = WORK / 'packets' / f'{label}.{name}.json'
        write(path, value)
        files[name] = pin(path)
    return dict(label=label, kind=kind, **metadata, archived=archived, files=files,
                true_copy_squares={k: truth[k] for k in ('failed', 'defined')}, chars=sum(map(len, cipher)),
                detector=window_counts(windows, maximal),
                cases=[dict((k, v) for k, v in row.items() if k != 'windows') |
                       dict(lengths=[w[-1] for w in row['windows']]) for row in cases])


def gate(rows, index, cyclic_minimum):
    zero = sum(row['cases'][index]['failed'] == 0 for row in rows if row['kind'] == 'cyclic')
    positive = sum(row['cases'][index]['failed'] > 0 for row in rows if row['kind'] == 'L1249')
    return dict(cyclic_zero=zero, L1249_positive=positive,
                passes=(zero >= cyclic_minimum and positive >= 3))


def stage1():
    from fm1577_common import encrypt

    assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
    start_stage('STAGE1', eye_reads=0)
    protocol = read(OUT / 'PROTOCOL.json')
    rules = [tuple(protocol['baseline']), *map(tuple, protocol['ordered_menu_left_right'])]
    assert rules[1:] == list(MENU)
    windows = protocol['framing']['planted_windows']
    rows = []
    for label, source in zip(LABELS, read(OUT / 'STAGE0.json')['archival_packets'], strict=True):
        packet, key = [read(ROOT / source[part]['path']) for part in ('packet', 'key')]
        rows.append(evaluate(f'dev-{label}-L1249', 'L1249', packet, key, windows, rules,
                             archived=source, language=label[:2]))
        case = f'dev-{label}-cyclic'
        cyclic = cyclic_key(key['plaintext'], packet['sites'], case)
        ciphertext = encrypt(cyclic['plaintext'], cyclic['q'], cyclic['T'], packet['sites'])
        rows.append(evaluate(case, 'cyclic', packet | dict(ciphertext=ciphertext), cyclic,
                             windows, rules, key_seed=seed(case + '/key'), language=label[:2]))
    scan = [dict(trim=rule, **gate(rows, index, 4)) for index, rule in enumerate(rules)]
    selected = next((row for row in scan[1:] if row['passes']), None)
    checkpoint('STAGE1', status='PASS' if selected else 'FAIL', scan=scan, selected=selected,
               rows=rows, eye_reads=0)


FROZEN_FILES = (
    'scripts/ct1761_run.py', 'scripts/ct1761_measure.py', 'scripts/ct1761_sources.py',
    'scripts/cb1252_common.py', 'scripts/tp1057_commute.py', 'scripts/cz1759_model.py',
    'scripts/cz1759_packets.py', 'scripts/cz1759_sources.py', 'scripts/cz1760_packets.py',
    'scripts/cz1760_sources.py', 'scripts/eg1279_generator.py', 'scripts/eg1279_detect.cpp',
    'scripts/ls1748_data.py', 'scripts/fm1577_common.py', 'scripts/tq1283_common.py',
)


def freeze():
    selected = read(OUT / 'STAGE1.json')['selected']
    assert selected is not None
    assert read(OUT / 'RULE.json') is None and read(OUT / 'STAGE2_START.json') is None
    body = dict(trim=selected['trim'], selection=selected, protocol=pin(OUT / 'PROTOCOL.json'),
                development=pin(OUT / 'STAGE1.json'), dependencies=[pin(ROOT / p) for p in FROZEN_FILES],
                fresh_case_labels=[f'fresh-{label}-{kind}' for label in LABELS for kind in ('L1249', 'cyclic')],
                validation_gate=read(OUT / 'PROTOCOL.json')['validation_gate'],
                measurement='Apply the same detector, crop and square count to exactly one public packet if the fresh gate passes.',
                maximum_awake_seconds=read(OUT / 'START.json')['hard_awake_seconds'],
                eye_reads=0, workers=1, solver_runs=0)
    checkpoint('RULE', status='FROZEN', **body)


def pushed_rule():
    path = OUT / 'RULE.json'
    rule = read(path)
    rel = path.relative_to(ROOT)
    published_blob = git('rev-parse', f'origin/main:{rel}')
    assert published_blob == git('hash-object', str(rel)), 'Frozen rule is not on origin/main'
    pins = {spec['path']: spec for spec in [rule['protocol'], rule['development'], *rule['dependencies']]}
    adapter_path = OUT / 'RULE_SOURCE_ADAPTER.json'
    adapter = read(adapter_path)
    if adapter:
        adapter_rel = str(adapter_path.relative_to(ROOT))
        assert git('rev-parse', f'origin/main:{adapter_rel}') == git('hash-object', adapter_rel)
        assert adapter['original_rule'] == pin(path) and not adapter['packets_generated']
        pins.update({spec['path']: spec for spec in adapter['changed_dependencies']})
    for spec in pins.values():
        verify(spec)
    return rule, git('log', '-1', '--format=%H', 'origin/main', '--', str(rel))


def stage2():
    import cz1759_packets as previous
    from ct1761_sources import select
    from cz1760_packets import practice_recipe
    from fm1577_common import encrypt
    from ls1748_data import readers

    rule, commit = pushed_rule()
    assert read(OUT / 'STAGE2.json') is None
    start_stage('STAGE2', rule_commit=commit, eye_reads=0)
    books = select()
    frame = read(OUT / 'PROTOCOL.json')['framing']
    windows = list(map(tuple, frame['planted_windows']))
    pairs = list(map(tuple, frame['opening_pairs']))
    tree = [(depth, list(map(tuple, groups))) for depth, groups in frame['opening_tree']]
    sites = readers(N)
    namespace = dict(random=random, readers=lambda n, a: sites)
    definitions(ROOT / 'scripts/tq1283_common.py', {'defect', 'keygen', 'legal'}, namespace)
    rows, texts = [], set()
    with patch.multiple(previous, seed=seed, recipe=lambda: practice_recipe(pairs, tree)):
        for label in LABELS:
            base = f'fresh-{label}'
            book = books[label]
            text, offsets = previous.source(N, base, book, windows)
            identity = sha256(bytes(letter for message in text for letter in message)).hexdigest()
            assert identity not in texts
            texts.add(identity)
            for kind in ('L1249', 'cyclic'):
                case = f'{base}-{kind}'
                key_seed = seed(case + '/key')
                if kind == 'L1249':
                    key, tries = namespace['keygen'](key_seed, N)
                    key['plaintext'] = text
                    draw = dict(rejected_rows=sum(tries) - len(tries))
                else:
                    key = cyclic_key(text, sites, case)
                    draw = {}
                packet = dict(n=N, sites=sites, ciphertext=encrypt(text, key['q'], key['T'], sites))
                rows.append(evaluate(case, kind, packet, key, windows, [tuple(rule['trim'])],
                                     language=label[:2], book=book['id'], source_seed=seed(base + '/text'),
                                     offsets=offsets, source_draw_sha256=identity, key_seed=key_seed, **draw))
    assert [row['label'] for row in rows] == rule['fresh_case_labels']
    grades = gate(rows, 0, cyclic_minimum=rule['validation_gate']['commuting_zero_of_four_minimum'])
    checkpoint('STAGE2', status='PASS' if grades['passes'] else 'FAIL', rows=rows,
               grade=grades, eye_reads=0, rule_commit=commit, solver_runs=0)


def stage3():
    from ct1761_measure import certificate, coordinates, square_measure, trim

    rule, commit = pushed_rule()
    validation = read(OUT / 'STAGE2.json')
    assert validation is not None and validation['rule_commit'] == commit
    assert read(OUT / 'STAGE3_START.json') is None and read(OUT / 'STAGE3.json') is None
    start_stage('STAGE3', rule_commit=commit, fresh_gate=validation['status'])
    if validation['status'] != 'PASS':
        checkpoint('STAGE3', status='SKIP', reason='Fresh control gate failed', eye_source_reads=0)
        return
    raw = (ROOT / PUBLIC_EYE).read_bytes()
    assert sha256(raw).hexdigest() == EYE_SOURCE_SHA
    messages = json.loads(raw)['messages']
    cipher = [messages[name]['values'][1:] for name in EYE_NAMES]
    framed = (json.dumps(dict(ciphertext=cipher), sort_keys=True, indent=2) + '\n').encode()
    assert sha256(framed).hexdigest() == EYE_FRAMED_SHA
    maximal = detect(cipher)
    kept = trim(maximal, *rule['trim'])
    squares = square_measure(cipher, kept)
    witnesses = [w | dict(coordinates=[coordinates(cipher, kept, *a) for a in w['arrows']])
                 for w in squares['failures']]
    checkpoint('STAGE3', status='COMPLETE', trim=rule['trim'], maximal=maximal, trimmed=kept,
               trimmed_lengths=[w[-1] for w in kept], failed=squares['failed'], defined=squares['defined'],
               fact34=certificate(cipher, maximal, kept), witnesses=witnesses,
               fresh_grade=validation['grade'], rule_commit=commit, eye_source_reads=1,
               eye_source=dict(path=PUBLIC_EYE, sha256=EYE_SOURCE_SHA, bytes=len(raw),
                               framed_sha256=EYE_FRAMED_SHA), key_fit=False, solver_runs=0)


if __name__ == '__main__':
    setup()
    {name: globals()[name] for name in ('stage0', 'stage1', 'freeze', 'stage2', 'stage3')}[sys.argv[1]]()
