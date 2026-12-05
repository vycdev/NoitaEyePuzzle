"""Match the initial witness and random stream across each eligible plant/Euler pair."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import os
from pathlib import Path
import signal
import subprocess
import sys
from time import process_time

from audit import check_twin, independent_replay
from cohort import RESULTS, START, WORK
from diagnose import single_offer
from ft1578_runtime import awake, environment, pin, read, verify, write
from jl1966_cases import pattern
from run import WIDTHS, utc
from schedule import continuation, forward_wire
from verify_run import json_lines, native_audit


def first_offer(ticket):
    path = WORK/'tickets'/ticket/'early'/'events.jsonl'
    return next(event for event in json_lines(path) if event['kind'] == 'move')


def crossover_jobs(grades):
    groups = {}
    for ticket, row in grades.items():
        groups.setdefault(row['group'], {})[row['arm']] = ticket, row['early']
    jobs = []
    for group, family in sorted(groups.items()):
        plant, score = family['plant']
        euler, twin = family['euler']
        if not (score['qualified'] and score['selected_at'] == 1 and twin['proposed']):
            continue
        a, b = first_offer(plant), first_offer(euler)
        fields = ('move', 'witness_deck', 'witness_sites')
        if any(a[field] != b[field] for field in fields):
            continue
        jobs.append((group, plant, euler, a))
    return jobs


def worker(folder, deadline):
    packet, starter = (read(folder / name) for name in ('packet.json', 'starter.json'))
    assert forward_wire(starter['deck'], starter['move'], starter['witness_sites'], packet['crib']) == [
        body[:30] for body in packet['glyphs']]
    started = process_time()
    result = continuation(packet, folder/'run', single_offer(starter), deadline, 118., 'early')
    cpu = process_time()-started-result['host_cpu_s']+result['measured_cpu_s']
    write(folder/'cpu.json', dict(charged_cpu_s=cpu, utc=utc()))


def launch_job(folder, deadline):
    timeout = min(360., deadline-awake())
    if timeout <= 0.:
        return 'DEADLINE'
    command = [sys.executable, '-B', __file__, 'worker', str(folder), str(awake()+timeout)]
    with (folder/'worker.log').open('w') as stream:
        process = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            rc = process.wait(timeout=timeout+1.)
        except subprocess.TimeoutExpired:
            return 'DEADLINE'
        finally:
            if process.returncode is None:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
    return 'COMPLETE' if rc == 0 else f'WORKER_EXIT_{rc}'


def grade(job, truth, arm, folder, receipt):
    for pin_data in receipt['files']:
        verify(pin_data)
    if receipt['status'] != 'COMPLETE':
        return dict(status=receipt['status'], selected=False)
    packet = read(folder/'packet.json')
    starter = read(folder/'starter.json')
    result = read(folder/'run'/'audit.json')
    score_checks, _ = native_audit(result, folder/'run', packet, [starter])
    selected = result.get('legal_key')
    cpu = read(folder/'cpu.json')['charged_cpu_s']
    read_grade = dict(status=result['status'], selected=bool(selected), cpu_s=cpu,
                      within_budget=cpu <= 120., score_checks=score_checks,
                      best_depth=max((r['depth'] for r in result['judges']+result['repairs']), default=0))
    if selected:
        key, text = selected['key'], selected['plaintext']
        assert independent_replay(key, text, packet['glyphs'], WIDTHS) == 1027
        crib_ok = pattern([body[:30] for body in text], 26)[0] == packet['crib']
        read_grade.update(crib=crib_ok, replayed=1027,
                          text=[''.join('abcdefghijklmnopqrstuvwxyz '[a] for a in b) for b in text])
        if arm == 'plant':
            plant = truth[job[1]]
            assert independent_replay(plant['key'], plant['plain'], packet['glyphs'], WIDTHS) == 1027
            correct = sum(a == b for x, y in zip(plant['plain'], text, strict=True)
                          for a, b in zip(x, y, strict=True))
            read_grade.update(correct=correct, qualified=cpu <= 120. and crib_ok and correct >= 1007)
    return read_grade


def main():
    environment(WORK/'tmp')
    grades = read(RESULTS/'grades.json')['grades']
    jobs = crossover_jobs(grades)
    if len(jobs) < 3:
        write(RESULTS/'crossover.json', dict(utc=utc(), status='CONDITION_NOT_MET', eligible=len(jobs)))
        return
    root = WORK/'crossover'
    folders = {}
    for group, plant, euler, candidate in jobs:
        plant_wire, euler_wire = (read(WORK/'tickets'/name/'packet.json') for name in (plant, euler))
        assert plant_wire['crib'] == euler_wire['crib']
        check_twin(plant_wire['glyphs'], euler_wire['glyphs'])
        for arm, packet in (('plant', plant_wire), ('euler', euler_wire)):
            folder = root/f'{group}-{arm}'
            folder.mkdir(parents=True)
            folders[group, arm] = folder
            write(folder/'packet.json', packet | {'ticket':plant})
            write(folder/'starter.json', candidate)
    elapsed = (datetime.fromisoformat(utc())-datetime.fromisoformat(START)).total_seconds()
    deadline = awake()+9900-elapsed
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = {key:pool.submit(launch_job, folder, deadline) for key, folder in folders.items()}
        statuses = {key:future.result() for key, future in futures.items()}
    seals = {key:dict(status=statuses[key], files=[pin(p) for p in sorted(folder.rglob('*')) if p.is_file()])
             for key, folder in folders.items()}
    write(RESULTS/'crossover_seal.json', dict(utc=utc(), arms={f'{g}-{a}':r for (g,a),r in seals.items()}))
    truth = read(WORK/'reveal.json')['truth']
    rows = {}
    for job in jobs:
        group = job[0]
        arms = ('plant', 'euler')
        rows[group] = {arm:grade(job, truth, arm, folders[group,arm], seals[group,arm]) for arm in arms}
        launch_files = [folders[group,arm]/'run'/'judge-0000.in' for arm in arms]
        if all(path.exists() for path in launch_files):
            first, second = [path.read_text().splitlines() for path in launch_files]
            # Header ranks 0–3 carry mode, advance, seed and allowance. The last field is the deadline.
            assert first[0].split()[:4] == second[0].split()[:4]
            assert first[1] == second[1] and first[-3:] == second[-3:]
            rows[group]['paired_start_replayed'] = True
    write(RESULTS/'crossover.json', dict(utc=utc(), status='GRADED', eligible=len(jobs), rows=rows))
    print(f'{utc()} shared-starter/seed crossover done on {len(jobs)} pairs', flush=True)


if __name__ == '__main__':
    if len(sys.argv) > 1:
        _, mode, directory, finish = sys.argv
        assert mode == 'worker'
        worker(Path(directory), float(finish))
    else:
        main()
