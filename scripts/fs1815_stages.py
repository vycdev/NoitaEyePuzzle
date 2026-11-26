"""Run, seal and grade the scheduled synthetic puzzle panels."""
from fs1815_run import (OUT, RULE, STAGE1, WORK, checked, checked_timing,
                        checkpoint, prior_decision)
from ft1578_runtime import pin, read, verify, write


def run_reader(h, stage, tag, data, rule):
    from fs1795_reader import certify

    stem = f'fs1815-s{stage}-{tag}'
    source = WORK / 'inputs' / f'{stem}.json'
    output = WORK / 'workers' / f'{stem}.json'
    assert not output.exists(), output
    packet = data['packet']
    assert 'sites' not in packet and sum(x is not None for body in packet['crib'] for x in body) == 840
    write(source, data | {'rule': rule})
    timing = checked_timing(h.simple_worker(stem, 'ranked-conflicts', rule['launch_cpu_seconds'],
                                            source, output, h.ACTIVE, rule['internal_cpu_seconds']))
    assert timing['cpu_seconds'] <= rule['reader_cpu_ceiling'], timing
    result = read(output) or {}
    status = result.get('status') if timing['status'] == 'FINISHED' else timing['status']
    assert status and status != 'RUNNING', timing
    witness = None
    if status == 'LEGAL_KEY':
        key = result['key']
        assert all(site in menu for site, menu in zip(key['sites'], data['menus'], strict=True))
        certify(packet, key)
        witness = output.with_suffix('.witness.json')
        write(witness, key)
        witness = pin(witness)
    decision = dict(status=status, input=pin(source), output=pin(output) if output.exists() else None,
                    witness=witness, timing=timing)
    checkpoint(f'STAGE{stage}_DECISION_{tag}', status='SEALED', decision=decision)
    return decision


def grouped_ranks(decision, truth, old_decision=None):
    from fs1813_conflicts import hitting_set
    from fs1815_reader import rank_pins

    result = checked(decision['output']) if decision.get('output') else {}
    groups = {g['id']: g for g in result.get('groups', [])}
    if not groups:
        return []
    proposal = checked(decision['input'])['proposal']
    scores = {int(g): v for g, v in result.get('short_scores', {}).items()}
    cores = [c['groups'] for c in result.get('conflicts', [])]
    combined, support = rank_pins(groups, cores, scores)
    history = checked(old_decision['output']) if old_decision else {}
    historical_cores = [c['groups'] for c in history.get('conflicts', [])]
    old_releases = [c['released'] for c in history.get('candidates', [])[1:]]
    # Recreate 1813's singleton preference immediately after its first conflict.
    old_order = []
    if historical_cores:
        while (item := hitting_set(historical_cores[:1], old_order)) and len(item) == 1:
            old_order.append(item)
    old_order = [item[0] for item in old_order]
    rows = []
    for g, info in groups.items():
        kind, letter = info['kind'], info['letter']
        field = {'move': 'T', 'site': 'sites'}[kind]
        if proposal[field][letter] == truth[field][letter]:
            continue
        rows.append(dict(group=g, kind=kind, letter=letter,
                         conflict_rank=1 + sum(support[x] > support[g] for x in groups),
                         conflict_count=support[g], total_conflicts=len(cores),
                         short_rank=1 + sum(scores[x] > scores[g] for x in groups),
                         short_score=scores[g], combined_rank=1 + combined.index(g),
                         release_attempt=next((i for i, x in enumerate(result['candidates'][1:], 1)
                                               if g in x['released']), None),
                         historical_first_conflict_rank=1 + old_order.index(g) if g in old_order else None,
                         historical_release_attempt=next((i for i, x in enumerate(old_releases, 1)
                                                          if g in x), None),
                         historical_conflict_count=sum(g in c for c in historical_cores),
                         historical_total_conflicts=len(historical_cores)))
    return rows


def grade_case(old, decision, truth, historical=None):
    from fs1813_stages import qualifies
    from fs1795_reader import certify

    data = checked(decision['input'])
    assert certify(data['packet'], truth)['messages'] == 9
    grade = old.inspect_grade(data['packet'], truth, decision)
    result = checked(decision['output']) if decision.get('output') else {}
    return dict(decision=decision, grade=grade, qualified=qualifies(grade),
                wrong_pins=grouped_ranks(decision, truth, historical),
                releases=[dict(released=row['released'], verdict=row['verdict'],
                               priority=row['priority'], conflict_support=row['conflict_support'],
                               full_verdict=row.get('full_verdict'),
                               fixed_prefix_verdict=row.get('fixed_prefix_verdict'))
                          for row in result.get('candidates', [])],
                conflicts=[dict(groups=row['groups'], minimal=row['prefix_minimal'])
                           for row in result.get('conflicts', [])],
                deletion_timeouts=sum(row['phase'] == 'deletion' and row['verdict'] is None
                                      for row in result.get('queries', [])))


def stage1(h, old):
    from unittest.mock import patch
    import fs1813_joint

    rule = read(RULE)
    code = [pin(p) for p in (RULE, *sorted((OUT.parents[1] / 'scripts').glob('fs1815_*.py')))]
    checkpoint('STAGE1', status='RUNNING', preregistration=code, cases={})
    decisions = {}
    for tag in STAGE1:
        h.require_time()
        archived = prior_decision(tag)
        data = checked(archived['input'])
        checkpoint('STAGE1_CASE', status='RUNNING', case=tag, archived_input=archived['input'])
        decisions[tag] = run_reader(h, 1, tag, data, rule)
    checkpoint('STAGE1_SEALED', status='SEALED', decisions=decisions)
    cases = {}
    for tag, decision in decisions.items():
        if tag == 'shuffle-en':
            result = checked(decision['output']) if decision.get('output') else {}
            cases[tag] = dict(decision=decision, proof=result.get('proof'),
                              qualified=decision['status'] == 'PROVED_KEYLESS' and not decision['witness'])
            continue
        data = checked(decision['input'])
        (anchor,) = [x for x, menu in enumerate(data['menus']) if menu == [0]]
        with patch.object(fs1813_joint, 'WORK', WORK):
            truth = fs1813_joint.grade_truth(h, tag, data['packet'], anchor)
        cases[tag] = grade_case(old, decision, truth, prior_decision(tag))
    for spec in code:
        verify(spec)
    passed = sum(cases[tag]['qualified'] for tag in STAGE1[:-1])
    keyless = cases['shuffle-en']['qualified']
    checkpoint('STAGE1', status='PASS' if passed == 4 and keyless else 'STOP',
               preregistration=code, cases=cases, qualified=passed, shuffle_keyless=keyless,
               reader_cpu_seconds=sum(d['timing']['cpu_seconds'] for d in decisions.values()))


def run_stage(stage, h, fit, old):
    if stage == 1:
        stage1(h, old)
    else:
        from fs1815_panels import panel
        assert read(OUT / 'STAGE1.json')['status'] == 'PASS'
        panel(stage, h, fit, old)
