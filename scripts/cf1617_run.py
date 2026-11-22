"""Prepare and run the frozen opened-packet pilot and paired comparison."""
from collections import Counter
from importlib.metadata import version
from random import Random
import sys

from cf1583_worker import prefix_packet
from cf1617_runtime import LIMIT, OUT, ROOT, WORK, before, checkpoint, elapsed, pin, timed
from cf1617_trajectories import PrefixTree
from fm1577_common import read, replay, write
from gp1581_grade import grade_plant

ARCHIVE = ROOT / 'results/enprefix29_1610_20261122'
FROZEN = ROOT / 'results/freshgate960_1605_20261122/PINS.json'
ASSETS = ROOT / 'generated/hr1604/assets'
EXPORT = ROOT / 'generated/ep1610'
LABELS = ('1580-fi1-960', '1580-en0-960', '1580-en1-960')
CUTS = [92, 95, 110, 94, 127, 115, 110, 111, 106]
ARMS = {'baseline': 'lg1603_prefix.py', 'trajectory': 'cf1617_trajectories.py'}
UNSAT = {'UNSAT', 'UNSAT_ROOT'}


def check_pin(path, expected):
    spec = pin(path)
    assert all(spec[field] == expected[field] for field in ('bytes', 'sha256')), path
    return spec


def inputs(label):
    return EXPORT / f'inputs/{label}.json', EXPORT / f'inputs/{label}.prefix.json'


def answer_for(label):
    tag = label.split('-')[1]
    return ROOT / f'generated/wr1580/answers/{tag}.json'


def make_shuffle(packet, seed):
    rng = Random(seed)
    lines = []
    for body, cut in zip(packet['ciphertext'], CUTS, strict=True):
        tail = body[cut:]
        rng.shuffle(tail)
        lines.append(body[:cut] + tail)
    return packet | {'ciphertext': lines}


def preflight():
    before('BUILD')
    retained = ARCHIVE / 'RETENTION.json'
    audit = ARCHIVE / 'CASE_REPLAY_AUDIT.json'
    exports = {row['path']: row for row in read(retained)['retained_inputs_and_certificates']}
    opened = {row['case']: row['planted_answer'] for row in read(audit)['rows'] if row['case'] in LABELS}
    historical = read(FROZEN)
    frozen_specs = {row['path']: row for row in historical['files']}
    pinned = [check_pin(ROOT / name, spec) for name, spec in frozen_specs.items()
              if name.startswith('scripts/') or name.endswith('GUARD_THRESHOLDS.json') or 'pysolvers.' in name]
    versions = historical['versions']
    assert (version('numpy'), version('python-sat'), sys.version) == (
        versions['numpy'], versions['sat'], versions['python'])
    for name in ('lm_en.bin', 'lm_fi.bin', 'S_en.bin', 'S_fi.bin'):
        pinned.append(check_pin(ASSETS / name, frozen_specs[f'generated/sf1593/assets/{name}']))
    cases, controls = {}, {}
    for label in LABELS:
        full, prefix = inputs(label)
        source = [check_pin(p, exports[str(p.relative_to(ROOT))]) for p in (full, prefix)]
        packet, cropped = read(full), read(prefix)
        assert prefix_packet(packet) == cropped and list(map(len, cropped['crib'])) == CUTS
        assert (packet['n'], packet['a'], len(packet['crib'])) == (29, 27, 9)
        assert not any(packet[field] for field in ('names', 'moves'))
        assert not any(x is None for body in cropped['crib'] for x in body)
        answer = answer_for(label)
        answer_pin = check_pin(answer, opened[label])
        witness = read(answer)
        assert witness['readers'] == packet['sites']
        prefix_witness = witness | dict(plaintext=[row[:cut] for row, cut in zip(witness['plaintext'], CUTS)])
        census = PrefixTree(cropped)
        cases[label] = dict(inputs=source, planted_key=answer_pin, cuts=CUTS,
                            full_replays=replay(packet, witness, 'W4'),
                            prefix_replays=replay(cropped, prefix_witness, 'W4'),
                            tree_nodes=len(census.parents), equivalent_deck_positions=29*len(census.parents),
                            observed_glyphs=len(census.rank), glyph_priority=census.rank)
        if label != LABELS[0]:
            seed = 161700 + LABELS.index(label) - 1
            shuffle = make_shuffle(packet, seed)
            assert prefix_packet(shuffle) == cropped
            changed = [sum(x != y for x, y in zip(left, right, strict=True))
                       for left, right in zip(packet['ciphertext'], shuffle['ciphertext'], strict=True)]
            assert sum(changed) and all(Counter(left[cut:]) == Counter(right[cut:])
                                       for left, right, cut in zip(packet['ciphertext'], shuffle['ciphertext'],
                                                                   CUTS, strict=True))
            target = WORK / f'inputs/{label}-suffix-shuffle.json'
            write(target, shuffle)
            controls[label] = dict(packet=pin(target), seed=seed, changed_by_body=changed,
                                   exact_prefix=True, identical_tail_multisets=True)
    full, prefix = inputs(LABELS[0])
    cert = EXPORT / f'certificates/baseline-{LABELS[0]}.json'
    cert_pin = check_pin(cert, exports[str(cert.relative_to(ROOT))])
    assert replay(read(full), read(cert), 'W4') == 9
    packet = read(prefix)
    letters, cipher = packet['crib'][0][:3], packet['ciphertext'][0][:3]
    cipher[-1] = (cipher[-1] + 1) % packet['n']
    packet['crib'].append(letters)
    packet['ciphertext'].append(cipher)
    assert PrefixTree(packet).conflict is not None
    negative = WORK / 'inputs/fi1-shared-state-conflict.json'
    write(negative, packet)
    task = [pin(ROOT / 'scripts' / f'cf1617_{name}.py') for name in
            ('ending', 'run', 'runtime', 'toys', 'trajectories')]
    checkpoint('FREEZE', status='FROZEN', plan=pin(OUT / 'PLAN.md'), code=task,
               archived_commitments=[pin(path) for path in (retained, audit, FROZEN)],
               baseline_and_ending_pins=pinned, versions=versions,
               cases=cases, suffix_shuffles=controls, pilot_negative=pin(negative),
               archived_finnish_certificate=dict(pin=cert_pin, full_replays=9))
    run, raw = timed('oracle', 120, 'cf1617_toys.py')
    assert run['status'] == 'PASS' and raw['refinement_evidence']
    checkpoint('BUILD', status='PASS', oracle=raw, oracle_run=run, full_plant_replays=27,
               cropped_plant_replays=27, archived_finnish_certificate_replays=9)


def verify_freeze():
    frozen = read(OUT / 'FREEZE.json')
    specs = [frozen['plan'], frozen['pilot_negative'], *frozen['code'], *frozen['archived_commitments'],
             *frozen['baseline_and_ending_pins']]
    for row in frozen['cases'].values():
        specs.extend([*row['inputs'], row['planted_key']])
    specs.extend(row['packet'] for row in frozen['suffix_shuffles'].values())
    for spec in specs:
        check_pin(ROOT / spec['path'], spec)
    return frozen


def phase_a(tag, arm, cap, cropped):
    run, raw = timed(tag + '-prefix', cap, ARMS[arm], cropped)
    verified = run['status'] == 'SAT' and raw.get('certificate') is not None
    if verified:
        assert replay(read(cropped), raw['certificate'], 'W4') == len(read(cropped)['crib'])
        run = run | dict(replay_verified_messages=len(read(cropped)['crib']),
                         verified_by_seconds=raw.get('worker_elapsed_seconds', run['awake_seconds']),
                         worker_replay_complete_seconds=raw['elapsed_seconds'])
    else:
        assert run['status'] != 'SAT'
    return run, raw if verified else {}


def cell(label, arm, cap, *, shuffle=False):
    full, prefix = inputs(label)
    tag = f'{label}-{arm}'
    if shuffle:
        tag += '-shuffle'
        full = WORK / f'inputs/{label}-suffix-shuffle.json'
        assert prefix_packet(read(full)) == read(prefix)
    prefix_run, raw_prefix = phase_a(tag, arm, cap, prefix)
    row = dict(case=label, arm=arm, shuffle=shuffle, prefix=prefix_run, ending=None,
               grade=None, qualifies=False, legal_ending=False, prefix_verified=bool(raw_prefix))
    if not raw_prefix:
        return row
    assert prefix_run['output']
    language = label.split('-')[1][:2]
    run, raw = timed(tag + '-ending', 180, 'cf1617_ending.py', full, ROOT / prefix_run['output']['path'],
                     ASSETS, language)
    row['ending'] = run
    candidate = raw.get('certificate')
    legal = raw.get('witness') or candidate
    packet = read(full)
    if legal is not None:
        row['ending_replayed_messages'] = replay(packet, legal, 'W4')
        row['legal_ending'] = True
    if candidate is not None and not shuffle:
        assert replay(packet, candidate, 'W4') == 9
        marked = packet | dict(kind='plant', reader_condition='family-F', known_letter_masks={'960': CUTS})
        planted = read(answer_for(label))
        planted['sites'] = planted['readers']
        row['grade'] = grade_plant(marked, planted, candidate, candidate['plaintext'], 960)
        row['qualifies'] = run['status'] == 'C1_PICK' and row['grade']['passed']
    return row


def pilot():
    assert read(OUT / 'BUILD.json')['status'] == 'PASS'
    before('PILOT')
    frozen = verify_freeze()
    negative = ROOT / frozen['pilot_negative']['path']
    refutations = [phase_a(f'fi1-conflict-{arm}', arm, 30, negative)[0] for arm in ARMS]
    rows = []
    for arm in ARMS:
        rows.append(cell(LABELS[0], arm, 360))
        checkpoint('PILOT_PROGRESS', status='RUNNING', rows=rows, negative=refutations)
    toy_additions = len(read(OUT / 'BUILD.json')['oracle']['refinement_evidence'])
    passed = (all(row['qualifies'] for row in rows) and all(row['status'] in UNSAT for row in refutations)
              and (toy_additions > 0 or bool(rows[1]['prefix']['refinements'])))
    checkpoint('PILOT', status='PASS' if passed else 'PILOT_WEAK', rows=rows, negative=refutations,
               toy_additions=toy_additions, qualified=sum(row['qualifies'] for row in rows))
    return passed


def paired():
    assert read(OUT / 'PILOT.json')['status'] == 'PASS'
    before('PAIRED')
    verify_freeze()
    rows, shuffles = [], []
    for label, order in zip(LABELS[1:], (tuple(ARMS), tuple(reversed(ARMS))), strict=True):
        for arm in order:
            row = cell(label, arm, 900)
            rows.append(row)
            checkpoint('PAIRED_PROGRESS', status='RUNNING', rows=rows, shuffles=shuffles)
            if row['qualifies']:
                control = cell(label, arm, 900, shuffle=True)
                shuffles.append(control)
                checkpoint('PAIRED_PROGRESS', status='RUNNING', rows=rows, shuffles=shuffles)
    results = {(row['case'], row['arm']): row['qualifies'] for row in rows}
    gains = sum(results[label, 'trajectory'] and not results[label, 'baseline'] for label in LABELS[1:])
    alarm = any(row['legal_ending'] for row in shuffles)
    status = 'SHUFFLE_ALARM' if alarm else {0: 'NO_GAIN', 1: 'PARTIAL', 2: 'REPEATABLE'}[gains]
    checkpoint('PAIRED', status=status, rows=rows, shuffles=shuffles, gains=gains,
               prefix_verified={arm: sum(row['prefix_verified'] for row in rows if row['arm'] == arm)
                                for arm in ARMS},
               qualifying={arm: sum(row['qualifies'] for row in rows if row['arm'] == arm) for arm in ARMS})


def main():
    stage = 'BUILD'
    try:
        preflight()
        stage = 'PILOT'
        if pilot():
            stage = 'PAIRED'
            paired()
        else:
            checkpoint('PAIRED', status='NOT_RUN_PILOT_WEAK', rows=[], shuffles=[])
    except (AssertionError, OSError, RuntimeError) as exc:
        checkpoint('STOP', status='ERROR', stage=stage, reason=repr(exc))
        raise
    assert elapsed() < LIMIT


if __name__ == '__main__':
    main()
