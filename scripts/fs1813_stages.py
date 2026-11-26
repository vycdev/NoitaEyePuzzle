"""Seal synthetic puzzle decisions before opening their evaluator keys."""
from fs1813_run import JOINT, MISSES, OUT, PRIOR, WORK, checked, checkpoint, historical
from ft1578_runtime import ROOT, awake, free_disk, pin, read, write


def run_reader(h, stage, tag, data, rule):
    source = WORK / 'inputs' / f'fs1813-s{stage}-{tag}.json'
    output = WORK / 'workers' / f'fs1813-s{stage}-{tag}.json'
    assert not output.exists(), output
    write(source, data)
    timing = h.simple_worker(f'fs1813-s{stage}-{tag}', 'conflicts', rule['launch_cpu_seconds'],
                             source, output, h.ACTIVE, rule['internal_cpu_seconds'])
    assert timing['footprint_confirmed'] and timing['reaped'], timing
    assert timing['peak_sampled_threads'] == 1, timing
    result = read(output) or {}
    status = result.get('status') if timing['status'] == 'FINISHED' else timing['status']
    assert status and status != 'RUNNING', timing
    assert timing['cpu_seconds'] <= rule['reader_cpu_ceiling'], timing
    witness = None
    key = result.pop('key', None)
    if status == 'LEGAL_KEY':
        from fs1795_reader import certify

        assert all(site in menu for site, menu in zip(key['sites'], data['menus'], strict=True))
        certify(data['packet'], key)
        destination = output.with_suffix('.witness.json')
        write(destination, key)
        witness = pin(destination)
    if prefix := result.get('best_prefix'):
        prefix.pop('key')
    decision = dict(status=status, input=pin(source), output=pin(output) if output.exists() else None,
                    witness=witness, timing=timing, result=result)
    checkpoint(f'STAGE{stage}_DECISION_{tag}', status='SEALED', **{
        name: decision[name] for name in ('input', 'output', 'witness', 'timing')}, terminal=status)
    return decision


def release_grades(decision, proposal, truth):
    sample = decision['result']
    wrong_moves = [x for x, (a, b) in enumerate(zip(proposal['T'], truth['T'], strict=True)) if a != b]
    wrong_sites = [x for x, (a, b) in enumerate(zip(proposal['sites'], truth['sites'], strict=True)) if a != b]
    group_map = {g['id']: (g['kind'], g['letter']) for g in sample.get('groups', [])}

    def split(ids):
        wrong = {'move': [], 'site': []}
        correct = {'move': [], 'site': []}
        for g in ids:
            kind, letter = group_map[g]
            differences = wrong_moves if kind == 'move' else wrong_sites
            (wrong if letter in differences else correct)[kind].append(letter)
        return dict(wrong=wrong, correct=correct)

    core_splits = [split(row['groups']) | {'initial': split(row['initial']),
                   'prefix_minimal': row['prefix_minimal']} for row in sample.get('conflicts', [])]
    release_splits = [split(row['released']) for row in sample.get('candidates', [])]
    rare = set(sample.get('initially_open_rows', []))
    return dict(wrong_proposed_rows=wrong_moves, wrong_proposed_sites=wrong_sites,
                wrong_pins=split(sorted(group_map))['wrong'], conflict_splits=core_splits,
                release_splits=release_splits,
                initially_open_rows=dict(wrong=sorted(rare & set(wrong_moves)),
                                         correct=sorted(rare - set(wrong_moves))))


def qualifies(grade):
    return ((grade.get('correct') or 0) >= 1007 and grade.get('replays') == 9
            and grade.get('ciphertext_equivalent', False))


def stage1(h, fit, old):
    from fs1808_diagnose import rotated_witness

    rule_path = OUT / 'ROW_RULE.json'
    rule = read(rule_path)
    code = [ROOT / f'scripts/fs1813_{part}.py' for part in ('conflicts', 'run', 'stages', 'worker')]
    frozen = [pin(rule_path), *map(pin, code)]
    cases = {}
    for tag in MISSES:
        h.require_time()
        checkpoint('STAGE1_CASE', status='REPAIR', case=tag, free_bytes=free_disk(),
                   stage_remaining_awake_seconds=round(h.ACTIVE - awake(), 3))
        previous = read(PRIOR / f'STAGE2_DECISION_{tag}.json')
        data = checked(previous['input'])
        job = {k: data[k] for k in ('menus', 'packet')} | {'proposal': data['alternative'], 'rule': rule}
        decision = run_reader(h, 1, tag, job, rule)
        archive = read(historical.PRIOR / 'RETENTION.json')['miss_inputs'][tag]['historical_answer']
        bank = read(historical.PRIOR / 'COVERAGE.json')['cases'][tag]['bank']['output']
        evaluator = rotated_witness(job['packet'], checked(archive), checked(bank)['anchor'])
        assert all(site in menu for site, menu in zip(evaluator['sites'], job['menus'], strict=True))
        grade = old.inspect_grade(job['packet'], evaluator, decision)
        splits = release_grades(decision, job['proposal'], evaluator)
        cases[tag] = dict(decision=decision, splits=splits, grade=grade, qualified=qualifies(grade))
        checkpoint('STAGE1', status='RUNNING', frozen=frozen, cases=cases)
    success = all(row['qualified'] for row in cases.values())
    cpu = sum(row['decision']['timing']['cpu_seconds'] for row in cases.values())
    checkpoint('STAGE1', status='PASS' if success else 'STOP', frozen=frozen, cases=cases, reader_cpu_seconds=cpu)
    if not success:
        checkpoint('STAGE2', status='GATED', reason='Corrected-site two-read requirement failed',
                   reader_cpu_seconds=0, cases={tag: {'status': 'NOT_STARTED'} for tag in JOINT})
        checkpoint('STAGE3', status='GATED', reason='Sites-withheld development stage did not run',
                   fresh_packets_drawn=0, long_jobs_submitted=0)


stages = {1: stage1}
