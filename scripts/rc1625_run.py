"""Freeze and dispatch the step 1625 opened practice comparisons."""
from collections import Counter
from hashlib import sha256
from importlib.metadata import version
import json
import sys

import pysolvers

from cf1583_worker import prefix_packet
from cf1617_run import make_shuffle
from cf1617_toys import encode
from fm1577_common import decrypt, read, replay, write
from gp1581_grade import grade_plant
from hr1604_runtime import checked
from rc1625_runtime import OUT, ROOT, WORK, before, checkpoint, elapsed, pin, timed

HISTORY = ROOT / 'results/cardflow29_1617_20261122'
ARCHIVE = ROOT / 'results/enprefix29_1610_20261122'
PREVIOUS = ROOT / 'results/rowrefine29_1622_20261122'
EXPORT = ROOT / 'generated/ep1610/inputs'
ASSETS = ROOT / 'generated/hr1604/assets'
CUTS = [92, 95, 110, 94, 127, 115, 110, 111, 106]
FI, EN = '1580-fi1-960', '1580-en0-960'
CAPS = {FI: dict(prefix=240, ending=30), EN: dict(prefix=540, ending=45)}
ARMS = ('stock', 'r1')
TOY_CAP, KNOWN_CAP, SHUFFLE_CAP = 90, 360, 80
CAP_STATUS = {'TIME_CAP', 'MEMORY_CAP', 'ROUND_CAP'}
PINNED_FILES = ('wl1585_coordinates.py', 'wr1580_toys.py', 'rc1625_prefix.py',
                'rc1625_checks.py', 'rc1625_shuffle.py', 'rc1625_runtime.py', 'rc1625_run.py')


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
    before('FREEZE')
    prior_path = HISTORY / 'FREEZE.json'
    prior = read(prior_path)
    previous_path = PREVIOUS / 'FREEZE.json'
    previous = read(previous_path)
    pins = [checked(ROOT / spec['path'], spec) for spec in
            [prior['plan'], *prior['code'], *prior['archived_commitments'], *prior['baseline_and_ending_pins']]]
    versions = prior['versions']
    assert (sys.version, version('numpy'), version('python-sat')) == (
        versions['python'], versions['numpy'], versions['sat'])
    assert checked(pysolvers.__file__, versions['native']) == versions['native']
    retained_path = ARCHIVE / 'RETENTION.json'
    retained = {row['path']: row for row in read(retained_path)['retained_inputs_and_certificates']}
    allowed_answers = {FI: 'fi1', EN: 'en0'}
    cases = {}
    for label, layout in ((FI, 'floor-01-rev'), (EN, 'stride-01')):
        full_path, prefix_path = EXPORT / f'{label}.json', EXPORT / f'{label}.prefix.json'
        archived = prior['cases'][label]
        result = {}
        for name, path, spec in zip(('full', 'prefix'), (full_path, prefix_path),
                                    archived['inputs'], strict=True):
            assert retained[str(path.relative_to(ROOT))] == spec == previous['cases'][label][name]
            result[name] = checked(path, spec)
        packet, cropped = read(full_path), read(prefix_path)
        assert (packet['n'], packet['a'], len(packet['crib']), sum(map(len, packet['ciphertext']))) == (29, 27, 9, 1027)
        assert prefix_packet(packet) == cropped and list(map(len, cropped['crib'])) == CUTS
        assert sum(CUTS) == 960 and all(None not in line for line in cropped['crib'])
        assert packet['names'] == packet['moves'] == []
        answer_path = ROOT / f'generated/wr1580/answers/{allowed_answers[label]}.json'
        answer_spec = archived['planted_key']
        assert answer_spec == previous['cases'][label]['answer']
        assert answer_spec['path'] == str(answer_path.relative_to(ROOT))
        result['answer'] = checked(answer_path, answer_spec)
        cases[label] = result | dict(layout=layout, readers=packet['sites'])
        pins.extend(result.values())

    packet = read(ROOT / cases[EN]['full']['path'])
    recipe = prior['suffix_shuffles'][EN]
    assert recipe['seed'] == previous['control']['seed'] == 161700
    shuffle = make_shuffle(packet, recipe['seed'])
    for body, altered, cut, changed in zip(packet['ciphertext'], shuffle['ciphertext'], CUTS,
                                           recipe['changed_by_body'], strict=True):
        assert body[:cut] == altered[:cut] and Counter(body[cut:]) == Counter(altered[cut:])
        assert sum(x != y for x, y in zip(body, altered, strict=True)) == changed
    shuffle_path = WORK / 'inputs/1580-en0-960-suffix-shuffle.json'
    write(shuffle_path, shuffle)
    shuffle_pin = checked(shuffle_path, recipe['packet'])
    checked(shuffle_path, previous['control']['packet'])
    control = dict(packet=shuffle_pin, seed=recipe['seed'], changed_by_body=recipe['changed_by_body'],
                   identical_suffix_multisets=True, **check_crop(shuffle_path, cases[EN]['prefix']))
    pins.extend([shuffle_pin, pin(prior_path), pin(previous_path), pin(OUT / 'PLAN.md')])
    pins.extend(pin(ROOT / 'scripts' / script) for script in PINNED_FILES)
    ordered = [(label, arm, (CAPS[label]['prefix'], CAPS[label]['ending'])) for label in (FI, EN) for arm in ARMS]
    assert sum(sum(caps) for _, _, caps in ordered) + SHUFFLE_CAP == 1790
    checkpoint('FREEZE', status='FROZEN', cases=cases, control=control, caps=CAPS, ordered=ordered,
               shuffle_cap=SHUFFLE_CAP, toy_cap=TOY_CAP, known_key_cap=KNOWN_CAP, pins=pins,
               versions=versions, known=960, correct_required=1007, cuts=CUTS)


def check_crop(shuffle_path, original_spec):
    generated = WORK / 'inputs/1580-en0-960-suffix-shuffle.prefix.json'
    write(generated, prefix_packet(read(shuffle_path)))
    original = ROOT / original_spec['path']
    assert generated.read_bytes() == original.read_bytes()
    return dict(identical_masked_crop_bytes=True, crop=checked(generated, original_spec))


def frozen():
    manifest = read(OUT / 'FREEZE.json')
    for spec in manifest['pins']:
        checked(ROOT / spec['path'], spec)
    return manifest


def correctness(manifest):
    before('TOYS', required=TOY_CAP)
    run, raw = timed('projected-keys', TOY_CAP, 'rc1625_checks.py', 'toys')
    assert run['status'] == 'PASS', run['status']
    checkpoint('TOYS', status='PASS', sets=raw['checks'], run=run['tag'])

    before('KNOWN_KEY', required=KNOWN_CAP)
    paths = [ROOT / manifest['cases'][name][role]['path'] for name in (FI, EN)
             for role in ('prefix', 'answer')]
    run, raw = timed('known-key', KNOWN_CAP, 'rc1625_checks.py', 'known', *paths)
    assert run['status'] == 'PASS', run['status']
    checkpoint('KNOWN_KEY', status='PASS', packets=raw['checks'], run=run['tag'])


def record_key(tag, role, witness, packet_spec, readers, replays):
    path = OUT / 'CERTIFICATES.json'
    archive = read(path) if path.exists() else dict(keys={}, replays=[])
    key = {field: witness[field] for field in ('q', 'T')} | dict(sites=readers)
    key_hash = digest(key)
    archive['keys'][key_hash] = key
    archive['replays'].append(dict(run=tag, role=role, packet=packet_spec, exact_messages=replays,
                                   key_sha256=key_hash, plaintext_sha256=digest(witness['plaintext'])))
    write(path, archive)
    return key_hash


def collect_endings(run, raw, packet_spec, tag, readers):
    packet = read(ROOT / packet_spec['path'])
    results = {}
    for role in ('witness', 'certificate'):
        if (witness := raw.get(role)) is not None:
            count = physical(packet, witness)
            results[role] = dict(messages=count, key_sha256=record_key(tag, role, witness,
                                                                       packet_spec, readers, count))
    if results:
        assert raw['endings_found'] > 0
    if run['status'] == 'C1_PICK':
        assert 'certificate' in results
    return results


def arm(manifest, label, coordinate, reserved_after):
    case = manifest['cases'][label]
    prefix_spec, full_spec = (case[field] for field in ('prefix', 'full'))
    prefix_path, full_path = (ROOT / spec['path'] for spec in (prefix_spec, full_spec))
    tag = f'{label}-{coordinate}'
    caps = CAPS[label]
    before(tag + '-prefix', required=sum(caps.values()) + reserved_after)
    prefix, raw = timed(tag + '-prefix', caps['prefix'], 'rc1625_prefix.py', coordinate, prefix_path,
                        recovery=True, reserved_after=caps['ending'] + reserved_after)
    expected = read(OUT / 'KNOWN_KEY.json')['packets'][label]['arms'][coordinate]['cnf']
    if prefix.get('initial_cnf') is not None:
        assert prefix['initial_cnf'] == expected
    result = dict(case=label, arm=coordinate, layout=case['layout'], prefix=prefix['tag'],
                  prefix_status=prefix['status'], prefix_keys=0, ending=None, ending_status='NOT_DISPATCHED',
                  ending_reads=0, selected_reads=0, grade=None, qualifies=False)
    if prefix['status'] != 'SAT':
        return result
    key = raw['certificate']
    messages = physical(read(prefix_path), key)
    key_hash = record_key(tag, 'prefix', key, prefix_spec, case['readers'], messages)
    result.update(prefix_keys=1, prefix_replayed_messages=messages, prefix_key_sha256=key_hash,
                  prefix_output=prefix['output'])
    checkpoint(tag + '-PREFIX_KEY', status='VERIFIED', key_sha256=key_hash, exact_messages=messages)

    before(tag + '-ending', required=caps['ending'] + reserved_after)
    language = 'fi' if label == FI else 'en'
    ending, raw = timed(tag + '-ending', caps['ending'], 'cf1617_ending.py', full_path,
                        ROOT / prefix['output']['path'], ASSETS, language, recovery=True,
                        reserved_after=reserved_after)
    witnesses = collect_endings(ending, raw, full_spec, tag, case['readers'])
    result.update(ending=ending['tag'], ending_status=ending['status'],
                  ending_reads=raw.get('endings_found', 0), selected_reads=int('certificate' in witnesses),
                  endings_replayed=witnesses)
    if 'certificate' in witnesses:
        packet, answer = read(full_path), read(ROOT / case['answer']['path'])
        assert answer['layout'] == case['layout']
        result['grade'] = grade(packet, answer, raw['certificate'])
        result['qualifies'] = ending['status'] == 'C1_PICK' and result['grade']['passed']
    return result


def pair(manifest, label, reserve):
    rows = []
    for index, coordinate in enumerate(ARMS):
        row = arm(manifest, label, coordinate, reserve + (1-index)*sum(CAPS[label].values()))
        rows.append(row)
        checkpoint(f'{label}-{coordinate}', status='QUALIFIED' if row['qualifies'] else 'UNRESOLVED'
                   if {row['prefix_status'], row['ending_status']} & CAP_STATUS else 'NO_QUALIFYING_READ',
                   result=row)
    return rows


def shuffle(manifest, r1_row):
    before('SHUFFLE', required=SHUFFLE_CAP)
    spec = manifest['control']['packet']
    shuffled_path = ROOT / spec['path']
    crop = check_crop(shuffled_path, manifest['cases'][EN]['prefix'])
    output = r1_row['prefix_output']
    prior_path = ROOT / checked(ROOT / output['path'], output)['path']
    prior = read(prior_path)['certificate']
    readers = manifest['cases'][EN]['readers']
    assert digest({field: prior[field] for field in ('q', 'T')} | dict(sites=readers)) == r1_row['prefix_key_sha256']
    assert physical(read(ROOT / crop['crop']['path']), prior) == 9
    trace = WORK / 'runs/english-shuffle-tails.jsonl'
    run, raw = timed('english-shuffle-ending', SHUFFLE_CAP, 'rc1625_shuffle.py', shuffled_path,
                     prior_path, ASSETS, trace, recovery=True)
    hits = collect_endings(run, raw, spec, 'english-shuffle', readers)
    trace_lines = sum(1 for line in trace.read_text().splitlines() if line) if trace.exists() else 0
    selected = 'certificate' in hits
    pending_review = trace_lines > 0 and not selected
    result = ('ALARM' if selected else 'WITHHELD_TAIL_REVIEW' if pending_review
              else 'SILENT_CAP_PROVISIONAL' if run['status'] in CAP_STATUS else 'SILENT_' + run['status'])
    checkpoint('SHUFFLE', status=result, run=run['tag'], ending_status=run['status'],
               saved_prefix_key_sha256=r1_row['prefix_key_sha256'], crop=crop, trace=pin(trace) if trace.exists() else None,
               trace_lines=trace_lines, selected=selected, legal_witnesses=hits)


def main():
    stage = 'FREEZE'
    try:
        freeze()
        manifest = frozen()
        stage = 'CORRECTNESS'
        correctness(manifest)
        stage = 'PILOT'
        before(stage, required=2*sum(CAPS[FI].values()))
        pilot = pair(frozen(), FI, 0)
        passed = all(row['qualifies'] for row in pilot)
        checkpoint(stage, status='PASS' if passed else 'UNRESOLVED', rows=pilot)
        if not passed:
            checkpoint('ENGLISH', status='NOT_RUN_PILOT', attempted_opened_development_rows=0)
            checkpoint('SHUFFLE', status='NOT_TRIGGERED', reason='Both Finnish arms must qualify')
            return

        stage = 'ENGLISH'
        reserve = 2*sum(CAPS[EN].values()) + SHUFFLE_CAP
        try:
            before(stage, required=reserve)
        except TimeoutError as error:
            checkpoint(stage, status='NOT_RUN_TIME', attempted_opened_development_rows=0, reason=str(error))
            checkpoint('SHUFFLE', status='NOT_TRIGGERED', reason='English pair skipped as a unit')
            return
        english = pair(frozen(), EN, SHUFFLE_CAP)
        baseline, relabelled = english
        qualified = [row['arm'] for row in english if row['qualifies']]
        verdict = {(): 'UNRESOLVED', ('stock',): 'STOCK_ONLY', ('r1',): 'R1_ONLY_PENDING_CONTROL',
                   ARMS: 'SHARED_SUCCESS'}[tuple(qualified)]
        checkpoint(stage, status=verdict, rows=english, attempted_opened_development_rows=1,
                   supplied_letters=960, supplied_layout='stride-01', reserved_shuffle_seconds=SHUFFLE_CAP)

        stage = 'SHUFFLE'
        if relabelled['qualifies'] and not baseline['qualifies']:
            shuffle(manifest, relabelled)
        else:
            checkpoint(stage, status='NOT_TRIGGERED', reason='The English outcome was ' + verdict)
    except Exception as error:
        checkpoint('STOP', status='ERROR', stage_name=stage, reason=repr(error))
        raise
    finally:
        assert elapsed() < 7200


if __name__ == '__main__':
    main()
