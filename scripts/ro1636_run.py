"""Verify, freeze and compare same-card returns on opened puzzle practices."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from cf1583_worker import prefix_packet
from cf1617_toys import encode
from fm1577_common import read, replay, write
from gp1581_grade import grade_plant
from hr1604_runtime import checked
from sc1409_sat import SEED
from ro1636_returns import CLAUSE_BUDGET, FRACTION, GAPS
from ro1636_runtime import (OUT, RECOVERY_LIMIT, ROOT, WORK, before, checkpoint, elapsed, pin,
                            recovery_dispatched, timed)


PINS = ROOT / 'results/shortmoves960_1629_20261122/INPUTS.json'
ASSETS = ROOT / 'generated/hr1604/assets'
CUTS = [92, 95, 110, 94, 127, 115, 110, 111, 106]
FI, EN = '1580-fi1-960', '1580-en0-960'
CAPS = {FI: dict(prefix=240, ending=30), EN: dict(prefix=540, ending=45)}
ARMS = ('stock', 'returns')
PLAN_CAP, TINY_CAP, KNOWN_CAP, SHUFFLE_CAP = 150, 90, 180, 45
SCRIPTS = ('ro1636_returns.py', 'ro1636_prefix.py', 'ro1636_checks.py', 'ro1636_run.py',
           'ro1636_runtime.py', 'ro1636_close.py', 'sc1629_shuffle.py', 'cf1617_ending.py', 'wr1580_toys.py')


def digest(value):
    return sha256(json.dumps(value, separators=(',', ':')).encode()).hexdigest()


def physical(packet, witness):
    q, rows, text = (witness[field] for field in ('q', 'T', 'plaintext'))
    assert encode(q, rows, packet['sites'], text) == packet['ciphertext']
    return replay(packet, witness, 'W4')


def preflight():
    before('INPUTS')
    prior = read(PINS)
    assert prior['status'] == 'PASS' and prior['cuts'] == CUTS and sum(CUTS) == 960
    cases = prior['cases']
    assert set(cases) == {FI, EN}
    for case in cases.values():
        for role in ('full', 'prefix', 'answer'):
            spec = case[role]
            assert checked(ROOT / spec['path'], spec) == spec
        packet, crop = (read(ROOT / case[role]['path']) for role in ('full', 'prefix'))
        assert prefix_packet(packet) == crop and list(map(len, crop['crib'])) == CUTS
        assert packet['names'] == packet['moves'] == []
        assert (packet['n'], packet['a'], len(packet['crib']), sum(map(len, packet['ciphertext']))) == (29, 27, 9, 1027)
        assert len(set(packet['sites'])) == 27 and packet['sites'] == case['sites']

    control = {k: prior['control'][k] for k in ('packet', 'crop', 'seed', 'suffix_changes', 'identical_prefix_bytes')}
    for role in ('packet', 'crop'):
        spec = control[role]
        assert checked(ROOT / spec['path'], spec) == spec
    en, crop = (ROOT / cases[EN][role]['path'] for role in ('full', 'prefix'))
    shuffled, shuffled_crop = (ROOT / control[role]['path'] for role in ('packet', 'crop'))
    assert crop.read_bytes() == shuffled_crop.read_bytes()
    assert prefix_packet(read(shuffled)) == read(shuffled_crop)
    assert read(shuffled)['crib'] == read(en)['crib']
    changes = []
    for original, changed, cut in zip(read(en)['ciphertext'], read(shuffled)['ciphertext'], CUTS, strict=True):
        assert original[:cut] == changed[:cut] and Counter(original[cut:]) == Counter(changed[cut:])
        changes.append(sum(x != y for x, y in zip(original, changed, strict=True)))
    assert changes == control['suffix_changes'] and sum(changes) == 54
    for spec in prior['baseline'] + prior['archive_pins']:
        assert checked(ROOT / spec['path'], spec) == spec
    checkpoint('INPUTS', status='PASS', cases=cases, control=control, cuts=CUTS,
               baseline=prior['baseline'], archive_pins=[pin(PINS), *prior['archive_pins']],
               versions=prior['versions'])
    return read(OUT / 'INPUTS.json')


def selection(inputs):
    before('SELECTION', required=PLAN_CAP)
    paths = [ROOT / inputs['cases'][case]['prefix']['path'] for case in (FI, EN)]
    run, raw = timed('return-selection', PLAN_CAP, 'ro1636_checks.py', 'plan', *paths)
    assert run['status'] == raw.get('status') == 'PASS', run['tag']
    useful = raw['cases'][EN]['selected_relations'] > 0
    checkpoint('SELECTION', **(raw | dict(status='USEFUL' if useful else 'NO_EN_RETURN')), child=run['tag'])
    return read(OUT / 'SELECTION.json')


def correctness(inputs, selected):
    tiny = OUT / 'TINY.json'
    if not tiny.exists():
        before('TINY', required=TINY_CAP)
        run, raw = timed('tiny-physical-projections', TINY_CAP, 'ro1636_checks.py', 'tiny')
        checkpoint('TINY', **raw, child=run['tag'])
    assert read(tiny)['status'] == 'PASS'
    before('KNOWN', required=KNOWN_CAP)
    paths = [ROOT / inputs['cases'][case][role]['path'] for case in (FI, EN)
             for role in ('prefix', 'full', 'answer')]
    run, raw = timed('known-key-replay', KNOWN_CAP, 'ro1636_checks.py', 'known', *paths)
    checkpoint('KNOWN', **raw, child=run['tag'])
    assert run['status'] == raw.get('status') == 'PASS', run['tag']
    for case, counts in selected['cases'].items():
        assert {k: raw['cases'][case][k] for k in counts} == counts


def freeze(inputs, selected):
    before('FREEZE')
    # Load the actual worker dependencies before taking source pins.
    __import__('ro1636_checks')
    __import__('ro1636_prefix')
    __import__('sc1629_shuffle')

    scripts = {ROOT / 'scripts' / name for name in SCRIPTS}
    for module in tuple(sys.modules.values()):
        name = getattr(module, '__file__', None)
        if name and (path := Path(name).resolve()).is_relative_to(ROOT / 'scripts'):
            scripts.add(path)
    protocol = [pin(path) for path in sorted(scripts)]
    protocol.extend(pin(OUT / name) for name in ('PLAN.md', 'INPUTS.json', 'SELECTION.json', 'TINY.json', 'KNOWN.json'))
    specs = [case[role] for case in inputs['cases'].values() for role in ('full', 'prefix')]
    control = inputs['control']
    specs += [control['packet'], control['crop']]
    checkpoint('FREEZE', status='FROZEN', cases=inputs['cases'], control=control,
               clauses={case: {k: v for k, v in counts.items() if k != 'selection'}
                        for case, counts in selected['cases'].items()},
               pins=protocol + specs + inputs['baseline'] + inputs['archive_pins'],
               ordered=[dict(case=case, arm=arm, **CAPS[case]) for case in (FI, EN) for arm in ARMS],
               shuffle_cap=SHUFFLE_CAP, physical_coordinates='stock', seed=SEED, correct_required=1007,
               legal_read_selector='stock C1', cut_lengths=CUTS, recovery_gate_credit=0,
               clause_limit_fraction=f'1/{FRACTION}', selection_clause_ceiling=CLAUSE_BUDGET, gaps=list(GAPS),
               control_for_each_qualifying_arm=True, recovery_dispatch_limit_seconds=RECOVERY_LIMIT,
               supplied_plant_entries=0)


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
    spec = case['answer']
    path = ROOT / spec['path']
    checked(path, spec)
    answer = read(path)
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
    expected = manifest['clauses'][label]['dimacs_lines_sha256'] if variant == 'returns' else '-'
    run, raw = timed(tag + '-prefix', caps['prefix'], 'ro1636_prefix.py', variant, prefix, expected,
                     recovery=True, reserved_after=reserve + caps['ending'])
    assert 'initial_cnf' in raw, (run['tag'], 'missing constructed formula')
    assert raw['initial_assumptions'] == raw['initial_assumed_entries'] == 0
    if variant == 'returns':
        assert raw['return_only'] == manifest['clauses'][label]
    else:
        assert raw['initial_cnf'] == manifest['clauses'][label]['stock']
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
        assert {k: augmented[k] - stock[k] for k in stock} == expected['added']
        assert expected['added']['clauses'] <= stock['clauses'] // FRACTION
    return rows


def shuffle(manifest, row, reserve):
    tag = f"{EN}-{row['arm']}-shuffle"
    before(tag, required=SHUFFLE_CAP + reserve)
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
    trace = WORK / f'runs/{tag}-tails.jsonl'
    run, raw = timed(tag, SHUFFLE_CAP, 'sc1629_shuffle.py', shuffled, prior, ASSETS, trace,
                     recovery=True, reserved_after=reserve)
    proofs = ending_witnesses(raw, control['packet'], tag, sites)
    trace_count = len(trace.read_text().splitlines()) if trace.exists() else 0
    legal = max(trace_count, raw.get('endings_found', 0), int(bool(raw.get('seed_legal'))))
    status = 'ALARM' if legal else ('CLEAN_EXHAUSTED' if run['status'] == 'UNSAT' else 'UNRESOLVED')
    result = dict(arm=row['arm'], status=status, run=run['tag'], ending_status=run['status'],
                  legal_endings=legal, selected_reads=int('certificate' in proofs), proofs=proofs,
                  prefix_key_sha256=row['prefix_key_sha256'], prefix_output=row['prefix_output'],
                  identical_crop_exact_messages=9, trace=pin(trace) if trace.exists() else None)
    checkpoint(tag, **result)
    return result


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

    controls_budget = len(ARMS) * SHUFFLE_CAP
    reserve = len(ARMS) * sum(CAPS[EN].values()) + controls_budget
    try:
        before('ENGLISH', required=reserve)
        if recovery_dispatched() + reserve > RECOVERY_LIMIT:
            raise TimeoutError('Both English arms and potential controls exceed the dispatch budget')
    except TimeoutError as error:
        checkpoint('ENGLISH', status='NOT_RUN_TIME', reason=str(error))
        checkpoint('SHUFFLE', status='NOT_TRIGGERED', reason='English pair stayed closed')
        return
    rows = pair(frozen(), EN, controls_budget)
    qualified = [row for row in rows if row['qualifies']]
    checkpoint('ENGLISH_ARMS', status='GRADED', rows=rows)
    before('SHUFFLE', required=len(qualified) * SHUFFLE_CAP)
    controls = [shuffle(manifest, row, (len(qualified) - index - 1) * SHUFFLE_CAP)
                for index, row in enumerate(qualified)]
    silent_arms = [item['arm'] for item in controls if item['status'] == 'CLEAN_EXHAUSTED']
    checkpoint('SHUFFLE', status='COMPLETE' if controls else 'NOT_TRIGGERED',
               controls=controls, completed_silent_arms=silent_arms)
    status = ('ADDITIONAL_ENGLISH_READ' if silent_arms else
              'UNRESOLVED_CONTROL' if qualified else 'UNRESOLVED')
    checkpoint('ENGLISH', status=status, rows=rows, qualifying_arms=[row['arm'] for row in qualified],
               completed_silent_arms=silent_arms, additional_opened_cases=int(bool(silent_arms)))


def main():
    action = sys.argv[1]
    if action == 'plan':
        inputs = OUT / 'INPUTS.json'
        selection(read(inputs) if inputs.exists() else preflight())
    elif action == 'check':
        inputs, selected = (read(OUT / name) for name in ('INPUTS.json', 'SELECTION.json'))
        assert selected['status'] == 'USEFUL'
        correctness(inputs, selected)
        freeze(inputs, selected)
    else:
        assert action == 'compare'
        compare()
    assert elapsed() < 7200


if __name__ == '__main__':
    main()
