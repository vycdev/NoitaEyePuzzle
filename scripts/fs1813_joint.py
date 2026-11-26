"""Reuse masked practice proposals, re-score sites, and jointly release pins."""
from unittest.mock import patch

from fs1813_run import JOINT, OUT, WORK, checked, checkpoint, configure, historical, stage_begin
from fs1813_stages import qualifies, release_grades, run_reader
from ft1578_runtime import ROOT, awake, free_disk, pin, read, write


def historical_inputs(tag, h):
    from fs1795_checks import blind_packet
    from ji1728_run import choose

    early = read(historical.PRIOR / 'READER_RULE.json')['early_starts']
    if tag == 'shuffle-en':
        shuffles = read(ROOT / 'results/freesite_1795_20261125/fs1795_replay_packets.json')['shuffles']
        masked = blind_packet(checked(shuffles[tag]), h.CUTS)
        return masked, None, None, dict(packet=shuffles[tag])
    cov = read(historical.PRIOR / 'COVERAGE.json')['cases'][tag]
    record = read(historical.PRIOR / 'STAGE1.json')['cases'][tag]['proposal']
    starts = checked(record['audit'])[:early]
    assert [x['index'] for x in starts] == read(h.adapter.FREEZE)['start_order'][:early]
    best = choose(starts)
    proposal = checked(best['proposal'])
    return checked(cov['masked']), checked(cov['bank']['output']), proposal['T'], dict(
        packet=cov['masked'], bank=cov['bank']['output'], proposal=best['proposal'],
        early_hits=best['hits'], starts=[x['index'] for x in starts], starts_audit=record['audit'])


def grade_truth(h, tag, packet, anchor):
    from fs1805_run import OLD_OUT, generated_truth
    from fs1808_diagnose import rotated_witness

    if tag in ('open-en1', 'open-fi1'):
        archived = read(historical.PRIOR / 'RETENTION.json')['miss_inputs'][tag]['historical_answer']
        answer = checked(archived)
    elif tag.startswith('open-'):
        frozen = read(OLD_OUT / 'fs1795_freeze.json')
        with patch('fs1805_run.WORK', WORK):
            generated, key = generated_truth(h, tag, frozen)
        answer = dict(packet=generated, key=key)
    else:
        specs = read(OLD_OUT / 'fs1795_replay_packets.json')['replays'][tag]
        answer = dict(packet=checked(specs['packet']), key=checked(specs['evaluator']))
    return rotated_witness(packet, answer, anchor)


def site_selection(h, tag, packet, ranked, moves, rule):
    from fs1811_repair import prefix
    from jl1778_outer import reset_contradiction

    supplied = prefix(packet)
    if proof := reset_contradiction(supplied):
        n = packet['n']
        sites = [2 * x for x in range(packet['a'])]
        return dict(anchor=0, settled=[], sites=sites, reset_precheck=proof,
                    moves=[list(range(n)) for _ in sites])
    source = WORK / 'inputs' / f'fs1813-joint-{tag}-rescore.json'
    output = WORK / 'workers' / f'fs1813-joint-{tag}-rescore.json'
    write(source, dict(supplied=supplied, ranked=ranked, moves=moves, rule=rule))
    timing = h.simple_worker(f'fs1813-joint-{tag}-rescore', 'fixed-row-rescore',
                             rule['rescore_cpu_seconds'], source, output)
    assert timing['status'] == 'FINISHED' and timing['footprint_confirmed'] and timing['reaped']
    assert timing['peak_sampled_threads'] == 1
    return read(output) | dict(input=pin(source), output=pin(output), timing=timing, moves=moves)


def run_case(h, old, tag, rule):
    packet, ranked, moves, evidence = historical_inputs(tag, h)
    assert 'sites' not in packet and sum(x is not None for body in packet['crib'] for x in body) == 840
    selection = site_selection(h, tag, packet, ranked, moves, rule)
    menus = [[0] if x == selection['anchor'] else list(range(packet['n'])) for x in range(packet['a'])]
    proposal = dict(T=selection.pop('moves'), sites=selection['sites'])
    job = dict(packet=packet, menus=menus, proposal=proposal, settled=selection['settled'], rule=rule)
    decision = run_reader(h, 2, tag, job, rule)
    result = dict(decision=decision, evidence=evidence, selection=selection,
                  reader_cpu_seconds=decision['timing']['cpu_seconds'])
    if tag == 'shuffle-en':
        return result | dict(qualified=decision['status'] == 'PROVED_KEYLESS')
    evaluator = grade_truth(h, tag, packet, selection['anchor'])
    splits = release_grades(decision, proposal, evaluator)
    grade = old.inspect_grade(packet, evaluator, decision)
    if prefix := decision['result'].get('best_prefix'):
        choice = checked(decision['output'])['best_prefix']['key']
        splits['best_prefix_wrong_sites'] = [x for x, y in enumerate(choice['sites']) if evaluator['sites'][x] != y]
        splits['best_prefix_wrong_rows'] = [x for x, y in enumerate(choice['T']) if evaluator['T'][x] != y]
        assert prefix['contradictions'] >= 0
    return result | dict(grade=grade, splits=splits, qualified=qualifies(grade))


def main():
    assert read(OUT / 'STAGE1.json')['status'] == 'PASS'
    end = stage_begin(2, 7200)
    h, _, old = configure(end)
    h.adapter.WORKER = ROOT / 'scripts/fs1813_joint_worker.py'
    rule_path = OUT / 'JOINT_RULE.json'
    rule = read(rule_path)
    inherited = read(OUT / 'ROW_RULE.json')
    assert all(rule[k] == inherited[k] for k in (
        'frequent_emissions', 'max_equal_moves', 'delete_cpu_seconds',
        'candidate_prefix_cpu_seconds', 'fixed_prefix_cpu_seconds', 'conflicts'))
    pins = [pin(p) for p in (rule_path, ROOT / 'scripts/fs1813_joint.py',
                             ROOT / 'scripts/fs1813_joint_worker.py')]
    cases = {}
    for tag in JOINT:
        free = free_disk()
        remaining = end - awake()
        checkpoint('STAGE2_CASE', case=tag, status='CHECKED', free_bytes=free,
                   stage_remaining_awake_seconds=round(remaining, 3))
        if remaining < rule['awake_admission_seconds']:
            cases[tag] = dict(status='NOT_STARTED', reader_cpu_seconds=0,
                              reason='Full case allowance does not fit before the awake deadline')
        else:
            cases[tag] = run_case(h, old, tag, rule)
        checkpoint('STAGE2', status='RUNNING', cases=cases, frozen=pins)
    qualified = sum(cases[tag].get('qualified', False) for tag in JOINT[:-1])
    keyless = cases[JOINT[-1]].get('qualified', False)
    total_cpu = sum(row['reader_cpu_seconds'] for row in cases.values())
    success = qualified >= 3 and keyless
    checkpoint('STAGE2', status='PASS' if success else 'STOP', cases=cases, frozen=pins,
               qualified=qualified, shuffle_keyless=keyless, reader_cpu_seconds=total_cpu)
    if not success:
        checkpoint('STAGE3', status='GATED', reason='Sites-withheld development requirement failed',
                   fresh_packets_drawn=0, long_jobs_submitted=0)


if __name__ == '__main__':
    main()
