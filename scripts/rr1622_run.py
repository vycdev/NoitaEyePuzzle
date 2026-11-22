"""Freeze, run and verify the paired row-ordered W4 prefix comparison."""
from collections import Counter
from hashlib import sha256
from importlib.metadata import version
import json
import shutil
import sys

from cf1583_worker import prefix_packet
from cf1617_run import make_shuffle
from cf1617_toys import encode
from fm1577_common import decrypt, read, replay, write
from gp1581_grade import grade_plant
from hr1604_runtime import checked
from rr1622_runtime import OUT, ROOT, WORK, before, checkpoint, elapsed, pin, timed

HISTORY = ROOT / 'results/cardflow29_1617_20261122'
ARCHIVE = ROOT / 'results/enprefix29_1610_20261122'
EXPORT = ROOT / 'generated/ep1610'
ASSETS = ROOT / 'generated/hr1604/assets'
CUTS = [92, 95, 110, 94, 127, 115, 110, 111, 106]
FI, EN = '1580-fi1-960', '1580-en0-960'
CAPS = {FI: dict(prefix=300, ending=30), EN: dict(prefix=300, ending=45)}
ARMS = ('stock', 'refine')
UNSAT = {'UNSAT', 'UNSAT_ROOT'}


def digest(value):
    return sha256(json.dumps(value, separators=(',', ':')).encode()).hexdigest()


def physical(packet, witness):
    sites = packet['sites']
    assert all(witness.get(field, sites) == sites for field in ('sites', 'readers'))
    q, rows, text = (witness[field] for field in ('q', 'T', 'plaintext'))
    assert encode(q, rows, sites, text) == packet['ciphertext']
    assert replay(packet, witness, 'W4') == len(packet['crib'])
    return len(packet['crib'])


def grade(packet, answer, witness):
    marked = packet | dict(kind='plant', reader_condition='family-F', known_letter_masks={'960': CUTS})
    sites = packet['sites']
    assert answer['readers'] == sites and witness.get('sites', sites) == sites
    return grade_plant(marked, answer | dict(sites=sites), witness | dict(sites=sites),
                       witness['plaintext'], 960)


def freeze():
    before('BUILD', required=420)
    prior_path = HISTORY / 'FREEZE.json'
    prior = read(prior_path)
    specs = [prior['plan'], *prior['code'], *prior['archived_commitments'],
             *prior['baseline_and_ending_pins']]
    pins = [checked(ROOT / spec['path'], spec) for spec in specs]
    versions = prior['versions']
    assert (sys.version, version('numpy'), version('python-sat')) == (
        versions['python'], versions['numpy'], versions['sat'])
    retained_path = ARCHIVE / 'RETENTION.json'
    audit_path = ARCHIVE / 'CASE_REPLAY_AUDIT.json'
    retained = {row['path']: row for row in read(retained_path)['retained_inputs_and_certificates']}
    answer_pins = {row['case']: row['planted_answer'] for row in read(audit_path)['rows']}
    cases = {}
    for label, layout in ((FI, 'floor-01-rev'), (EN, 'stride-01')):
        full_path = EXPORT / f'inputs/{label}.json'
        prefix_path = EXPORT / f'inputs/{label}.prefix.json'
        archived = prior['cases'][label]
        packet_pins = []
        for path, spec in zip((full_path, prefix_path), archived['inputs'], strict=True):
            assert retained[str(path.relative_to(ROOT))] == spec
            packet_pins.append(checked(path, spec))
        packet, cropped = read(full_path), read(prefix_path)
        assert (packet['n'], packet['a'], len(packet['crib']), sum(map(len, packet['ciphertext']))) == (29, 27, 9, 1027)
        assert prefix_packet(packet) == cropped and list(map(len, cropped['crib'])) == CUTS
        assert sum(CUTS) == 960 and all(None not in line for line in cropped['crib'])
        assert packet['names'] == packet['moves'] == []
        answer_spec = archived['planted_key']
        assert answer_pins[label] == answer_spec
        answer_path = ROOT / answer_spec['path']
        answer_pin = checked(answer_path, answer_spec)
        answer = read(answer_path)
        assert answer['layout'] == layout and answer['readers'] == packet['sites']
        prefix_answer = answer | dict(plaintext=[body[:cut] for body, cut in zip(answer['plaintext'], CUTS, strict=True)])
        cases[label] = dict(full=packet_pins[0], prefix=packet_pins[1], answer=answer_pin,
                            layout=layout, readers=packet['sites'],
                            opened_full_replay=physical(packet, answer),
                            opened_prefix_replay=physical(cropped, prefix_answer))
        pins.extend([*packet_pins, answer_pin])

    packet = read(ROOT / cases[EN]['full']['path'])
    recipe = prior['suffix_shuffles'][EN]
    shuffle = make_shuffle(packet, recipe['seed'])
    assert recipe['seed'] == 161700 and prefix_packet(shuffle) == read(ROOT / cases[EN]['prefix']['path'])
    for body, altered, cut, changed in zip(packet['ciphertext'], shuffle['ciphertext'], CUTS,
                                           recipe['changed_by_body'], strict=True):
        assert body[:cut] == altered[:cut] and Counter(body[cut:]) == Counter(altered[cut:])
        assert sum(a != b for a, b in zip(body, altered, strict=True)) == changed
    shuffle_path = WORK / 'inputs/1580-en0-960-suffix-shuffle.json'
    write(shuffle_path, shuffle)
    control = dict(packet=checked(shuffle_path, recipe['packet']), seed=recipe['seed'],
                   changed_by_body=recipe['changed_by_body'], identical_known_prefix=True,
                   identical_suffix_multisets=True)
    pins.append(control['packet'])

    cert_spec = prior['archived_finnish_certificate']['pin']
    assert cert_spec == retained[cert_spec['path']]
    cert_pin = checked(ROOT / cert_spec['path'], cert_spec)
    finnish = read(ROOT / cases[FI]['full']['path'])
    archived_fi = read(ROOT / cert_pin['path'])
    count = physical(finnish, archived_fi)
    assert grade(finnish, read(ROOT / cases[FI]['answer']['path']), archived_fi)['correct'] == 1027
    cert_path = HISTORY / 'CERTIFICATES.json'
    certificates = read(cert_path)
    old_roles = {}
    for row in certificates['replays']:
        assert row['case'] == FI
        spec = row['packet']
        source = read(ROOT / checked(ROOT / spec['path'], spec)['path'])
        key = certificates['keys'][row['key_sha256']]
        assert digest(key) == row['key_sha256']
        text = decrypt(source['ciphertext'], key['q'], key['T'], source['sites'])
        assert digest(text) == row['plaintext_sha256']
        old_roles[row['stage'] + '-' + row['role']] = physical(source, key | dict(plaintext=text))
    assert old_roles == {'prefix-certificate': 9, 'ending-certificate': 9, 'ending-witness': 9}
    pins.extend([cert_pin, pin(cert_path), pin(prior_path), pin(OUT / 'PLAN.md')])
    pins.extend(pin(ROOT / f'scripts/rr1622_{script}.py') for script in ('prefix', 'checks', 'runtime', 'run'))
    checkpoint('FREEZE', status='FROZEN', cases=cases, control=control, caps=CAPS, arms=ARMS,
               pins=pins, versions=versions, known=960, correct_required=1007, cuts=CUTS,
               archived_replays=dict(step1610=count, step1617=old_roles))


def frozen():
    manifest = read(OUT / 'FREEZE.json')
    for spec in manifest['pins']:
        checked(ROOT / spec['path'], spec)
    return manifest


def build():
    manifest = frozen()
    paths = [ROOT / manifest['cases'][name]['prefix']['path'] for name in (FI, EN)]
    run, raw = timed('checks-final', 420, 'rr1622_checks.py', *paths)
    assert run['status'] == 'PASS' and raw['toys']['forced_refinement']
    checkpoint('BUILD', status='PASS', timed_run=run, **{k: raw[k] for k in ('toys', 'production')})


def record_key(case, tag, role, witness, packet_spec, replays):
    path = OUT / 'CERTIFICATES.json'
    archive = read(path) if path.exists() else dict(keys={}, replays=[])
    key = {field: witness[field] for field in ('q', 'T')}
    key['sites'] = case['readers']
    key_hash = digest(key)
    archive['keys'][key_hash] = key
    archive['replays'].append(dict(run=tag, role=role, packet=packet_spec, exact_messages=replays,
                                   key_sha256=key_hash, plaintext_sha256=digest(witness['plaintext'])))
    write(path, archive)


def cell(manifest, label, arm, shuffle=False):
    case = manifest['cases'][label]
    prefix_spec = case['prefix']
    full_spec = manifest['control']['packet'] if shuffle else case['full']
    prefix_path, full_path = (ROOT / spec['path'] for spec in (prefix_spec, full_spec))
    tag = f'{label}-{arm}' + ('-shuffle' if shuffle else '')
    caps = CAPS[label]
    prefix, raw = timed(tag + '-prefix', caps['prefix'], 'rr1622_prefix.py', arm, prefix_path)
    expected = read(OUT / 'BUILD.json')['production'][prefix_path.stem]
    if prefix.get('initial_cnf') is not None:
        assert expected[arm] == prefix['initial_cnf']
        if arm == 'refine':
            assert expected['plan'] == prefix['row_plan']
    result = dict(case=label, layout=case['layout'], arm=arm, shuffle=shuffle, caps=caps,
                  prefix=prefix, prefix_replays=0, ending=None, ending_replays={},
                  grade=None, qualifies=False, legal_ending=False)
    if prefix['status'] != 'SAT':
        result['stage'] = 'prefix'
        return result
    candidate = raw['certificate']
    result['prefix_replays'] = physical(read(prefix_path), candidate)
    record_key(case, tag, 'prefix', candidate, prefix_spec, result['prefix_replays'])

    language = label.split('-')[1][:2]
    ending, ending_raw = timed(tag + '-ending', caps['ending'], 'cf1617_ending.py', full_path,
                              ROOT / prefix['output']['path'], ASSETS, language)
    result['ending'] = ending
    packet = read(full_path)
    for role in ('witness', 'certificate'):
        if (witness := ending_raw.get(role)) is not None:
            count = physical(packet, witness)
            record_key(case, tag, role, witness, full_spec, count)
            result['ending_replays'][role] = count
    result['legal_ending'] = bool(result['ending_replays'])
    if not shuffle and (witness := ending_raw.get('certificate')) is not None:
        result['grade'] = grade(packet, read(ROOT / case['answer']['path']), witness)
        result['qualifies'] = ending['status'] == 'C1_PICK' and result['grade']['passed']
    result['stage'] = ('qualified' if result['qualifies'] else 'grading' if ending['status'] == 'C1_PICK'
                       else 'C1' if result['legal_ending'] else 'ending')
    return result


def paired(manifest, label):
    rows = []
    stage = 'PILOT' if label == FI else 'ENGLISH'
    for arm in ARMS:
        rows.append(cell(manifest, label, arm))
        checkpoint(stage + '_' + arm.upper(), status='PASS' if rows[-1]['qualifies'] else 'MISS',
                   row=rows[-1])
    return rows


def main():
    stage = 'BUILD'
    try:
        freeze()
        build()
        stage = 'PILOT'
        before(stage, required=2 * sum(CAPS[FI].values()))
        manifest = frozen()
        pilot = paired(manifest, FI)
        passed = all(row['qualifies'] for row in pilot)
        checkpoint(stage, status='PASS' if passed else 'PILOT_WEAK',
                   qualified={row['arm']: int(row['qualifies']) for row in pilot},
                   dispositions={row['arm']: row['stage'] for row in pilot})
        if not passed:
            checkpoint('ENGLISH', status='NOT_RUN_PILOT_WEAK', attempted=0)
            checkpoint('SHUFFLE', status='NOT_TRIGGERED', reason='Finnish pilot did not pass')
            return
        stage = 'ENGLISH'
        reserve = sum(CAPS[EN].values())
        before(stage, required=3 * reserve)
        english = paired(manifest, EN)
        stock, refine = english
        checkpoint(stage, status='COMPLETE', opened_cases=1,
                   qualified={row['arm']: int(row['qualifies']) for row in english},
                   shuffle_reserved_seconds=reserve)
        stage = 'SHUFFLE'
        if not refine['qualifies']:
            checkpoint(stage, status='NOT_TRIGGERED', reason='Refinement had no qualifying English read',
                       improvement=False)
            return
        before(stage, required=reserve)
        control = cell(manifest, EN, 'refine', shuffle=True)
        final = control['ending'] or control['prefix']
        status = ('ALARM' if control['legal_ending'] else 'UNSAT' if final['status'] in UNSAT
                  else 'NO_ENDING_OBSERVED')
        checkpoint(stage, status=status, control=control,
                   improvement=not stock['qualifies'] and not control['legal_ending'])
    except (AssertionError, OSError, RuntimeError) as exc:
        checkpoint('STOP', status='ERROR', stage_name=stage, reason=repr(exc))
        raise
    finally:
        assert elapsed() < 7200


if __name__ == '__main__':
    main()
