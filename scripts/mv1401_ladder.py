"""Run the frozen, one-worker MOVE83 oracle ladder and independently replay witnesses."""
from collections import Counter
import hashlib
from pathlib import Path
import sys

from mv1401_check import FREQ, NAMES, NEW, SPARSE, input_copy, input_from_seal, native, pin, verify
from mv1401_launch import HARD, OUT, WORK, START, awake, checkpoint
from nm1399_run import GLYPHS, load, packet_for, physical, read_jsonl

CLOSEOUT = 150
FLOOR = -2.46
LANGUAGES = ('en', 'fi')


def input_with_moves(lang, count, order, cap, tables, truth):
    tag = f'{lang}100_{count}moves_{cap}'
    seal = (NAMES / f'SEAL_{lang}_all_600.json' if count is not None
            else SPARSE / f'SEAL_{lang}100_600.json')
    inp = input_copy(input_from_seal(seal), tag, cap)
    names = dict(enumerate(truth['key']['q'])) if count is not None else {}
    moves = {x: truth['key']['T'][x] for x in order[:count]} if count else {}
    records = inp.read_text().splitlines()
    for x in moves:
        records[2 + x] = ' '.join(map(str, moves[x]))
    for i, row in enumerate(records):
        if Path(row).name in tables:
            records[i] = str(Path(tables[Path(row).name]['path']).resolve())
    inp.write_text('\n'.join(records) + '\n')
    return tag, inp, names, moves


def grade(tag, out, result, packet, truth=None, names=None, moves=None, partial=False, tables=None):
    seal = load(OUT / f'SEAL_{tag}.json')
    for item in seal['files']:
        verify(item['path'], item)
    metadata = {item['rank']: item for item in read_jsonl(Path(str(out) + '.certificates.jsonl'))}
    witnesses = read_jsonl(Path(str(out) + '.texts.jsonl'))
    assert len(metadata) == result['distinct_texts']
    assert len(witnesses) == min(1000, len(metadata))
    independent = []
    flat = []
    for item in witnesses:
        witness = item['witness']
        text = witness['plaintext']
        physical(packet, witness, text, names, moves)
        data = bytes(x for row in text for x in row)
        meta = metadata[item['rank']]
        assert hashlib.sha256(data).hexdigest() == meta['text_sha256']
        correct = None if truth is None else sum(
            x == y for row, ref in zip(text, truth['plaintext'], strict=True)
            for x, y in zip(row, ref, strict=True))
        if partial:
            from sf1397_run import score
            lang = packet['language']
            assert abs(score(text, packet, tables[f'lm_{lang}.bin'], 4) - meta['old4']) < 1e-10
            assert abs(score(text, packet, tables[f'S_{lang}.bin'], 5) - meta['S']) < 1e-10
        flat.append(list(data))
        independent.append(dict(rank=item['rank'], correct=correct, total=len(data), reencrypted=9,
                                text_sha256=meta['text_sha256'], old4=meta['old4'], S=meta['S']))
    best = max(independent, key=lambda item: item['correct'], default=None) if truth is not None else None
    readable = sum(meta['old4'] >= FLOOR for meta in metadata.values()) if partial else None
    selected = None
    if partial and flat:
        import numpy as np
        from mc1383_run import applyrule
        index = applyrule('R2', np.asarray(flat, dtype=np.uint8),
                          [item['S'] for item in independent], [item['old4'] for item in independent])
        if index is not None:
            selected = independent[index]
    summary = dict(tag=tag, status=result['status'], cap_seconds=int(Path(seal['files'][0]['path'])
                   .read_text().splitlines()[0].split()[3]), known=sum(x is not None for row in packet['crib'] for x in row),
                   known_full_text=all(x is not None for row in packet['crib'] for x in row),
                   names=len(names or {}), moves=[GLYPHS[x] for x in (moves or {})],
                   native_certificates=result['certified_completions'], independent_certificates=len(independent),
                   best=best, witnesses=independent, first_seconds=result['first_certificate_seconds'],
                   seconds=result['elapsed_seconds'], nodes=result['nodes'],
                   nodes_per_second=result['nodes']/result['elapsed_seconds'], maximum_depth=result['maximum_depth'],
                   beam_pruned=result['beam_pruned'], frontier_peak=result['frontier_peak'],
                   r2_selected=selected, above_readability_floor=readable)
    checkpoint('GRADE_' + tag, **summary)
    return summary


def full_run(lang, count, order, cap, tables, deadline):
    packet, truth = packet_for(lang, 100)
    tag, inp, names, moves = input_with_moves(lang, count, order, cap, tables, truth)
    out, result, _ = native(tag, inp, cap, deadline=deadline)
    return grade(tag, out, result, packet, truth, names, moves)


def partial_input(tag, packet, tables):
    # The step 1397 serializer writes through its BULK parameter. Direct it
    # to this task's ignored directory and leave the source and old runs alone.
    import sf1397_run
    saved = sf1397_run.BULK
    try:
        sf1397_run.BULK = WORK
        return sf1397_run.serialize(packet, tag, 1800, tables)
    finally:
        sf1397_run.BULK = saved


def stage3(qualified, frozen):
    checkpoint('STAGE3_START', qualified=qualified, remaining=HARD-(awake()-START))
    if not qualified:
        checkpoint('STAGE3', status='SKIPPED_RULE', reason='no nothing-supplied full-text certificate')
        return
    results, blocked = {}, {}
    for tag in ('en75', 'fi75', 'null75'):
        packet = load(FREQ / f'{tag}.json')
        truth = None if tag == 'null75' else load(FREQ / f'{tag[:2]}_answer.json')
        if truth:
            physical(packet, truth['key'], truth['plaintext'])
        inp = partial_input(tag, packet, frozen['tables'])
        try:
            out, result, _ = native(tag, inp, 1800, deadline=HARD-CLOSEOUT)
        except TimeoutError as error:
            blocked[tag] = str(error)
            continue
        results[tag] = grade(tag, out, result, packet, truth, partial=True, tables=frozen['tables'])
    checkpoint('STAGE3', status='TIME_LIMIT' if blocked else 'COMPLETE', results=results, blocked=blocked)


def deranged_control(wrong_input, deadline):
    packet, truth = packet_for('en', 100)
    names = dict(tuple(map(int, row.split())) for row in wrong_input.read_text().splitlines()[-83:])
    assert sorted(names.values()) == list(range(83))
    assert all(glyph != truth['key']['q'][card] for card, glyph in names.items())
    conflicts = sum(names[packet['readers'][text[0]]] != cipher[0]
                    for text, cipher in zip(packet['crib'], packet['ciphertext'], strict=True))
    assert conflicts == 9
    # The contradictory control should finish before graph setup.
    control_cap = min(600, int(deadline - (awake()-START)) - 12)
    if control_cap < 5:
        raise TimeoutError('insufficient stage time to run the deranged control')
    control_input = input_copy(wrong_input, 'en100_deranged', control_cap)
    out, result, _ = native('en100_deranged', control_input, control_cap, deadline=deadline)
    control = grade('en100_deranged', out, result, packet, truth, names)
    assert control['status'] == 'UNSAT'
    assert control['independent_certificates'] == control['native_certificates'] == 0
    return dict(control, conflicting_openings=conflicts)


def stage2():
    stage1 = load(OUT / 'STAGE1.json')
    assert stage1['status'] in ('PASS', 'EXACT_BELOW_10X')
    name = OUT / 'STAGE2_START.json'
    if not name.exists():
        checkpoint('STAGE2_START', cap=5400, remaining=HARD-(awake()-START))
    deadline = min(load(name)['awake_seconds']+5400, HARD-CLOSEOUT)
    data = load(SPARSE / 'FREEZE.json')
    for item in [*data['tables'].values(), *data['inputs'].values(), data['rule']]:
        verify(item['path'], item)
    binary = load(OUT / 'BUILD.json')['binary']
    verify(binary['path'], binary)
    rungs = [9, 3, 0, None] if stage1['status'] == 'PASS' else [9, 3]
    orders = {}
    for lang in LANGUAGES:
        packet, truth = packet_for(lang, 100)
        physical(packet, truth['key'], truth['plaintext'])
        count = Counter(x for row in packet['crib'] for x in row)
        orders[lang] = sorted(range(packet['a']), key=lambda x: (-count[x], x))
    wrong = NAMES / 'SEAL_en_wrong_600.json'
    wrong_input = input_from_seal(wrong)
    assert load(wrong)['native']['certified_completions'] == 0
    if not (OUT / 'FREEZE.json').exists():
        checkpoint('FREEZE', status='FROZEN', binary=binary, cards=83, model='L1249',
                   readers=data['readers'], frontier_width=20000, frontier_bytes=256<<20,
                   tables=data['tables'], packets=data['inputs'], selection_rule=data['rule'],
                   null_definition='pool and shuffle only unknown English ciphertext suffixes, seed 1366099',
                   frequency_orders={lang: [GLYPHS[x] for x in order] for lang, order in orders.items()},
                   planned_rungs=rungs, rung_seconds=600, retry_seconds=1800, partial_seconds=1800,
                   control=pin(wrong_input), floor=FLOOR,
                   stage2_deadline=deadline, exposed_synthetic_practice=True)
    results, blocked, lowest = {}, {}, {}
    qualified = []
    for lang in LANGUAGES:
        lowest[lang] = None
        results[lang] = []
        for count in rungs:
            try:
                summary = full_run(lang, count, orders[lang], 600, data['tables'], deadline)
                results[lang].append(summary)
                if summary['independent_certificates']:
                    assert summary['best']['correct'] == 1027
                    lowest[lang] = summary['tag']
                    if count is None:
                        qualified.append(lang)
                    continue
                retry = full_run(lang, count, orders[lang], 1800, data['tables'], deadline)
                results[lang].append(retry)
                if retry['independent_certificates']:
                    assert retry['best']['correct'] == 1027
                    lowest[lang] = retry['tag']
                    if count is None:
                        qualified.append(lang)
                break
            except TimeoutError as error:
                blocked[lang] = str(error)
                break

    try:
        control = deranged_control(wrong_input, deadline)
    except TimeoutError as error:
        blocked['control'] = str(error)
        control = None
    checkpoint('STAGE2', status='TIME_LIMIT' if blocked else 'COMPLETE', outcomes=results, lowest=lowest,
               qualified_for_partial=qualified, control=control, blocked=blocked)
    stage3(qualified, data)


def resume_control():
    record = load(OUT / 'STAGE2.json')
    assert record['control'] is None and 'control' in record['blocked'], record
    deadline = load(OUT / 'FREEZE.json')['stage2_deadline']
    source = input_from_seal(NAMES / 'SEAL_en_wrong_600.json')
    control = deranged_control(source, deadline)
    blocked = {tag: reason for tag, reason in record['blocked'].items() if tag != 'control'}
    checkpoint('STAGE2', status='TIME_LIMIT' if blocked else 'COMPLETE',
               outcomes=record['outcomes'], lowest=record['lowest'],
               qualified_for_partial=record['qualified_for_partial'], control=control, blocked=blocked)


if __name__ == '__main__':
    if sys.argv[1:] == ['--resume-control']:
        resume_control()
    else:
        stage2()
