"""Verify, freeze and compare short-move clauses on opened puzzle practices."""
from collections import Counter
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
import sys

import pysolvers

from cf1583_worker import prefix_packet
from cf1617_run import make_shuffle
from cf1617_toys import encode
from fm1577_common import read, replay, write
from gp1581_grade import grade_plant
from hr1604_runtime import checked
from lg1603_worker import c1
from sc1409_sat import SEED
from sc1629_paths import CLAUSE_LIMIT
from sc1629_runtime import OUT, ROOT, WORK, before, checkpoint, elapsed, pin, timed


ARCHIVE = ROOT / 'results/enprefix29_1610_20261122/RETENTION.json'
HISTORY = ROOT / 'results/cardflow29_1617_20261122/FREEZE.json'
EXPORT = ROOT / 'generated/ep1610/inputs'
ASSETS = ROOT / 'generated/hr1604/assets'
CUTS = [92, 95, 110, 94, 127, 115, 110, 111, 106]
FI, EN = '1580-fi1-960', '1580-en0-960'
CAPS = {FI: dict(prefix=240, ending=30), EN: dict(prefix=540, ending=45)}
ARMS = ('stock', 'augmented')
TINY_CAP, KNOWN_CAP, SHUFFLE_CAP = 90, 90, 45
SCRIPTS = ('sc1629_paths.py', 'sc1629_prefix.py', 'sc1629_checks.py', 'sc1629_run.py',
           'sc1629_runtime.py', 'sc1629_shuffle.py', 'cf1617_ending.py', 'wr1580_toys.py')


def digest(value):
    return sha256(json.dumps(value, separators=(',', ':')).encode()).hexdigest()


def physical(packet, witness):
    q, rows, text = (witness[field] for field in ('q', 'T', 'plaintext'))
    assert encode(q, rows, packet['sites'], text) == packet['ciphertext']
    return replay(packet, witness, 'W4')


def preflight():
    before('INPUTS')
    retained = {row['path']: row for row in read(ARCHIVE)['retained_inputs_and_certificates']}
    prior = read(HISTORY)
    known = prior['cases']
    archived_pins = {row['path']: row for row in prior['baseline_and_ending_pins'] + prior['code']}

    def retained_pin(path):
        return checked(path, retained[str(path.relative_to(ROOT))])

    cases = {}
    for label, layout, tag in ((FI, 'floor-01-rev', 'fi1'), (EN, 'stride-01', 'en0')):
        full, crop = (EXPORT / (label + name) for name in ('.json', '.prefix.json'))
        specs = [retained_pin(path) for path in (full, crop)]
        assert specs == known[label]['inputs']
        packet, prefix = read(full), read(crop)
        assert prefix_packet(packet) == prefix and list(map(len, prefix['crib'])) == CUTS
        assert packet['names'] == packet['moves'] == []
        assert (packet['n'], packet['a'], len(packet['crib']), sum(map(len, packet['ciphertext']))) == (29, 27, 9, 1027)
        assert len(set(packet['sites'])) == 27 and sum(CUTS) == 960
        answer = ROOT / 'generated/wr1580/answers' / f'{tag}.json'
        assert str(answer.relative_to(ROOT)) == known[label]['planted_key']['path']
        cases[label] = dict(full=specs[0], prefix=specs[1], answer=checked(answer, known[label]['planted_key']),
                            layout=layout, sites=prefix['sites'], distinct_first_reads=len({seq[0] for seq in prefix['crib']}))

    full = read(ROOT / cases[EN]['full']['path'])
    prefix_path = ROOT / cases[EN]['prefix']['path']
    old_full, old_crop = (EXPORT / (EN + '-shuffle' + name) for name in ('.json', '.prefix.json'))
    whole_mask_pins = [retained_pin(path) for path in (old_full, old_crop)]
    old = read(old_crop)
    assert prefix_packet(read(old_full)) == old
    old_changed = sum(x != y for a, b in zip(read(prefix_path)['ciphertext'], old['ciphertext'], strict=True)
                      for x, y in zip(a, b, strict=True))
    assert old_changed > 0

    recipe = prior['suffix_shuffles'][EN]
    shuffled = make_shuffle(full, recipe['seed'])
    shuffle, crop = (WORK / 'inputs' / (EN + '-suffix-shuffle' + name) for name in ('.json', '.prefix.json'))
    write(shuffle, shuffled)
    write(crop, prefix_packet(shuffled))
    assert crop.read_bytes() == prefix_path.read_bytes()
    changes = []
    for original, changed, cut in zip(full['ciphertext'], shuffled['ciphertext'], CUTS, strict=True):
        assert original[:cut] == changed[:cut] and Counter(original[cut:]) == Counter(changed[cut:])
        changes.append(sum(x != y for x, y in zip(original, changed, strict=True)))
    assert changes == recipe['changed_by_body']
    control = dict(packet=checked(shuffle, recipe['packet']), crop=checked(crop, cases[EN]['prefix']),
                   seed=recipe['seed'], suffix_changes=changes, identical_prefix_bytes=True,
                   whole_mask_pins=whole_mask_pins, whole_mask_prefix_changes=old_changed)

    needed = [ROOT / c1.GUARDS, *(ASSETS / f'{kind}_{language}.bin' for language in ('en', 'fi') for kind in ('lm', 'S'))]
    baseline = [checked(path, archived_pins[str(path.relative_to(ROOT))]) for path in needed]
    assert sys.version == prior['versions']['python']
    assert version('numpy') == prior['versions']['numpy'] and version('python-sat') == prior['versions']['sat']
    baseline.append(checked(pysolvers.__file__, prior['versions']['native']))
    # Check the established prefix, transport, grading and C1 code lineage by exact path.
    for name in ('cf1583_worker.py', 'fm1577_encoding.py', 'ck1571_transport.py', 'w4r1482_paths.py',
                 'sc1409_sat.py', 'gp1581_grade.py', 'lg1603_worker.py', 'pf1474_select.py', 'cf1617_ending.py'):
        path = ROOT / 'scripts' / name
        baseline.append(checked(path, archived_pins[str(path.relative_to(ROOT))]))
    return checkpoint('INPUTS', status='PASS', cases=cases, control=control, cuts=CUTS,
                      baseline=baseline, archive_pins=[pin(ARCHIVE), pin(HISTORY)], versions=prior['versions'])


def correctness(inputs):
    before('TINY', required=TINY_CAP)
    run, raw = timed('tiny-physical-projections', TINY_CAP, 'sc1629_checks.py', 'tiny')
    checkpoint('TINY', **raw, child=run['tag'])
    assert run['status'] == raw['status'] == 'PASS'
    before('KNOWN', required=KNOWN_CAP)
    paths = [ROOT / inputs['cases'][case][role]['path'] for case in (FI, EN) for role in ('prefix', 'answer')]
    run, raw = timed('known-rows', KNOWN_CAP, 'sc1629_checks.py', 'known', *paths)
    checkpoint('KNOWN', **raw, child=run['tag'])
    assert run['status'] == raw['status'] and run['status'] in {'PASS', 'CLAUSE_LIMIT'}
    return raw


def freeze(inputs, known):
    before('FREEZE')
    scripts = {ROOT / 'scripts' / name for name in SCRIPTS}
    for module in tuple(sys.modules.values()):
        name = getattr(module, '__file__', None)
        if name and (path := Path(name).resolve()).is_relative_to(ROOT / 'scripts'):
            scripts.add(path)
    protocol = [pin(path) for path in sorted(scripts)]
    protocol.extend(pin(OUT / name) for name in ('PLAN.md', 'INPUTS.json', 'TINY.json', 'KNOWN.json'))
    specs = [spec for case in inputs['cases'].values() for role, spec in case.items() if role in ('answer', 'full', 'prefix')]
    control = inputs['control']
    specs += [control['packet'], control['crop'], *control['whole_mask_pins']]
    checkpoint('FREEZE', status='FROZEN', cases=inputs['cases'], control=control, clauses=known['cases'],
               pins=protocol + specs + inputs['baseline'] + inputs['archive_pins'],
               ordered=[dict(case=case, arm=arm, **CAPS[case]) for case in (FI, EN) for arm in ARMS],
               shuffle_cap=SHUFFLE_CAP, physical_coordinates='stock', seed=SEED, correct_required=1007,
               legal_read_selector='stock C1', cut_lengths=CUTS, recovery_gate_credit=0,
               clause_limit_per_formula=CLAUSE_LIMIT, supplied_plant_entries=0)


def frozen():
    manifest = read(OUT / 'FREEZE.json')
    for spec in manifest['pins']:
        checked(ROOT / spec['path'], spec)
    return manifest


def record_key(tag, role, witness, spec, sites, messages):
    path = OUT / 'CERTIFICATES.json'
    archive = read(path) if path.exists() else dict(keys={}, replays=[])
    key = {field: witness[field] for field in ('q', 'T')} | dict(sites=sites)
    key_hash = digest(key)
    archive['keys'][key_hash] = key
    archive['replays'].append(dict(run=tag, role=role, packet=spec, exact_messages=messages,
                                   key_sha256=key_hash, plaintext_sha256=digest(witness['plaintext'])))
    write(path, archive)
    return key_hash


def ending_witnesses(raw, spec, run, sites):
    packet = read(ROOT / spec['path'])
    proofs = {}
    for role in ('witness', 'certificate'):
        if (witness := raw.get(role)) is not None:
            count = physical(packet, witness)
            proofs[role] = dict(exact_messages=count, key_sha256=record_key(run, role, witness, spec, sites, count))
    assert not proofs or raw['endings_found'] > 0
    return proofs


def grade(case, witness, full):
    answer = read(ROOT / case['answer']['path'])
    sites = case['sites']
    assert (answer['layout'], answer['readers']) == (case['layout'], sites)
    marked = full | dict(kind='plant', reader_condition='family-F', known_letter_masks={'960': CUTS})
    return grade_plant(marked, answer | dict(sites=sites), witness | dict(sites=sites),
                       witness['plaintext'], 960)


def arm(manifest, label, variant, reserve):
    case = manifest['cases'][label]
    prefix_spec, full_spec = (case[k] for k in ('prefix', 'full'))
    prefix, full = (ROOT / pin['path'] for pin in (prefix_spec, full_spec))
    caps = CAPS[label]
    tag = f'{label}-{variant}'
    before(tag + '-prefix', required=sum(caps.values()) + reserve)
    expected = manifest['clauses'][label]['dimacs_lines_sha256'] if variant == 'augmented' else '-'
    run, raw = timed(tag + '-prefix', caps['prefix'], 'sc1629_prefix.py', variant, prefix, expected,
                     recovery=True, reserved_after=reserve + caps['ending'])
    if 'initial_cnf' in raw:
        assert raw['initial_assumptions'] == raw['initial_assumed_entries'] == 0
        if variant == 'augmented':
            assert raw['shortmoves'] == {k: v for k, v in manifest['clauses'][label].items()
                                         if k not in {'status', 'exact_messages', 'known_letters'}}
    row = dict(case=label, arm=variant, prefix=run['tag'], prefix_status=run['status'], prefix_keys=0,
               ending_status='NOT_DISPATCHED', ending=None, legal_endings=0, selected_reads=0, grade=None, qualifies=False)
    if run['status'] != 'SAT':
        return row
    key = raw['certificate']
    count = physical(read(prefix), key)
    assert count == 9
    key_hash = record_key(tag, 'prefix', key, prefix_spec, case['sites'], count)
    row.update(prefix_keys=1, prefix_key_sha256=key_hash, prefix_output=run['output'])
    checkpoint(tag + '-PREFIX', status='VERIFIED', exact_messages=count, key_sha256=key_hash)

    before(tag + '-ending', required=caps['ending'] + reserve)
    language = 'fi' if label == FI else 'en'
    prior = ROOT / run['output']['path']
    checked(prior, run['output'])
    ending, raw = timed(tag + '-ending', caps['ending'], 'cf1617_ending.py', full, prior, ASSETS, language,
                        recovery=True, reserved_after=reserve)
    proofs = ending_witnesses(raw, full_spec, tag, case['sites'])
    selected = 'certificate' in proofs
    assert ending['status'] != 'C1_PICK' or selected
    row.update(ending=ending['tag'], ending_status=ending['status'], legal_endings=raw.get('endings_found', 0),
               selected_reads=int(selected), selector_rule=raw.get('rule'), ending_proofs=proofs)
    if selected:
        row['grade'] = grade(case, raw['certificate'], read(full))
        row['qualifies'] = ending['status'] == 'C1_PICK' and row['grade']['passed']
    return row


def pair(manifest, label, control_reserve):
    rows = []
    for index, variant in enumerate(ARMS):
        result = arm(manifest, label, variant, control_reserve + (1 - index) * sum(CAPS[label].values()))
        rows.append(result)
        checkpoint(f'{label}-{variant}', status='QUALIFIED' if result['qualifies'] else 'NO_QUALIFYING_READ', row=result)
    stock, augmented = [read(OUT / f"RUN_{row['prefix']}.json").get('initial_cnf') for row in rows]
    if stock is not None and augmented is not None:
        expected = manifest['clauses'][label]
        assert stock['variables'] == augmented['variables']
        assert augmented['clauses'] - stock['clauses'] == expected['clauses']
        assert augmented['literals'] - stock['literals'] == sum(int(k) * v for k, v in expected['sizes'].items())
    return rows


def shuffle(manifest, row):
    before('SHUFFLE', required=SHUFFLE_CAP)
    control = manifest['control']
    shuffled = ROOT / control['packet']['path']
    crop = ROOT / control['crop']['path']
    assert crop.read_bytes() == (ROOT / manifest['cases'][EN]['prefix']['path']).read_bytes()
    assert read(crop) == prefix_packet(read(shuffled))
    prior = ROOT / row['prefix_output']['path']
    checked(prior, row['prefix_output'])
    key = read(prior)['certificate']
    sites = manifest['cases'][EN]['sites']
    assert digest({field: key[field] for field in ('q', 'T')} | dict(sites=sites)) == row['prefix_key_sha256']
    assert physical(read(crop), key) == 9
    trace = WORK / 'runs/english-shuffle-tails.jsonl'
    run, raw = timed('english-shuffle-ending', SHUFFLE_CAP, 'sc1629_shuffle.py', shuffled, prior, ASSETS, trace,
                     recovery=True)
    proofs = ending_witnesses(raw, control['packet'], 'english-shuffle', sites)
    trace_count = len(trace.read_text().splitlines()) if trace.exists() else 0
    legal = max(trace_count, raw.get('endings_found', 0), int(bool(raw.get('seed_legal'))))
    status = 'ALARM' if legal else ('CLEAN_EXHAUSTED' if run['status'] == 'UNSAT' else 'SILENT_WITHIN_BUDGET')
    checkpoint('SHUFFLE', status=status, run=run['tag'], ending_status=run['status'], legal_endings=legal,
               selected_reads=int('certificate' in proofs), proofs=proofs, prefix_output=row['prefix_output'],
               trace=pin(trace) if trace.exists() else None)


def compare():
    manifest = frozen()
    before('PILOT', required=2 * sum(CAPS[FI].values()))
    rows = pair(manifest, FI, 0)
    passed = all(row['qualifies'] for row in rows)
    checkpoint('PILOT', status='PASS' if passed else 'FAILED_REQUIREMENT', rows=rows)
    if not passed:
        checkpoint('ENGLISH', status='NOT_RUN_PILOT', reason='Both Finnish arms must qualify')
        checkpoint('SHUFFLE', status='NOT_TRIGGERED', reason='English pair not dispatched')
        return

    reserve = 2 * sum(CAPS[EN].values()) + SHUFFLE_CAP
    try:
        before('ENGLISH', required=reserve)
    except TimeoutError as error:
        checkpoint('ENGLISH', status='NOT_RUN_TIME', reason=str(error))
        checkpoint('SHUFFLE', status='NOT_TRIGGERED', reason='English pair skipped as a unit')
        return
    rows = pair(frozen(), EN, SHUFFLE_CAP)
    qualified = tuple(row['arm'] for row in rows if row['qualifies'])
    status = {(): 'UNRESOLVED', ('stock',): 'STOCK_ONLY', ('augmented',): 'AUGMENTED_ONLY',
              ARMS: 'SHARED_SUCCESS'}[qualified]
    checkpoint('ENGLISH', status=status, rows=rows)
    if status == 'AUGMENTED_ONLY':
        shuffle(manifest, rows[1])
    else:
        checkpoint('SHUFFLE', status='NOT_TRIGGERED', reason='English outcome was ' + status)


def main():
    inputs_path = OUT / 'INPUTS.json'
    known_path = OUT / 'KNOWN.json'
    inputs = read(inputs_path) if inputs_path.exists() else preflight()
    known = read(known_path) if known_path.exists() else correctness(inputs)
    if known['status'] == 'CLAUSE_LIMIT':
        checkpoint('STOP', status='CLAUSE_LIMIT', limit=CLAUSE_LIMIT, cases=known['cases'])
        return
    assert known['status'] == 'PASS' and read(OUT / 'TINY.json')['status'] == 'PASS'
    freeze(inputs, known)
    compare()
    assert elapsed() < 7200


if __name__ == '__main__':
    main()
