"""Run the sealed original-formula comparison and audit W393's result."""
from collections import Counter, deque
from datetime import datetime
import os
from pathlib import Path
import signal
import subprocess
import sys
from time import process_time, sleep

from ambiguity import audit_key, check_small
from audit import inverse_origins
from br2061_grade import literal
from ft1578_runtime import awake, environment, pin, read, task_info, verify, write
from pl1988_model import seed
from run import (HERE, ROOT, NAMESPACE, RESULTS, START, WIDTHS, WORK, gauged_move, guarded_proposal, utc)


BASE = WORK / 'comparison'


def compare_worker(folder, end):
    result = guarded_proposal(folder, end, 'original')
    write(folder / 'proposals.json', result)


def prepare_packets(primary):
    jobs = {}
    for plant in sorted(primary.values(), key=lambda row: row['group']):
        if plant['arm'] != 'plant':
            continue
        label = plant['ticket']
        ticket = f'{seed(f"{NAMESPACE}/comparator/{label}"):064x}'[:16]
        folder = BASE / ticket
        folder.mkdir(parents=True, exist_ok=True)
        content = read(WORK / 'cohort' / label / 'packet.json') | {'ticket':ticket}
        write(folder / 'packet.json', content)
        jobs[label] = dict(ticket=ticket, packet=pin(folder / 'packet.json'))
    return jobs


def compare(jobs, end):
    pending = deque(sorted(row['ticket'] for row in jobs.values()))
    active = {}
    failed = {}
    try:
        while pending or active:
            while pending and len(active) < 2 and awake() < end:
                ticket = pending.popleft()
                path = BASE / ticket
                with (path / 'worker.log').open('w') as stream:
                    active[ticket] = subprocess.Popen([sys.executable, '-B', str(__file__), str(path), str(end)],
                                                      cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT,
                                                      start_new_session=True)
            if not active:
                break
            for ticket, proc in list(active.items()):
                rc = proc.poll()
                if rc is None:
                    rss, _, _ = task_info(proc.pid)
                    if rss >= (5 << 30) or awake() >= end:
                        failed[ticket] = 'MEMORY_CAP' if rss >= (5 << 30) else 'TASK_DEADLINE'
                        os.killpg(proc.pid, signal.SIGKILL)
                    continue
                if rc and ticket not in failed:
                    failed[ticket] = f'WORKER_EXIT_{rc}'
                print(f'{utc()} comparator {ticket} finished with return code {rc}', flush=True)
                del active[ticket]
            sleep(.25)
    finally:
        for proc in active.values():
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()
    failed.update(dict.fromkeys(pending, 'TASK_DEADLINE'))
    seal = {}
    for plant, row in jobs.items():
        folder = BASE / row['ticket']
        seal[plant] = row | dict(failure=failed.get(row['ticket']),
                                 files=[pin(path) for name in ('proposals.json', 'worker.log')
                                        if (path := folder / name).exists()])
    write(RESULTS / 'comparison_seal.json', dict(utc=utc(), tickets=seal))
    return seal


def audit_short_scores(result, folder, packet):
    checked = 0
    for prefix, rows in (('judge', result.get('judges', [])), ('repair', result.get('repairs', []))):
        for i, row in enumerate(rows):
            suffix = f'{i:04}' if prefix == 'judge' else str(i)
            output = (folder / f'{prefix}-{suffix}.out').read_text().splitlines()
            kind, *cards = output[2].split()
            assert kind == 'deck'
            score, _, _ = literal(packet['glyphs'], list(map(int, cards)), row['move'], 0)
            assert score == row['exact_S']
            checked += 1
    return checked


def check_results(cohort, seal):
    started = process_time()
    pairs = {}
    legal = {}
    same_tape = {}
    scores = 0
    verified_manual = 0
    controls = Counter()
    searched = {}
    known_key_scores = {}
    for label, item in cohort.items():
        folder = WORK / 'cohort' / label
        packet = read(folder / 'packet.json')
        result = read(folder / 'result.json') or {}
        candidate = read(folder / 'proposals.json') or {'order':[]}
        answer = read(folder / 'answer.json')
        searched.setdefault(item['group'], {})[item['arm']] = candidate['order']
        scores += audit_short_scores(result, folder, packet)
        if item['arm'] != 'plant':
            controls[item['arm']] += int(bool(result.get('legal_key')))
            continue
        for artifact in seal[label]['files']:
            verify(artifact)
        other = read(BASE / seal[label]['ticket'] / 'proposals.json') or {'order':[],'status':'NOT_RUN'}
        move = gauged_move(answer['key'])
        position = next((i+1 for i,row in enumerate(other['order']) if row == move),None)
        assert item['discovery_rank'] == next((i+1 for i,row in enumerate(candidate['order']) if row == move),None)
        verified_manual += 1
        pairs[label] = dict(group=item['group'], comparator=seal[label]['ticket'],
                            factored_discovery_rank=item['discovery_rank'], original_discovery_rank=position,
                            original_proposal_status=other['status'], original_proposed=len(other['order']),
                            original_cpu_s=other.get('proposal_cpu_s'), original_build_cpu_s=other.get('build_cpu_s'),
                            original_shape=other.get('shape'), original_queries=other.get('queries'))
        key = answer['key']
        space = key['sites'][-1]
        deck = key['physical'][space:] + key['physical'][:space]
        score, bank, paths = literal(packet['glyphs'], deck, move, 0)
        known_key_scores[label] = dict(exact_S=score, paths=len(paths), bank=len(bank))
        if item['discovery_rank'] is not None:
            proposal = next(entry for entries in candidate['proposals'].values()
                            for entry in entries if entry['move'] == move)
            cribs = packet['crib']
            origins = {pos for head in cribs
                       for pos in inverse_origins(len(deck), head, proposal['witness_sites'], move)}
            known_key_scores[label].update(proposal_forced_slots=len(origins),
                                           proposal_starter_card_errors=sum(a != b for a,b in zip(proposal['deck'], deck, strict=True)),
                                           proposal_forced_card_errors=sum(proposal['deck'][p] != deck[p] for p in origins))
        legal[label] = audit_key(key, answer['plain'], packet['glyphs'], WIDTHS)
    for group, arms in searched.items():
        plant, euler = arms['plant'], arms['euler']
        shared = min(len(plant),len(euler))
        equal = all(a == b for a,b in zip(plant, euler))
        same_tape[group] = dict(shared=shared, common_order_equal=equal, plant_count=len(plant),
                                euler_count=len(euler))
    return dict(paired=pairs, fixed_arc_completions=legal, native_scores_replayed=scores,
                proposal_discovery_rechecks=verified_manual, control_legal_keys=controls,
                known_key_scores=known_key_scores,
                plant_euler_proposal_pairs=same_tape, independent_checks_cpu_s=process_time()-started)


def followup():
    remaining = 9900 - (datetime.fromisoformat(utc())-datetime.fromisoformat(START)).total_seconds()
    end = awake() + remaining
    assert remaining > 60
    primary = read(RESULTS / 'cohort.json')['by_ticket']
    jobs = prepare_packets(primary)
    write(RESULTS / 'followup_freeze.json', dict(utc=utc(), files=[pin(HERE / n) for n in ('followup.py','ambiguity.py')],
                                                protocol=pin(ROOT / 'notes/work/WORK_W393.md'),
                                                inputs=jobs, proposal_cpu_s=360, continued=False))
    small = check_small()
    seal = compare(jobs, end)
    result = check_results(primary, seal)
    write(RESULTS / 'followup.json', dict(utc=utc(), combinatorial_toy_counts=small, **result))
    print(f'{utc()} follow-up checks finished', flush=True)


if __name__ == '__main__':
    environment(WORK / 'tmp')
    if len(sys.argv) > 1:
        compare_worker(Path(sys.argv[1]), float(sys.argv[2]))
    else:
        followup()
