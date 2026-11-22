"""Verify, freeze and run the opened step 1620 prefix and ending tests."""
from collections import Counter
from hashlib import sha256
from importlib.metadata import version
import json
import sys

from cf1583_worker import prefix_packet
from cf1617_run import make_shuffle
from cf1617_toys import encode
from fm1577_common import awake, decrypt, read, replay, write
from gp1581_grade import grade_plant
from hr1604_runtime import checked
from spf1620_runtime import OUT, ROOT, WORK, before, checkpoint, elapsed, pin, timed
from spf1620_trajectories import PrefixTree

HISTORY = ROOT / 'results/cardflow29_1617_20261122'
ARCHIVE = ROOT / 'results/enprefix29_1610_20261122'
EXPORT = ROOT / 'generated/ep1610'
ASSETS = ROOT / 'generated/hr1604/assets'
CUTS = [92, 95, 110, 94, 127, 115, 110, 111, 106]
FI, EN = '1580-fi1-960', '1580-en0-960'
CAPS = dict(contradiction=30, prefix=360, ending=180)
UNSAT = {'UNSAT', 'UNSAT_ROOT'}


def compact_digest(value):
    return sha256(json.dumps(value, separators=(',', ':')).encode()).hexdigest()


def reader_key(packet, witness):
    readers = packet['sites']
    for field in ('sites', 'readers'):
        assert witness.get(field, readers) == readers
    return witness | dict(sites=readers)


def physical(packet, witness):
    key = reader_key(packet, witness)
    assert len(packet['ciphertext']) == replay(packet, key, 'W4')
    assert encode(key['q'], key['T'], key['sites'], key['plaintext']) == packet['ciphertext']
    assert decrypt(packet['ciphertext'], key['q'], key['T'], key['sites']) == key['plaintext']
    return dict(rotate_and_pull_messages=len(key['plaintext']),
                independent_position_push_messages=len(key['plaintext']), crib=True)


def grade(packet, answer, witness):
    marked = packet | dict(kind='plant', reader_condition='family-F', known_letter_masks={'960': CUTS})
    return grade_plant(marked, reader_key(packet, answer), reader_key(packet, witness),
                       witness['plaintext'], 960)


def archived_inputs():
    frozen = read(HISTORY / 'FREEZE.json')
    specs = [*frozen['code'], *frozen['archived_commitments'], *frozen['baseline_and_ending_pins'], frozen['plan']]
    historical_pins = [checked(ROOT / spec['path'], spec) for spec in specs]
    versions = frozen['versions']
    assert (sys.version, version('numpy'), version('python-sat')) == (
        versions['python'], versions['numpy'], versions['sat'])
    retained = {row['path']: row for row in read(ARCHIVE / 'RETENTION.json')['retained_inputs_and_certificates']}
    cases = {}
    for label, layout in [(FI, 'floor-01-rev'), (EN, 'stride-01')]:
        prior = frozen['cases'][label]
        full_path = EXPORT / f'inputs/{label}.json'
        prefix_path = EXPORT / f'inputs/{label}.prefix.json'
        full, prefix = read(full_path), read(prefix_path)
        inputs = []
        for path, spec in zip((full_path, prefix_path), prior['inputs'], strict=True):
            assert retained[str(path.relative_to(ROOT))] == spec
            inputs.append(checked(path, spec))
        assert full['n'] == 29 and full['a'] == 27 and len(full['crib']) == 9
        assert sum(map(len, full['ciphertext'])) == 1027
        assert prefix_packet(full) == prefix and list(map(len, prefix['crib'])) == CUTS
        assert sum(CUTS) == 960 and all(x is not None for line in prefix['crib'] for x in line)
        assert full['names'] == full['moves'] == []
        answer_pin = checked(ROOT / prior['planted_key']['path'], prior['planted_key'])
        answer = read(ROOT / answer_pin['path'])
        assert answer['layout'] == layout and answer['readers'] == full['sites']
        cropped = answer | dict(plaintext=[line[:cut] for line, cut in zip(answer['plaintext'], CUTS, strict=True)])
        cases[label] = dict(full=inputs[0], prefix=inputs[1], answer=answer_pin, layout=layout,
                            true_readers=full['sites'], full_replay=physical(full, answer),
                            prefix_replay=physical(prefix, cropped))
    return frozen, historical_pins, cases


def controls(frozen, cases):
    negative = read(ROOT / cases[FI]['prefix']['path'])
    letters, cipher = negative['crib'][0][:3], negative['ciphertext'][0][:3]
    cipher[2] = (cipher[2] + 1) % negative['n']
    negative['crib'].append(letters)
    negative['ciphertext'].append(cipher)
    path = WORK / 'inputs/fi1-shared-state-conflict.json'
    write(path, negative)
    replicated = checked(path, frozen['pilot_negative'])
    prior_conflict = read(HISTORY / 'RUN_fi1-conflict-trajectory-prefix.json')
    assert PrefixTree(negative).conflict == prior_conflict['conflict']
    full = read(ROOT / cases[EN]['full']['path'])
    recipe = frozen['suffix_shuffles'][EN]
    shuffle = make_shuffle(full, recipe['seed'])
    assert prefix_packet(shuffle) == read(ROOT / cases[EN]['prefix']['path'])
    for body, altered, cut, changed in zip(full['ciphertext'], shuffle['ciphertext'], CUTS,
                                           recipe['changed_by_body'], strict=True):
        assert body[:cut] == altered[:cut]
        assert Counter(body[cut:]) == Counter(altered[cut:])
        assert sum(a != b for a, b in zip(body, altered, strict=True)) == changed
    path = WORK / 'inputs/1580-en0-960-suffix-shuffle.json'
    write(path, shuffle)
    return dict(contradiction=replicated, conflict=prior_conflict['conflict'],
                shuffle=checked(path, recipe['packet']),
                shuffle_seed=recipe['seed'], changed_by_body=recipe['changed_by_body'])


def baseline_certificate(frozen, case):
    full, prefix, answer = (read(ROOT / case[name]['path']) for name in ('full', 'prefix', 'answer'))
    history = read(HISTORY / 'CERTIFICATES.json')
    recovered = {}
    for row in history['replays']:
        spec = row['packet']
        packet = read(ROOT / checked(ROOT / spec['path'], spec)['path'])
        key = history['keys'][row['key_sha256']]
        assert compact_digest(key) == row['key_sha256']
        text = decrypt(packet['ciphertext'], key['q'], key['T'], packet['sites'])
        assert text is not None and compact_digest(text) == row['plaintext_sha256']
        witness = key | dict(plaintext=text, sites=packet['sites'])
        checked_replay = physical(packet, witness)
        assert row['exact_messages'] == checked_replay['rotate_and_pull_messages'] == 9
        recovered[(row['stage'], row['role'])] = witness
    ending = recovered['ending', 'certificate']
    assert recovered['prefix', 'certificate']['plaintext'] == prefix['crib']
    graded = grade(full, answer, ending)
    assert graded['passed'] and graded['correct'] == 1027
    archive_pin = frozen['archived_finnish_certificate']['pin']
    archived = read(ROOT / checked(ROOT / archive_pin['path'], archive_pin)['path'])
    assert archived['sites'] == ending['sites'] == case['true_readers']
    archive_check = physical(full, archived)
    assert grade(full, answer, archived)['correct'] == 1027
    return dict(readers=ending['sites'], grade=graded, archived_ep1610_check=archive_check,
                archived_1617_roles=len(recovered),
                prefix=read(HISTORY / 'RUN_1580-fi1-960-baseline-prefix.json'),
                ending=read(HISTORY / 'RUN_1580-fi1-960-baseline-ending.json'),
                original_trajectory=read(HISTORY / 'RUN_1580-fi1-960-trajectory-prefix.json'),
                old_en0=read(ARCHIVE / 'RUN_baseline-1580-en0-960.json'))


def build():
    before('BUILD')
    frozen, historical_pins, cases = archived_inputs()
    control = controls(frozen, cases)
    baseline = baseline_certificate(frozen, cases[FI])
    history_paths = [HISTORY / name for name in
                     ('FREEZE.json', 'BUILD.json', 'CERTIFICATES.json', 'GRADE_REPLAY.json',
                      'RUN_1580-fi1-960-baseline-prefix.json', 'RUN_1580-fi1-960-baseline-ending.json',
                      'RUN_1580-fi1-960-trajectory-prefix.json', 'RUN_fi1-conflict-trajectory-prefix.json')]
    history_paths.append(ARCHIVE / 'RUN_baseline-1580-en0-960.json')
    assert baseline['prefix']['status'] == 'SAT' and baseline['ending']['status'] == 'C1_PICK'
    assert baseline['old_en0']['status'] == 'TIME_CAP' and baseline['old_en0']['cap_seconds'] == 900
    run, raw = timed('verify-final', 120, 'spf1620_verify.py', ROOT / cases[FI]['prefix']['path'],
                     HISTORY / 'BUILD.json', HISTORY / 'RUN_1580-fi1-960-trajectory-prefix.json')
    if run['status'] != 'PASS':
        raise RuntimeError(f"Build checks ended with {run['status']}")
    checkpoint('BUILD', status='PASS', verification=raw, archived_baseline=baseline)
    before('FREEZE')
    paths = [ROOT / 'scripts' / f'spf1620_{name}.py' for name in ('run', 'runtime', 'trajectories', 'verify')]
    for name in ('PLAN.md', 'BUILD.json'):
        paths.append(OUT / name)
    paths.extend(history_paths)
    pins = [pin(path) for path in paths] + historical_pins
    for case in cases.values():
        pins.extend(case[key] for key in ('full', 'prefix', 'answer'))
    pins += [control['contradiction'], control['shuffle']]
    maximum = CAPS['contradiction'] + 3 * (CAPS['prefix'] + CAPS['ending'])
    assert maximum < 1800 and elapsed() + maximum + 180 < 7200
    checkpoint('FREEZE', status='FROZEN', pins=pins, cases=cases, controls=control,
               versions=frozen['versions'], caps=CAPS, start_mask=raw['sizes']['sparse']['initial_glyphs'],
               max_recovery_allocation_seconds=maximum, minimum_correct=1007,
               known=960, law='W4', reader_condition='true family-F layout supplied')


def verify_freeze():
    frozen = read(OUT / 'FREEZE.json')
    for spec in frozen['pins']:
        checked(ROOT / spec['path'], spec)
    assert frozen['caps'] == CAPS
    return frozen


def cell(frozen, label, *, shuffle=False):
    case = frozen['cases'][label]
    tag = label + ('-shuffle' if shuffle else '')
    prefix_path = ROOT / case['prefix']['path']
    full_spec = frozen['controls']['shuffle'] if shuffle else case['full']
    full_path = ROOT / full_spec['path']
    prefix, raw_prefix = timed(tag + '-prefix', CAPS['prefix'], 'spf1620_trajectories.py', prefix_path)
    row = dict(case=label, shuffle=shuffle, prefix=prefix, ending=None, grade=None, prefix_replay=None,
               ending_replays={}, legal_ending=False, qualifies=False)
    if label == FI:
        expected = read(OUT / 'BUILD.json')['verification']['sizes']['sparse']
        assert prefix['initial_cnf'] == expected['cnf']
        assert prefix['initial_glyphs'] == frozen['start_mask']
    if prefix['status'] != 'SAT':
        return row
    row['prefix_replay'] = physical(read(prefix_path), raw_prefix['certificate'])
    run, raw = timed(tag + '-ending', CAPS['ending'], 'cf1617_ending.py', full_path,
                     ROOT / prefix['output']['path'], ASSETS, label.split('-')[1][:2])
    row['ending'] = run
    packet = read(full_path)
    for role in ('witness', 'certificate'):
        key = raw.get(role)
        if key is not None:
            row['ending_replays'][role] = physical(packet, key)
    row['legal_ending'] = bool(row['ending_replays'])
    candidate = raw.get('certificate')
    if candidate is not None and not shuffle:
        row['grade'] = grade(packet, read(ROOT / case['answer']['path']), candidate)
        row['qualifies'] = run['status'] == 'C1_PICK' and row['grade']['passed']
    return row


def pilot():
    before('PILOT')
    frozen = verify_freeze()
    negative = ROOT / frozen['controls']['contradiction']['path']
    control, raw = timed('fi1-conflict', CAPS['contradiction'], 'spf1620_trajectories.py', negative)
    proved = control['status'] in UNSAT
    if proved:
        assert raw['conflict'] == frozen['controls']['conflict']
    row = cell(frozen, FI) if proved else None
    passed = proved and row['qualifies']
    checkpoint('PILOT', status='PASS' if passed else 'WEAK', contradiction=control,
               contradiction_proved=proved, finnish=row)
    return passed


def english():
    before('ENGLISH')
    frozen = verify_freeze()
    row = cell(frozen, EN)
    checkpoint('ENGLISH', status='QUALIFIES' if row['qualifies'] else 'NO_QUALIFYING_READ', english=row)
    if not row['qualifies']:
        checkpoint('SHUFFLE', status='NOT_TRIGGERED', reason='No qualifying English read')
        return
    before('SHUFFLE')
    control = cell(frozen, EN, shuffle=True)
    search = control['ending'] or control['prefix']
    status = ('ALARM' if control['legal_ending'] else 'UNSAT' if search['status'] in UNSAT
              else 'SILENT_WITHIN_CAP')
    checkpoint('SHUFFLE', status=status, control=control)


def main():
    stage = 'BUILD'
    try:
        build()
        stage = 'PILOT'
        if pilot():
            stage = 'ENGLISH'
            english()
        else:
            checkpoint('ENGLISH', status='NOT_RUN_PILOT_WEAK')
            checkpoint('SHUFFLE', status='NOT_TRIGGERED', reason='Pilot did not pass')
    except (AssertionError, OSError, RuntimeError) as exc:
        checkpoint('STOP', status='ERROR', stage_name=stage, reason=repr(exc))
        raise


if __name__ == '__main__':
    main()
