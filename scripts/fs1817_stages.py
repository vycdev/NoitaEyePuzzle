"""Run serial practice decisions and grade only after committing their seals."""
import subprocess
import sys
from unittest.mock import patch

from fs1817_run import OUT, REGRESSION, RULE, WORK, archived, checkpoint, configure, prior
from ft1578_runtime import ROOT, awake, pin, read, verify, write

DEV = ('dev-en-1', 'dev-en-2', 'dev-fi-1', 'dev-fi-3')


def git(*args, check=True):
    return subprocess.run(['git', *map(str, args)], cwd=ROOT, check=check,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=50)


def commit(message, paths):
    git('add', '--', *paths)
    subprocess.run([sys.executable, '-B', 'scripts/check_artifact_budget.py'],
                   cwd=ROOT, check=True, timeout=30)
    git('commit', '-m', message, '--', *paths)
    return git('rev-parse', 'HEAD').stdout.strip()


def push():
    for _ in range(8):
        result = git('push', 'origin', 'HEAD:main', check=False)
        if result.returncode == 0:
            return git('rev-parse', 'HEAD').stdout.strip()
        if 'non-fast-forward' not in result.stderr and 'fetch first' not in result.stderr:
            raise RuntimeError(result.stderr)
        git('pull', '--rebase', 'origin', 'main')
    raise RuntimeError('Eight concurrent updates rejected the push')


def frozen_rule():
    spec = read(OUT / 'STAGE1.json')['rule']
    result = prior.checked(spec)
    check = git('show', f'HEAD:{spec["path"]}')
    assert check.stdout.encode() == RULE.read_bytes()
    return result


def run_reader(h, stage, tag, data, rule):
    from fs1795_reader import certify

    stem = f'fs1817-s{stage}-{tag}'
    source = WORK / 'inputs' / f'{stem}.json'
    output = WORK / 'workers' / f'{stem}.json'
    assert not output.exists(), output
    packet, menus = data['packet'], data['menus']
    assert 'sites' not in packet and sum(x is not None for row in packet['crib'] for x in row) == 840
    (anchor,) = [i for i, menu in enumerate(menus) if menu == [0]]
    assert all(menu == list(range(packet['n'])) for i, menu in enumerate(menus) if i != anchor)
    write(source, data | {'rule': rule})
    timing = prior.checked_timing(h.simple_worker(stem, 'letter-conflicts', rule['launch_cpu_seconds'],
                                                  source, output, h.ACTIVE, rule['internal_cpu_seconds']))
    assert timing['cpu_seconds'] <= rule['reader_cpu_ceiling'], timing
    result = read(output) or {}
    status = result.get('status') if timing['status'] == 'FINISHED' else timing['status']
    assert status and status != 'RUNNING', timing
    witness = None
    if status == 'LEGAL_KEY':
        key = result['key']
        assert all(site in menu for site, menu in zip(key['sites'], menus, strict=True))
        certify(packet, key)
        path = output.with_suffix('.witness.json')
        write(path, key)
        witness = pin(path)
    decision = dict(status=status, input=pin(source), output=pin(output) if output.exists() else None,
                    witness=witness, timing=timing)
    checkpoint(f'STAGE{stage}_DECISION_{tag}', status='SEALED', decision=decision)
    return decision


def wrong_pin_ranks(result, proposal, truth):
    cores = [c['groups'] for c in result.get('conflicts', [])]
    ranks = {tuple(row['pins']): (i, row['score'])
             for i, row in enumerate(result.get('unit_scores', []), 1)}
    groups = result.get('groups', [])
    rows = []
    for info in groups:
        g, letter = info['id'], info['letter']
        field = 'T' if info['kind'] == 'move' else 'sites'
        if proposal[field][letter] == truth[field][letter]:
            continue
        letter_unit = tuple(sorted(x['id'] for x in groups if x['letter'] == letter))
        rank, score = ranks[(g,)]
        rows.append(info | dict(unit_rank=rank, short_score=score,
                                conflict_hits=sum(g in core for core in cores),
                                total_conflicts=len(cores), letter_unit=letter_unit,
                                letter_unit_rank=ranks[letter_unit][0],
                                letter_unit_score=ranks[letter_unit][1],
                                letter_unit_hits=sum(bool(set(letter_unit).intersection(c)) for c in cores),
                                letter_unit_tried=next((i for i, c in enumerate(result['candidates'])
                                                        if set(letter_unit) <= set(c['released'])), None),
                                released=next((i for i, c in enumerate(result['candidates'])
                                               if g in c['released']), None)))
    return rows


def grade(old, decision, truth=None):
    from fs1795_reader import certify
    from fs1813_stages import qualifies

    result = prior.checked(decision['output']) if decision.get('output') else {}
    data = prior.checked(decision['input'])
    common = dict(decision=decision,
                  releases=[{k: c[k] for k in ('units', 'released', 'verdict', 'full_verdict',
                                              'fixed_prefix_verdict', 'continued_verdict') if k in c}
                            for c in result.get('candidates', [])],
                  conflicts=[dict(groups=c['groups'], minimal=c['prefix_minimal'])
                             for c in result.get('conflicts', [])],
                  deletion_timeouts=sum(q['phase'] == 'deletion' and q['verdict'] is None
                                        for q in result.get('queries', [])))
    if truth is None:
        return common | dict(qualified=decision['status'] == 'PROVED_KEYLESS' and not decision['witness'],
                             proof=result.get('proof'))
    replay = certify(data['packet'], truth)
    assert replay == dict(messages=9, letters=1027, forward=True, reverse=True)
    score = old.inspect_grade(data['packet'], truth, decision)
    return common | dict(grade=score, qualified=qualifies(score), planted_replay=replay,
                         wrong_pins=wrong_pin_ranks(result, data['proposal'], truth))


def regression(h, old, rule):
    import fs1813_joint

    decisions = {}
    for tag in REGRESSION:
        try:
            h.require_time()
        except TimeoutError:
            break
        source = archived(tag)['input']
        checkpoint('STAGE2_CASE', status='RUNNING', case=tag, source=source)
        decisions[tag] = run_reader(h, 2, tag, prior.checked(source), rule)
    seal = OUT / 'STAGE2_SEALED.json'
    checkpoint('STAGE2_SEALED', status='SEALED_BEFORE_GRADING', decisions=decisions,
               unstarted=[t for t in REGRESSION if t not in decisions])
    revision = commit('Seal the letter-release regression decisions', [seal])
    cases = {}
    for tag, decision in decisions.items():
        if tag == 'shuffle-en':
            cases[tag] = grade(old, decision)
            continue
        data = prior.checked(decision['input'])
        (anchor,) = [i for i, menu in enumerate(data['menus']) if menu == [0]]
        with patch.object(fs1813_joint, 'WORK', WORK):
            truth = fs1813_joint.grade_truth(h, tag, data['packet'], anchor)
        cases[tag] = grade(old, decision, truth)
    passed = sum(cases.get(tag, {}).get('qualified', False) for tag in REGRESSION[:-1])
    keyless = cases.get('shuffle-en', {}).get('qualified', False)
    complete = all(tag in decisions and decisions[tag]['status'] != 'AWAKE_LIMIT' for tag in REGRESSION)
    checkpoint('STAGE2', status='PASS' if passed == 4 and keyless else 'STOP' if complete else 'AWAKE_LIMIT',
               cases=cases, qualified=passed, shuffle_keyless=keyless, seal_commit=revision,
               reader_cpu_seconds=sum(d['timing']['cpu_seconds'] for d in decisions.values()))


def run(stage, end):
    assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
    assert read(OUT / 'STAGE1.json')['status'] == 'PASS'
    rule = frozen_rule()
    if stage == 2:
        h, _, old = configure(end)
        regression(h, old, rule)
        return
    previous = read(OUT / 'STAGE2.json')
    if previous['status'] != 'PASS' and (stage == 3 or not previous['cases'].get('open-fi1', {}).get('qualified')):
        checkpoint(f'STAGE{stage}', status='GATED', reason='Step 1817 regression gate stopped the stage')
        return
    h, fit, old = configure(end)
    from fs1817_panels import development, fresh

    if stage == 3:
        fresh(h, fit, old, rule)
    else:
        development(h, fit, old, rule)
