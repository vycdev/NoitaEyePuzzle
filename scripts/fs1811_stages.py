"""Case schedules and post-decision grading for step 1811."""
from fs1811_run import MISSES, OUT, WORK, checked, checkpoint, prior
from ft1578_runtime import ROOT, pin, read, write


def history(tag):
    before = read(prior.OUT / 'STAGE1.json')['cases'][tag]
    model = read(prior.PRIOR / 'COVERAGE.json')['cases'][tag]
    oracle = read(prior.OUT / 'SHORT_PATHS.json')['cases'][tag]['move_row_oracle']['decision']
    return before, model, oracle


def fixed_bank_proposal(h, tag, packet, sites):
    from fs1805_reader import proposals
    from ji1728_run import choose

    label = f'fs1811-{tag}-corrected'
    ranked = dict(used=list(range(packet['a'])), banks=[[sites]])
    selection = dict(settled=dict(enumerate(sites)))
    rule = read(prior.PRIOR / 'READER_RULE.json')
    audit = WORK / 'workers' / f'fs1805-{label}-r01.starts.json'
    completed = read(audit) or []
    if len(completed) >= rule['early_starts']:
        early = completed[:rule['early_starts']]
        assert [row['index'] for row in early] == read(h.adapter.FREEZE)['start_order'][:len(early)]
        best = choose(early)
        return checked(best['proposal']) | {'sites': sites}, {
            'starts': len(early), 'selected': best['index'], 'hits': best['hits'],
            'audit': pin(audit), 'cpu_seconds': sum(row['timing']['cpu_seconds'] for row in early)
        }, []

    def stop_at_early_checkpoint(proposal, evidence):
        return proposal

    _, evidence, roots, proposal = proposals(
        h, label, packet, ranked, selection, rule, None, stop_at_early_checkpoint)
    return proposal, evidence, roots


def score(h, tag, masked, banks, support, sites, rows, cap=150):
    name = f'fs1811-{tag}-rescore'
    source = WORK / 'inputs' / f'{name}.json'
    output = WORK / 'workers' / f'{name}.json'
    import js1789_run as fit
    write(source, dict(supplied=fit.prefix(masked, h.CUTS), banks=banks['path'], sites=sites,
                       disputed=support['letter'], rows=rows))
    timing = h.simple_worker(name, 'rescore', cap, source, output, h.ACTIVE, cap - 4)
    result = read(output)
    assert timing['status'] == 'FINISHED' and result is not None, timing
    return result | dict(source=pin(source), output=pin(output), timing=timing)


def stage1(h, fit, old):
    from fs1795_reader import separated

    cases = (read(OUT / 'STAGE1.json') or {}).get('cases', {})
    for tag in MISSES:
        if tag in cases:
            continue
        checkpoint('STAGE1_CASE', status='RESCORE', case=tag)
        h.require_time()
        before, model, oracle = history(tag)
        data = checked(before['oracle']['source'])
        from fs1808_diagnose import rotated_witness

        archive = checked(read(prior.PRIOR / 'RETENTION.json')['miss_inputs'][tag]['historical_answer'])
        ranked = checked(model['bank']['output'])
        witness = rotated_witness(data['packet'], archive, ranked['anchor'])
        assert witness['T'] == checked(oracle['witness'])['T']
        packet = data['packet']
        support = before['support']
        banks = model['bank']['output']
        checked(banks)
        sites = data['proposal']['sites'].copy()
        sites[support['letter']] = support['planted']
        assert separated(sites, packet['n'])
        assert all(p in menu for p, menu in zip(sites, data['menus'], strict=True))
        proposal, evidence, roots = fixed_bank_proposal(h, tag, packet, sites)
        assert proposal is not None, roots
        proposal_path = WORK / 'inputs' / f'fs1811-{tag}-corrected-proposal.json'
        write(proposal_path, proposal)
        result = score(h, tag, packet, banks, support, witness['sites'],
                       dict(archived=data['proposal']['T'], planted=witness['T'], reproposed=proposal['T']))
        assert result['scores']['frozen']['coordinate_rank'] == (
            read(prior.OUT / 'SHORT_PATHS.json')['cases'][tag]['first_bank_with_planted_coordinate'])
        assert result['scores']['planted']['true_violations'] == 0
        cases[tag] = result | dict(proposal=pin(proposal_path), proposal_evidence=evidence,
                                  corrected_starting_sites=sites, roots=roots)
        checkpoint('STAGE1', status='RUNNING', cases=cases)
    supported = all(row['scores']['planted']['true_bank_rank'] <= 64 for row in cases.values())
    checkpoint('STAGE1', status='PASS', cases=cases, oracle_in_top_64_on_both=supported,
               interpretation='Re-rank with fixed rows if supported. Otherwise use sites as SAT-feasible menus.')


stages = {1: stage1}


def guarded(h, tag, phase, data, cap, internal):
    h.require_time()
    as_input = WORK / 'inputs' / f'{tag}.json'
    out = WORK / 'workers' / f'{tag}.json'
    assert not out.exists(), out
    write(as_input, data)
    timing = h.simple_worker(tag, phase, cap, as_input, out, h.ACTIVE, internal)
    result = read(out) or {}
    if timing['status'] not in {'FINISHED', 'CPU_CAP', 'MEMORY_CAP', 'SESSION_LIMIT'}:
        raise RuntimeError(timing)
    terminal = result.get('status') if timing['status'] == 'FINISHED' else timing['status']
    assert terminal not in {None, 'RUNNING'}, timing
    key = result.pop('key', None)
    best = result.get('best_prefix')
    if best:
        prefix_key = WORK / 'workers' / f'{tag}.prefix-proposal.json'
        write(prefix_key, best.pop('key'))
        best['key_pin'] = pin(prefix_key)
    witness = None
    if key and terminal == 'LEGAL_KEY':
        from fs1795_reader import certify

        certify(data['packet'], key)
        destination = WORK / 'workers' / f'{tag}.witness.json'
        write(destination, key)
        witness = pin(destination)
    return dict(status=terminal, timing=timing, reader_cpu_seconds=timing['cpu_seconds'],
                input=pin(as_input), output=pin(out) if out.exists() else None,
                witness=witness, details=result)


def compact_proposal(proposal):
    return {k: proposal[k] for k in ('T', 'sites')} if proposal else None


def qualified(grade):
    return ((grade.get('correct') or 0) >= 1007 and grade['replays'] == 9
            and grade['ciphertext_equivalent'])


def release_split(decision, baseline, truth):
    wrong = {x for x, (a, b) in enumerate(zip(baseline, truth, strict=True)) if a != b}
    splits = {}
    for row in decision['details'].get('rounds', []):
        released = set(row['released'])
        key = row['phase'], tuple(sorted(released))
        splits[key] = dict(phase=row['phase'], cpu_seconds=row['cpu_seconds'],
                           wrong=sorted(released & wrong), correct=sorted(released - wrong))
    return sorted(wrong), list(splits.values())


def stage2(h, fit, old):
    from fs1808_diagnose import rotated_witness
    from fs1811_checks import check

    h.require_time()
    if not (OUT / 'PATH_CHECK.json').exists():
        checkpoint('PATH_CHECK', status='PASS', cases=check())
    path = OUT / 'ROW_RULE.json'
    rule = read(path)
    rule_pins = [pin(path), pin(ROOT / 'scripts/fs1811_repair.py')]
    baseline = read(OUT / 'STAGE1.json')['cases']
    cases = (read(OUT / 'STAGE2.json') or {}).get('cases', {})
    for tag in MISSES:
        if tag in cases:
            continue
        checkpoint('STAGE2_CASE', status='REPAIR', case=tag)
        h.require_time()
        before, model, _ = history(tag)
        data = checked(before['oracle']['source'])
        packet = data['packet']
        archive = compact_proposal(data['proposal'])
        alternative = compact_proposal(checked(baseline[tag]['proposal']))
        label = f'fs1811-{tag}-corrected-repair'
        decision = guarded(h, label, 'row-repair',
                           dict(packet=packet, menus=data['menus'], proposal=archive,
                                alternative=alternative, rule=rule),
                           rule['launcher_cpu_seconds'], rule['in_child_cpu_seconds'])
        checkpoint(f'STAGE2_DECISION_{tag}', status='SEALED',
                   **{name: decision[name] for name in ('input', 'output', 'witness', 'timing')},
                   terminal=decision['status'])

        ranked = checked(model['bank']['output'])
        evaluator = checked(read(prior.PRIOR / 'RETENTION.json')['miss_inputs'][tag]['historical_answer'])
        planted = rotated_witness(packet, evaluator, ranked['anchor'])
        wrong, releases = release_split(decision, archive['T'], planted['T'])
        assert len(wrong) == {'open-en1': 7, 'open-fi1': 10}[tag]
        grade = old.inspect_grade(packet, planted, decision)
        cases[tag] = dict(decision=decision, grade=grade, qualified=qualified(grade),
                          wrong_archived_rows=wrong, release_split=releases,
                          wrong_reproposal_rows=[x for x in range(packet['a'])
                                                if alternative['T'][x] != planted['T'][x]])
        best = decision['details'].get('best_prefix')
        row_source = decision['witness'] or (best['key_pin'] if best else None)
        if row_source:
            key = checked(row_source)
            cases[tag]['remaining_row_differences'] = [x for x in range(packet['a'])
                                                        if key['T'][x] != planted['T'][x]]
            cases[tag]['repaired_rescore'] = score(h, tag + '-repaired', packet,
                model['bank']['output'], before['support'], planted['sites'], {'repaired': key['T']})
            cases[tag]['rescore_source'] = 'certified' if decision['witness'] else best['origin']
        checkpoint('STAGE2', status='RUNNING', rule=rule_pins, cases=cases)
    ran = sum(row['decision']['reader_cpu_seconds'] for row in cases.values())
    checkpoint('STAGE2', status='PASS' if all(row['qualified'] for row in cases.values()) else 'STOP',
               rule=rule_pins, cases=cases, reader_cpu_seconds=ran)


stages[2] = stage2
