"""Freeze and run the quarter-known comparison on revealed practice packets."""
import argparse
import hashlib
import math

from cr1413_common import DEV_CASES, N, definitions, geometry, recipe, replay, state_trace
from cr1413_prepare import line, matched_null, selected_classes, write_native
from cr1413_run import records, score, summarized_outputs
from lb1394_common import parse_packet
from tp1417_common import (
    HARD, OLD, OUT, ROOT, WORK, awake, begin, case_inputs, checkpoint, child, elapsed, load,
    pin, runtime_input, setup, verify, write,
)

SELECTORS = ('first', 'R2', 'R0', 'guarded_R0')
CLOSE_RESERVE = 150
CHILD_MARGIN = 30
PILOT_SECONDS = 600
RUN_SECONDS = 1200


def longjob_readability():
    # This describes an archived revealed certificate. The frozen R2 grades stand.
    receipts = ROOT / 'results/gate38ready_1411_20261118/lb1394_remaining'
    archive = ROOT / 'generated/g38r1411/lb1394'
    tag = '1389_fi1'
    row = load(receipts / f'{tag}.json')
    attempt = archive / row['attempt']
    meta, = (entry for entry in records(attempt / 'native.json.certificates.jsonl')
             if entry['old4'] >= -2.46)
    witness, = (entry['witness'] for entry in records(attempt / 'native.json.texts.jsonl')
                if entry['rank'] == meta['rank'])
    packet = parse_packet(archive / f'generated/lb1394/inputs/{tag}.txt')
    recovered = replay(witness, packet, [])
    planted = replay(load(archive / f'generated/lb1394/answers/{tag}.json'), packet, [])
    assert hashlib.sha256(recovered).hexdigest() == meta['text_sha256']
    return dict(case=tag, rank=meta['rank'], seconds=meta['seconds'], old4=meta['old4'],
                correct=sum(x == y for x, y in zip(recovered, planted, strict=True)),
                messages_reencrypted=9, text_sha256=meta['text_sha256'],
                frozen_r2_grades=pin(receipts / f'{tag}.json'))


def freeze():
    begin('FREEZE_BEGIN')
    old = load(OLD / 'PROTOCOL.json')
    original_seal = load(OLD / 'INPUTS.json')
    groups_pin = verify(original_seal['ties'])
    fast = load(ROOT / 'results/nodecost2_1393_20261117/BUILD_fast.json')
    provenance = load(OLD / 'STAGE0.json')
    source_pins = [verify(item) for item in [old['writer'], *old['code'], old['scores']['worst_message_guard'],
                   old['geometry'], *provenance['assets'], *provenance['generator_pins'],
                   fast['patch'], *fast['headers']]]
    b0, b1 = load(OUT / 'B0.json'), load(OUT / 'B1.json')
    assert b0['status'] == b1['status'] == 'PASS'
    executables = {arm: verify(row['build']['binary']) for arm, row in [('baseline', b0), ('early', b1)]}
    quarter = WORK / 'quarter'
    quarter.mkdir(exist_ok=True)
    plan = {}
    for label, tag, mode, seconds in [
        ('pilot_base', 'en0', 'baseline', PILOT_SECONDS), ('pilot_early', 'en0', 'early', PILOT_SECONDS),
        *((tag, tag, 'early', RUN_SECONDS) for tag in DEV_CASES),
        *((tag+'_untied', tag, 'untied', RUN_SECONDS) for tag in DEV_CASES),
        ('null', 'null', 'early', RUN_SECONDS),
    ]:
        tied = mode != 'untied'
        arm, answer, ties = case_inputs(tag, '1_4', tied)
        source = ROOT / verify(arm['native'])['path']
        packet = load(ROOT / verify(arm['packet'])['path'])
        runtime = quarter / f'{label}.txt'
        runtime_input(source, runtime, seconds)
        observer = None
        if label.startswith('pilot_'):
            truth = load(ROOT / verify(answer)['path'])
            assert len(replay(truth, packet, load(ROOT / groups_pin['path'])['nonsingleton_classes'])) == 1027
            reps = write_native(quarter / 'observer_template.txt', packet, seconds)
            assert (quarter / 'observer_template.txt').read_bytes() == runtime.read_bytes()
            traces = state_trace(truth['plaintext'], truth)
            rows = [[(v+1) % N for v in row] for row in truth['T']]
            rows += [traces[b][t] for b, t in reps]
            path = quarter / 'observe_en0.txt'
            path.write_text('\n'.join(map(line, rows)) + '\n')
            observer = pin(path)
        plan[label] = dict(case=tag, mode=mode, seconds=seconds, observer=observer,
                           packet=arm['packet'], input=pin(runtime), original_input=arm['native'],
                           known_positions=arm['known_positions'], known_classes=arm['known_classes'],
                           ties=pin(ties), answer=answer)
    g = geometry()  # Pinned step 1279 coordinate contract, shared with step 1413.
    _, ties, protected = selected_classes(g, recipe())
    assert ties == load(ROOT / groups_pin['path'])['nonsingleton_classes']
    plant, null = [load(ROOT / plan[tag]['packet']['path']) for tag in ('en0', 'null')]
    shuffled, shuffle = matched_null(plant['ciphertext'], plant['crib'], protected, old['null_seeds']['1_4'])
    assert shuffled == null['ciphertext'] and plant['crib'] == null['crib']
    assert shuffle == original_seal['nulls']['1_4']['shuffle']
    assert plan['pilot_base']['input']['sha256'] == plan['pilot_early']['input']['sha256']
    checkout = [pin(p) for p in sorted((ROOT / 'scripts').glob('tp1417_*'))]
    code = checkout + [pin(ROOT / f'scripts/{name}.py') for name in ('mc1383_run', 'lb1394_common')]
    checkpoint('A_READABILITY', status='DIAGNOSTIC', **longjob_readability())
    checkpoint('PROTOCOL', boundary=True, status='FROZEN',
               model='29 cards, L1249, 27 letters, supplied readers, unknown names; synthetic S3 copies',
               branch_policy='Keep 1413 branching, scoring and beam. Early filtering uses inverse-site unions and fixed-point class intersections alongside the late tie checks.',
               pilot_advance='Propagated arm emits a legal certificate within 600 s or expands a planted-compatible branch at least four depths deeper than the unchanged tied arm.',
               success='Report each selector separately. Any one frozen selector with at least 1007/1027 and all-nine re-encryption on at least 2 of 4 plants is a success. At least 3 of 4 under the same selector and a clean null is strong.',
               null_clean='Zero distinct certificates above the frozen readability floor and R0, guarded R0 and R2 all abstain. For the first-certificate rule also require zero null certificates.',
               main_order=list(DEV_CASES), controls='Up to two returning cases in main order; same quarter crib with empty ties.',
               drop_order=['untied controls', 'fi1', 'en1'], reserve_seconds=CLOSE_RESERVE,
               null_order='Last. Budget is reserved before the first main run.',
               selectors=list(SELECTORS), scores=old['scores'], case_plan=plan, null_shuffle=shuffle,
               groups=groups_pin, executions=executables, checks=[pin(OUT / 'B0.json'), pin(OUT / 'B1.json')],
               protocol_1413=pin(OLD / 'PROTOCOL.json'), inputs_1413=pin(OLD / 'INPUTS.json'),
               sources=source_pins, code=code)


def one(protocol, label):
    arm = protocol['case_plan'][label]
    seconds = arm['seconds']
    # Empty ties preserve the original branch prefix and the early build retains rank 1.
    exe = ROOT / verify(protocol['executions']['baseline' if arm['mode'] == 'baseline' else 'early'])['path']
    packet = load(ROOT / verify(arm['packet'])['path'])
    directory = WORK / 'runs' / label
    directory.mkdir(parents=True, exist_ok=False)
    runtime = ROOT / verify(arm['input'])['path']
    ties = ROOT / verify(arm['ties'])['path']
    groups = [] if arm['mode'] == 'untied' else load(ROOT / protocol['groups']['path'])['nonsingleton_classes']
    output = directory / 'native.json'
    command = [exe, runtime, output, '--ties', ties]
    if arm['observer']:
        command += ['--observe', ROOT / verify(arm['observer'])['path']]
    begin(f'BEGIN_{label}', seconds+CLOSE_RESERVE+CHILD_MARGIN)
    start = awake()
    child(command, directory / 'solver.log', seconds+20)
    duration = awake()-start
    native = load(output)
    sealed = summarized_outputs(directory, packet, groups, protocol, seconds)
    candidates = [row for row in records(output.with_suffix('.json.certificates.jsonl')) if row['seconds'] <= seconds]
    returns = dict(sealed['returns'])
    returns.update(first=None, R0=None)
    if candidates:
        first = directory / 'native.json.first.json'
        if not first.exists():
            saved, = (row for row in records(output.with_suffix('.json.texts.jsonl')) if row['rank'] == 1)
            write(first, saved['witness'])
        witness = load(first)
        actual = replay(witness, packet, groups)
        assert hashlib.sha256(actual).hexdigest() == candidates[0]['text_sha256']
        assert math.isclose(score(packet, witness, 4)[0], candidates[0]['old4'], abs_tol=1e-12)
        returns['first'] = dict(candidates[0], artifact=pin(first), exact_nine=True)
        if sealed['r0_before_guard']:
            winner = max(candidates, key=lambda row: (row['S'], -row['rank']))
            saved, = (row for row in records(output.with_suffix('.json.texts.jsonl')) if row['rank'] == winner['rank'])
            witness_file = directory / 'R0_selected.json'
            write(witness_file, saved['witness'])
            assert hashlib.sha256(replay(saved['witness'], packet, groups)).hexdigest() == winner['text_sha256']
            returns['R0'] = dict(winner, artifact=pin(witness_file), exact_nine=True)
    artifact_pins = {item['path']: item for item in sealed['artifacts']}
    for rule in ('first', 'R0'):
        if returns[rule]:
            item = returns[rule]['artifact']
            artifact_pins[item['path']] = item
    sealed.update(returns=returns, artifacts=list(artifact_pins.values()))
    seal_path = directory / 'SEALED.json'
    write(seal_path, sealed)
    grades = dict.fromkeys(SELECTORS)
    if arm['answer']:
        target = replay(load(ROOT / verify(arm['answer'])['path']), packet, groups)
        for rule, response in returns.items():
            if response:
                witness = load(ROOT / verify(response['artifact'])['path'])
                actual = replay(witness, packet, groups)
                correct = sum(x == y for x, y in zip(actual, target, strict=True))
                grades[rule] = dict(correct=correct, equivalent=True, pass98=correct >= 1007)
    observer = load(output.with_suffix('.json.practice.json')) if arm['observer'] else None
    tie_stats = output.with_suffix('.json.ties.json')
    return checkpoint(f'RUN_{label}', case=arm['case'], mode=arm['mode'], budget=seconds,
                      supervisor_seconds=duration, statistics={key: native[key] for key in (
                          'nodes', 'failures', 'propagated_children', 'propagator_operations', 'enqueued')},
                      early=load(tie_stats) if tie_stats.exists() else None,
                      planted_depth=None if observer is None else len(observer['first_by_depth'])-1,
                      observation=observer, grades=grades, output_seal=pin(seal_path),
                      **{key: val for key, val in sealed.items() if key != 'artifacts'})


def pilot(protocol):
    begin('B2_BEGIN', 2*(PILOT_SECONDS+CHILD_MARGIN)+CLOSE_RESERVE)
    baseline, early = [one(protocol, label) for label in ('pilot_base', 'pilot_early')]
    improvement = early['planted_depth']-baseline['planted_depth']
    advance = early['certificates_in_budget'] > 0 or improvement >= 4
    checkpoint('B2', boundary=True, status='ADVANCE' if advance else 'STOP',
               base_depth=baseline['planted_depth'], early_depth=early['planted_depth'],
               additional_depth=improvement, early_certificates=early['certificates_in_budget'],
               receipts=[pin(OUT / f'RUN_pilot_{arm}.json') for arm in ('base', 'early')])


def main_panel(protocol):
    begin('B3_BEGIN')
    if load(OUT / 'B2.json')['status'] != 'ADVANCE':
        checkpoint('B3', boundary=True, status='PILOT_STOP', plants=[], controls=[], null=None)
        return
    duration = RUN_SECONDS+CHILD_MARGIN
    quota = max(0, int((HARD-elapsed()-CLOSE_RESERVE)/duration)-1)
    allowed = list(DEV_CASES)
    for tag in ('fi1', 'en1'):
        if len(allowed) > quota:
            allowed.remove(tag)
    allowed = allowed[:quota]
    plants = [one(protocol, tag) for tag in allowed]
    controls = []
    for row in plants:
        if row['certificates_in_budget'] and len(controls) < 2 and elapsed()+2*duration+CLOSE_RESERVE < HARD:
            controls.append(one(protocol, row['case']+'_untied'))
    null = one(protocol, 'null') if elapsed()+duration+CLOSE_RESERVE < HARD else None
    if null is None and (any(row['certificates_in_budget'] for row in plants+controls) or
                         load(OUT / 'B2.json')['early_certificates']):
        raise TimeoutError('The awake limit blocked the required null')
    clean = {rule: bool(null and null['readable'] == 0 and
                        all(null['returns'][x] is None for x in ('R0', 'R2', 'guarded_R0')) and
                        (rule != 'first' or null['certificates_in_budget'] == 0)) for rule in SELECTORS}
    counts = {rule: sum(bool(row['grades'][rule] and row['grades'][rule]['pass98']) for row in plants)
              for rule in SELECTORS}
    strong = [rule for rule in SELECTORS if counts[rule] >= 3 and clean[rule]]
    checkpoint('B3', boundary=True, status=('STRONG' if strong else 'SUCCESS' if max(counts.values()) >= 2 else 'NEGATIVE'),
               plants=[pin(OUT / f'RUN_{row["case"]}.json') for row in plants],
               controls=[pin(OUT / f'RUN_{row["case"]}_untied.json') for row in controls],
               null=pin(OUT / 'RUN_null.json') if null else None, counts=counts, strong=strong,
               null_clean=clean, dropped=[tag for tag in DEV_CASES if tag not in allowed])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('freeze', 'pilot', 'main'))
    args = parser.parse_args()
    setup()
    if args.stage == 'freeze':
        freeze()
    else:
        protocol = load(OUT / 'PROTOCOL.json')
        for item in [protocol['groups'], *protocol['checks'], *protocol['sources'], *protocol['code']]:
            verify(item)
        {'pilot': pilot, 'main': main_panel}[args.stage](protocol)


if __name__ == '__main__':
    main()
