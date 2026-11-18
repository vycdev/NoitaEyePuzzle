"""Run the frozen COPYRUNG ladder, serially, and verify selected witnesses."""
import argparse
import collections
import hashlib
import math
import subprocess

from cr1413_common import (
    DEV_CASES, HARD, OUT, ROOT, WORK, asset, awake, begin, checkpoint, definitions,
    elapsed, load, pin, replay, setup, verify, write,
)
from lb1394_common import select_r2

RUNG_ORDER = ('1_4', '3_8', '7_16')
DECISIONS = ('guarded_R0', 'R2')
CLOSE_RESERVE = 120
NATIVE_TERMINALS = {'ALL', 'CAPPED', 'UNSAT', 'BEAM_EXHAUSTED'}


def records(path):
    import json
    if path.is_file():
        with path.open() as reader:
            for line in reader:
                yield json.loads(line)


def score(packet, witness, order):
    import numpy as np
    language = packet['language']
    stem = 'lm' if order == 4 else 'S'
    table = np.memmap(asset(f'{stem}_{language}.bin'), mode='r', dtype='<f8')
    by_body = []
    total, count = 0.0, 0
    for body, known in zip(witness['plaintext'], packet['crib'], strict=True):
        code, values = 0, []
        for t, (x, crib) in enumerate(zip(body, known, strict=True)):
            code = (code*27+x) % 27**order
            if crib < 0:
                offset = sum(27**i for i in range(1, min(order, t+1)))
                value = float(table[offset+code])
                total += value
                count += 1
                values.append(value)
        if values:
            by_body.append(sum(values)/len(values))
    return total/max(1, count), min(by_body, default=0.0)


def selectors(protocol, packet, candidates):
    import numpy as np
    if not candidates:
        return dict.fromkeys(DECISIONS), None, None
    texts = np.array([list(flat) for _, flat, _ in candidates], dtype=np.uint8)
    meta = [row for row, _, _ in candidates]
    five = np.array([row['S'] for row in meta])
    four = np.array([row['old4'] for row in meta])
    ns = {'FLOOR': protocol['scores']['floor'], 'MARGIN': protocol['scores']['r0_margin']}
    definitions(ROOT / 'scripts/mc1383_run.py', {'applyrule'}, ns)
    chosen_r0 = ns['applyrule']('R0', texts, five, four)
    unguarded_r0 = chosen_r0 is not None
    guard_score = None
    if unguarded_r0:
        threshold_pin = protocol['scores']['worst_message_guard']
        thresholds = load(ROOT / threshold_pin['path'])['cutoffs']['worst_message']
        _, guard_score = score(packet, candidates[chosen_r0][2], 4)
        if guard_score < thresholds[packet['language']]:
            chosen_r0 = None
    r2 = select_r2([(row, text) for row, text, _ in candidates])
    matrix_r2 = ns['applyrule']('R2', texts, five, four)
    assert (None if matrix_r2 is None else meta[matrix_r2]) == r2
    return dict(guarded_R0=None if chosen_r0 is None else meta[chosen_r0], R2=r2), guard_score, unguarded_r0


def summarized_outputs(directory, packet, groups, protocol, cap):
    report = directory / 'native.json'
    native = load(report)
    assert native['status'] in NATIVE_TERMINALS, native['status']
    path = report.with_suffix('.json.certificates.jsonl')
    all_meta = list(records(path))
    assert len(all_meta) == native['distinct_texts']
    assert [row['rank'] for row in all_meta] == list(range(1, len(all_meta)+1))
    assert [row['seconds'] for row in all_meta] == sorted(row['seconds'] for row in all_meta)
    eligible = [row for row in all_meta if row['seconds'] <= cap]
    top = sorted(eligible, key=lambda row: (-row['S'], row['rank']))[:protocol['scores']['r2_k']]
    retained = {row['rank']: row for row in records(report.with_suffix('.json.texts.jsonl'))}
    candidates = []
    for row in top:
        entry = retained[row['rank']]
        witness = entry['witness']
        text = replay(witness, packet, groups)
        assert hashlib.sha256(text).hexdigest() == row['text_sha256']
        assert entry['seconds'] == row['seconds']
        assert witness['S_unknown_mean'] == row['S']
        assert math.isclose(score(packet, witness, 4)[0], row['old4'], abs_tol=1e-12)
        assert math.isclose(score(packet, witness, 5)[0], row['S'], abs_tol=1e-12)
        candidates.append((row, text, witness))
    choices, guard_score, unguarded = selectors(protocol, packet, candidates)
    rets = {}
    for rule, candidate in choices.items():
        if candidate is None:
            rets[rule] = None
            continue
        selected = directory / f'{rule}_selected.json'
        write(selected, retained[candidate['rank']]['witness'])
        rets[rule] = dict(candidate, artifact=pin(selected), exact_nine=True)
    fields = ('status', 'elapsed_seconds', 'expanded', 'maximum_depth', 'root_fixed', 'root_consistent',
              'beam_pruned', 'frontier_cap', 'invalid_suffixes', 'first_certificate_seconds',
              'certified_completions', 'distinct_texts')
    sealed = dict(native={k: native[k] for k in fields}, certificates_in_budget=len(eligible),
                  readable=sum(row['old4'] >= protocol['scores']['floor'] for row in eligible),
                  max_old4=max((row['old4'] for row in eligible), default=None),
                  returns=rets, r0_before_guard=unguarded, worst_message=guard_score,
                  artifacts=[pin(p) for p in sorted(directory.iterdir()) if p.is_file()],
                  top_replayed=len(candidates))
    write(directory / 'SEALED.json', sealed)
    return sealed


def compare_answer(sealed, answer, packet, groups):
    if answer is None:
        return {'null_clean': not sealed['readable'] and
                all(result is None for result in sealed['returns'].values())}
    truth = load(ROOT / verify(answer)['path'])
    target = replay(truth, packet, groups)
    results = {}
    for rule, selected in sealed['returns'].items():
        if selected is None:
            results[rule] = None
            continue
        witness = load(ROOT / verify(selected['artifact'])['path'])
        actual = replay(witness, packet, groups)
        correct = sum(x == y for x, y in zip(actual, target, strict=True))
        results[rule] = dict(correct=correct, exact_equivalence=True, pass98=correct >= 1007)
    return {'accuracy': results}


def one(seal, protocol, tag, fraction, tied):
    cap = protocol['pilot']['seconds'] if tag != 'null' and fraction == '7_16' else 900
    label = f'{tag}_{fraction}_{"ties" if tied else "base"}'
    directory = WORK / 'runs' / label
    receipt = OUT / f'RUN_{label}.json'
    if receipt.is_file():
        finished = load(receipt)
        verify(finished['output_seal'])
        return finished
    begin(f'BEGIN_{label}', cap+CLOSE_RESERVE+10)
    directory.mkdir(parents=True, exist_ok=False)
    if tag == 'null':
        arm, answer = seal['nulls'][fraction], None
    else:
        case = seal['cases'][tag]
        arm = case['arms'][f'{fraction}_{"ties" if tied else "base"}']
        answer = case['answer']
    packet = load(ROOT / verify(arm['packet'])['path'])
    binary = ROOT / verify(protocol['native_build']['binary'])['path']
    native = ROOT / verify(arm['native'])['path']
    group_pin = seal['native_ties' if tied else 'empty_ties']
    copies = ROOT / verify(group_pin)['path']
    groups = load(OUT / 'TIES.json')['nonsingleton_classes'] if tied else []
    report = directory / 'native.json'
    command = [binary, native, report, '--ties', copies]
    observer = arm.get('observer')
    if observer:
        command += ['--observe', ROOT / verify(observer)['path']]
    start = awake()
    with (directory / 'solver.log').open('wb') as log:
        subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=cap+15)
    duration = awake()-start
    sealed = summarized_outputs(directory, packet, groups, protocol, cap)
    accuracy = compare_answer(sealed, answer, packet, groups)
    observed = load(report.with_suffix('.json.practice.json')) if observer else None
    return checkpoint(f'RUN_{label}', case=tag, fraction=fraction, ties=tied, budget=cap,
                      seconds=duration, known_positions=arm['known_positions'],
                      known_classes=arm['known_classes'], observed=observed,
                      output_seal=pin(directory / 'SEALED.json'),
                      **{k: v for k, v in sealed.items() if k != 'artifacts'}, **accuracy)


def passes(row, rule):
    grade = row['accuracy'][rule]
    return grade is not None and grade['pass98']


def pilot(seal, protocol):
    begin('STAGE2_BEGIN', required=1200+CLOSE_RESERVE+40)
    rows = [one(seal, protocol, 'en0', '7_16', tied) for tied in (False, True)]
    baseline, tied = [row['observed']['first_by_depth'] for row in rows]
    base_depth, tie_depth = len(baseline)-1, len(tied)-1
    earlier = base_depth > 0 and tie_depth >= base_depth and baseline[-1]-tied[base_depth] >= 1
    powered = passes(rows[1], 'R2') or tie_depth > base_depth or earlier
    checkpoint('STAGE2', status='ADVANCE' if powered else 'STOP', base_depth=base_depth,
               tie_depth=tie_depth, seconds_at_base_depth=[baseline[-1], tied[base_depth]
               if tie_depth >= base_depth else None], tie_reached_sooner=earlier,
               tie_r2_pass=passes(rows[1], 'R2'), runs=[row['output_seal'] for row in rows])
    return powered, rows


def count_ladder(rows):
    counts = {}
    for fraction in ('3_8', '1_4'):
        counts[fraction] = {}
        for tied in (True, False):
            group = [row for row in rows if row['fraction'] == fraction and row['ties'] == tied]
            counts[fraction]['ties' if tied else 'base'] = dict(
                tested=len(group), rules={rule: dict(returns=sum(row['returns'][rule] is not None for row in group),
                                                    pass98=sum(passes(row, rule) for row in group))
                                          for rule in DECISIONS})
    return counts


def main_ladder(seal, protocol, pilot_rows):
    begin('STAGE3_BEGIN')
    rows = []
    missing = []
    main = [(tag, '3_8', True) for tag in DEV_CASES]
    main += [(tag, '3_8', False) for tag in DEV_CASES[:2]]
    main += [(tag, '1_4', True) for tag in DEV_CASES[:2]]
    main += [(tag, '3_8', False) for tag in DEV_CASES[2:]]
    main += [(tag, '1_4', True) for tag in DEV_CASES[2:]]

    def reserve():
        # Once any case returns the preserved null gets its full cap.
        return 900+CLOSE_RESERVE+30 if any_return(rows+pilot_rows) else CLOSE_RESERVE+30

    def ladder(cases, pre_reserved_null):
        for tag, fraction, tied in cases:
            if elapsed()+900+reserve()+(900 if pre_reserved_null and not any_return(rows+pilot_rows) else 0) > HARD:
                missing.append(dict(case=tag, fraction=fraction, ties=tied, blocker='awake cap'))
            else:
                rows.append(one(seal, protocol, tag, fraction, tied))

    ladder(main, True)
    quarters = [row for row in rows if row['fraction'] == '1_4' and row['ties']]
    quarter_contender = any(sum(passes(row, rule) for row in quarters) >= 2 for rule in DECISIONS)
    if quarter_contender:
        ladder([(tag, '1_4', False) for tag in DEV_CASES], True)
    returned = any_return(rows+pilot_rows)
    null = one(seal, protocol, 'null', returned, True) if returned else None
    counts = count_ladder(rows)
    winners = []
    for fraction in ('1_4', '3_8'):
        value = counts[fraction]
        for rule in DECISIONS:
            tie_pass = value['ties']['rules'][rule]['pass98']
            base_pass = value['base']['rules'][rule]['pass98']
            max_base_pass = base_pass+4-value['base']['tested']
            if tie_pass >= 2 and max_base_pass <= 1 and null and null['null_clean']:
                winners.append(dict(fraction=fraction, rule=rule))
    checkpoint('STAGE3', status='WIN' if winners else ('INCOMPLETE' if missing else 'NEGATIVE'),
               counts=counts, winners=winners, null_rung=returned,
               null=None if null is None else null['output_seal'], dropped=missing,
               quarter_base_triggered=quarter_contender, run_count=len(rows))


def any_return(rows):
    fractions = {row['fraction'] for row in rows if any(row['returns'].values())}
    return next((rung for rung in RUNG_ORDER if rung in fractions), None)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=('pilot', 'main'))
    args = parser.parse_args()
    setup()
    verify(load(OUT / 'STAGE1.json')['inputs'])
    seal = load(OUT / 'INPUTS.json')
    verify(seal['protocol'])
    protocol = load(OUT / 'PROTOCOL.json')
    for spec in [protocol['writer'], *protocol['code'], protocol['scores']['worst_message_guard']]:
        verify(spec)
    if args.stage == 'pilot':
        pilot(seal, protocol)
    else:
        stage2 = load(OUT / 'STAGE2.json')
        if stage2['status'] == 'ADVANCE':
            rows = [load(OUT / f'RUN_en0_7_16_{arm}.json') for arm in ('base', 'ties')]
            main_ladder(seal, protocol, rows)
        else:
            checkpoint('STAGE3_BEGIN')
            checkpoint('STAGE3', status='PILOT_STOP', run_count=0, null=None)


if __name__ == '__main__':
    main()
