"""Measure verified letter additions and first-hidden candidate ranks."""
from pathlib import Path
from unittest.mock import patch

from fs1795_reader import certify
from ft1578_runtime import ROOT, awake, pin, read, verify, write
from lm1832_run import OLD, ORACLE, OUT, RECENT, RECENT_REV, WORK, begin, checked, checkpoint, tracked

SUPPLY_CPU = 450
RANK_CPU = 150
CUTS = (67, 70, 82, 69, 98, 87, 83, 84, 80)
assert sum(CUTS) == 720


def configure(end):
    import fs1808_run as base

    with patch.multiple(base, WORK=WORK, OUT=OUT, PRIOR_WORK=WORK):
        h, fit, old = base.configure(end)
    h.adapter.WORKER = ROOT / 'scripts/lm1832_worker.py'
    return h, fit, old


def read_case(h, stem, data, ceiling, phase):
    from fs1815_run import checked_timing

    source, output = (WORK / directory / f'{stem}.json' for directory in ('inputs', 'workers'))
    packet, menus = data['packet'], data['menus']
    assert 'sites' not in packet
    (anchor,) = [i for i, menu in enumerate(menus) if menu == [0]]
    assert all(menu == list(range(packet['n'])) for i, menu in enumerate(menus) if i != anchor)
    if output.exists():
        raise FileExistsError(output)
    write(source, data)
    timing = checked_timing(h.simple_worker(stem, phase, ceiling-4,
                                            source, output, h.ACTIVE, ceiling-9))
    assert timing['cpu_seconds'] <= ceiling, timing
    trace = read(output) or {}
    status = trace.get('status') if timing['status'] == 'FINISHED' else timing['status']
    assert status and status != 'RUNNING', timing
    witness = replay = None
    if trace.get('status') == 'LEGAL_KEY':
        key = trace['key']
        assert all(x in menu for x, menu in zip(key['sites'], menus, strict=True))
        replay = certify(packet, key)
        path = output.with_suffix('.witness.json')
        write(path, key)
        witness = pin(path)
        status = 'LEGAL_KEY'
    return dict(status=status, input=pin(source), output=pin(output) if trace else None, witness=witness,
                timing=timing, replay=replay, reader_cpu_seconds=trace.get('cpu_seconds'),
                release_scopes=[{k: c[k] for k in ('released', 'verdict', 'full_verdict', 'continued_verdict')
                                 if k in c} for c in trace.get('candidates', [])])


def public_truth(tag, packet):
    # Recover only uniquely identifiable cells using the already opened source
    # metadata and the original 720-letter packet. No evaluator files are opened.
    from fs1822_eval import source_replay
    from ls1748_data import encode
    from nj1775_run import parse_body
    from lm1832_models import digest

    book = tracked(RECENT / 'FRESH_BOOKS.json', RECENT_REV)['books'][tag]
    path = ROOT / verify(book['raw'])['path']
    body = parse_body(path.read_text())[1]
    assert digest(body.encode()) == book['normalized_sha256']
    corpus = encode(body, 27)
    text, offsets = source_replay(packet, corpus[len(corpus)//4:3*len(corpus)//4])
    assert all(a == b for row, truth in zip(packet['crib'], text, strict=True)
               for a, b in zip(row, truth, strict=True) if a is not None)
    assert all(None not in row[cut:cut+15] and cut+15 <= len(row)
               for row, cut in zip(text, CUTS, strict=True))
    return text, dict(book=book['id'], raw=book['raw'], compatible_offsets=offsets,
                      unique_letters=sum(x is not None for row in text for x in row),
                      first_15_per_message_unanimous=True)


def augmented(data, text, added):
    packet = data['packet']
    expanded = []
    for existing, target, cut in zip(packet['crib'], text, CUTS, strict=True):
        assert None not in existing[:cut] and set(existing[cut:]) == {None}
        expanded.append(existing[:cut] + target[cut:cut+added] + existing[cut+added:])
    assert sum(x is not None for row in expanded for x in row) == 720 + 9*added
    return data | {'packet': packet | {'crib': expanded}}


def rank_grade(data, text, trace, models):
    from lm1832_models import NORMAL

    rows = []
    for item in trace['rows']:
        m, t, glyph = (item[k] for k in ('message', 'position', 'glyph'))
        assert t == CUTS[m]
        verdicts = item['exact_verdicts']
        assert len(verdicts) == len(NORMAL)
        prefix = data['packet']['crib'][m][:t]
        true = text[m][t]
        assert verdicts[true] is not False
        domains = {}
        for lang, model in models.items():
            order = model.order(prefix)
            surviving = [x for x in order if verdicts[x] is not False]
            domains[lang] = dict(model_rank=order.index(true)+1, filtered_rank=surviving.index(true)+1,
                                 surviving_order=''.join(NORMAL[x] for x in surviving),
                                 optimistic_rank=1+sum(verdicts[x] is True
                                                       for x in surviving[:surviving.index(true)]))
        rows.append(dict(message=m+1, position_zero_based=t, glyph=glyph, true_letter=NORMAL[true],
                         true_verdict=verdicts[true], ranks=domains,
                         exact_sat=''.join(NORMAL[x] for x, v in enumerate(verdicts) if v is True),
                         exact_unsat=''.join(NORMAL[x] for x, v in enumerate(verdicts) if v is False),
                         unresolved=''.join(NORMAL[x] for x, v in enumerate(verdicts) if v is None)))
    return rows


def stage1():
    from lm1832_models import load

    assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
    end = begin(1)
    h, _, _ = configure(end)
    pinned = read(OUT / 'PINS.json')['decisions']
    models = {lang: load(ROOT / verify(item['table'])['path'])
              for lang, item in read(OUT / 'MODELS.json')['models'].items()}
    saved = read(OUT / 'POWER_PROGRESS.json') or {}
    cases = saved.get('cases', {})
    texts, inputs = {}, {}
    for tag in ORACLE:
        inputs[tag] = checked(pinned[tag]['input'])
        texts[tag], source = public_truth(tag, inputs[tag]['packet'])
        cases.setdefault(tag, dict(source=source, supply={}, unextended_input=pinned[tag]['input'],
                                   unextended_trace=pinned[tag]['output']))

    for tag in ORACLE:
        tests = cases[tag]['supply']
        for x in (10, 5, 15):
            if str(x) in tests:
                continue
            if x != 10 and (tests['10']['witness'] is not None) != (x == 5):
                continue
            stem = f'power-{tag}-x{x}'
            checkpoint('POWER_CURRENT', status='RUNNING', case=tag, addition=x)
            tests[str(x)] = read_case(h, stem, augmented(inputs[tag], texts[tag], x), SUPPLY_CPU, 'supply')
            checkpoint('POWER_PROGRESS', status='RUNNING', cases=cases)

    for tag in ORACLE:
        record = cases[tag]
        if 'rank_read' in record:
            continue
        checkpoint('POWER_CURRENT', status='RUNNING', case=tag, phase='exact candidate ranks')
        base = inputs[tag]
        trace = checked(pinned[tag]['output'])
        best = trace.get('best_prefix')
        # A contradicted fixed proposal is only a phase hint, never a hard premise.
        source = base | {'proposal': best['key']} if best else base
        attempt = read_case(h, f'ranks-{tag}', source, RANK_CPU, 'ranks')
        record['rank_read'] = attempt
        record['partial_state'] = {k: best[k] for k in ('origin', 'contradictions')} if best else None
        assert attempt['status'] == 'COMPLETE', attempt
        record['rank_rows'] = rank_grade(source, texts[tag], checked(attempt['output']), models)
        checkpoint('POWER_PROGRESS', status='RUNNING', cases=cases)

    ranks = [row for case in cases.values() for row in case['rank_rows']]
    assert len(ranks) == 18
    totals = {}
    for lang in models:
        totals[lang] = {kind: sum(row['ranks'][lang][kind] <= 3 for row in ranks)
                        for kind in ('model_rank', 'filtered_rank', 'optimistic_rank')}
    read_points = {tag: min((int(x) for x, trial in case['supply'].items() if trial['witness']),
                           default=None) for tag, case in cases.items()}
    checks = dict(supply_read=any(x is not None for x in read_points.values()),
                  english_top3=2*totals['en']['filtered_rank'] >= len(ranks))
    checkpoint('STAGE1', status='GO' if all(checks.values()) else 'STOP', gate=checks,
               minimum_tested_read_points=read_points, cases=cases, top3_totals=totals,
               positions=len(ranks), supply_reader_cpu_seconds=sum(
                   trial['timing']['cpu_seconds'] for case in cases.values() for trial in case['supply'].values()),
               rank_reader_cpu_seconds=sum(case['rank_read']['timing']['cpu_seconds'] for case in cases.values()),
               rank_rule='Keep every exact SAT or time-capped letter. Prune only exact UNSAT with all guessed pins open.',
               lower_rank_bound='Count exact SAT letters strictly ahead of the true letter, plus one.',
               evaluator_guided_supply_only=True, recovery_gate_credit=False)
