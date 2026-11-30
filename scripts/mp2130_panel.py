"""Seal solver packets and grade the opened and fresh synthetic panels."""
from hashlib import sha256
from importlib.metadata import version
from time import sleep
import subprocess
import sys
from urllib.request import urlopen
from unittest.mock import patch

import cc2123_pilot as pilot
from cc2123_chain import SHEET_CPU
from cc2123_common import launch, python_worker, reap, stop
from dr2012_model import CELLS, MIN_CORRECT, corpus, shuffle_control, w4_control
from ft1578_runtime import environment, interruptible
from mp2130_diagnose import aligned_truth
from mp2130_run import MISSES, OLD, OUT, ROOT, WORK, archived, awake, begin, free_disk, pin, read, stamp, verify, write
from sf2097_cases import full_shuffle

OPENED = ('FI2', 'fresh-FI1', 'fresh-EN2', 'EN2', 'FI1', 'FI3', 'fresh-EN1', 'fresh-FI2', 'EN1', 'EN3')
CONTROLS = ('tree-shuffle', 'W4')


def proposal_pair(inputs, end, branch):
    jobs, finished = {}, {}
    try:
        for label,(source,folder) in inputs.items():
            if awake() >= end:
                break
            argv = python_worker('mp2130_engine.py','propose',source,folder,end,branch)
            jobs[label] = launch(argv,folder,'proposer')
        while jobs:
            for label,job in list(jobs.items()):
                receipt = reap(job,end)
                if receipt is None:
                    continue
                del jobs[label]
                if receipt['returncode'] and awake() < end:
                    raise RuntimeError(job[2].read_text()[-3000:])
                if receipt['returncode'] == 0:
                    finished[label] = receipt['cpu_s']
            if jobs:
                sleep(.2)
    finally:
        for job in jobs.values():
            stop(job)
    return finished


def solve_pair(inputs,end,branch,judge_steps,judge_pipeline):
    costs = proposal_pair(inputs,end,branch)
    pipeline = {label:judge_steps(read(source),folder,end,read(folder/'proposals.json'),proposal_cpu=costs[label])
                for label,(source,folder) in inputs.items() if label in costs}
    judge_pipeline(pipeline,end)
    return costs


def opened_panel(end, branch, judge_steps, judge_pipeline):
    jobs = read(OLD/'STAGE2_PACKETS.json')['jobs']
    receipts, rows = {}, {}
    for index in range(0,len(OPENED),2):
        if awake() >= end - 1:
            break
        inputs = {}
        for label in OPENED[index:index+2]:
            source = ROOT/verify(jobs[label]['packet'])['path']
            folder = WORK/'development'/label
            folder.mkdir(parents=True, exist_ok=True)
            inputs[label] = source,folder
        costs = solve_pair(inputs,end,branch,judge_steps,judge_pipeline)
        for label,(source,folder) in inputs.items():
            if label not in costs:
                continue
            result = read(folder/'result.json')
            receipts[label] = dict(input=pin(source), output=pin(folder/'result.json'),
                                   digest=jobs[label]['answer_commitment'])
            _, answer = archived(label)
            rows[label] = grade(answer,result,folder,threshold=MIN_CORRECT)
            if result['status']=='RUNNING':
                rows[label]['status'] = 'AWAKE_LIMIT'
            stamp('STAGE2_PROGRESS', status='RUNNING', last=label, rows=rows, receipts=receipts)
    return rows, receipts


def grade(answer, result, folder, threshold):
    stats = pilot.grade(answer, result, folder)
    output = result.get('legal_key')
    stats['read'] = bool(output and output['crib_matches'] and (stats['named'] or 0) >= threshold)
    stats['reencrypted_bodies'] = 9 if output else 0
    stats['verbatim'] = stats['read'] and stats['named'] == CELLS
    stats['width_statuses'] = {str(width): row['status'] for width,row in result.get('widths',{}).items()}
    stats['proposal_cpu_s'] = result.get('proposal_cpu_s')
    stats['judge_cpu_s'] = sum(row['cpu_s'] for row in result.get('judges', []))
    stats['repair_cpu_s'] = sum(row['cpu_s'] for row in result.get('repairs', []))
    stats['proposals'] = sum(row.get('count', 0) for row in result.get('widths', {}).values())
    stats['best_depth'] = max((row['depth'] for row in result.get('judges', [])+result.get('repairs', [])), default=0)
    if answer['role'] == 'plant':
        planted = pilot.plant_move(answer)
        size = sum(i != card for i,card in enumerate(planted))
        stats['true_size'] = size
        stats['true_size_status'] = stats['width_statuses'].get(str(size), 'NOT_RUN')
        moves = read(folder/f'moves-{size}.json') or []
        stats['true_move_proposed'] = planted in moves
        ranking = sorted(result['judges'], key=lambda row: (row['exact_S'], row['width'], row['move']))
        stats['true_judge_rank'] = next((i for i,row in enumerate(ranking,1) if row['move']==planted), None)
        if not stats['read']:
            if output:
                stats['miss'] = 'read failed'
            elif stats['true_size_status'] in ('UNKNOWN', 'NOT_RUN'):
                stats['miss'] = 'size unresolved'
            elif not stats['true_move_proposed']:
                stats['miss'] = 'move not proposed'
            elif stats['true_judge_rank'] is None:
                stats['miss'] = 'move not judged before cap'
            elif stats['true_judge_rank'] > 3:
                stats['miss'] = 'judge wrong'
            elif stats['best_depth'] < CELLS:
                stats['miss'] = 'repair stalled'
            else:
                stats['miss'] = 'read failed'
    return stats


def stage2():
    from mp2130_engine import CONFIG, audit_plant, audit_toys, judge_steps, judge_pipeline

    diagnosis = read(OUT/'STAGE1.json')
    assert diagnosis is not None
    branch = diagnosis['branch']
    start = read(OUT/'STAGE2_START.json')
    end = start['deadline_awake'] if start else begin(2, 5400)
    frozen = [verify(row) for row in read(OLD/'CC2123_FREEZE.json')['build']]
    frozen += [verify(row) for row in read(OLD/'PREREG.json')['stage1_sources']]
    freeze = dict(solver='cc2130-v1', branch=branch, config=CONFIG,
                  python=sys.version.split()[0], python_sat=version('python-sat'),
                  prereg=pin(OUT/'PREREG.json'), frozen_2123=frozen,
                  source=[pin(path) for path in sorted((ROOT/'scripts').glob('mp2130_*.py'))
                          if path.stem not in ('mp2130_ledger','mp2130_report')])
    stamp('CC2130_FREEZE', status='FROZEN_BEFORE_DEVELOPMENT', **freeze)
    toys = audit_toys(branch, end)
    plants = {}
    for label in OPENED:
        packet, answer = archived(label)
        plants[label] = audit_plant(packet, aligned_truth(answer, packet), branch, end)
    stamp('STAGE2_CHECKS', status='PASS', branch=branch, toys=toys, planted_assignments=plants)
    rows, receipts = opened_panel(end, branch, judge_steps, judge_pipeline)
    reads = sum(row['read'] for row in rows.values())
    rescued = sum(rows.get(label,{}).get('read',False) for label in MISSES)
    retained = sum(rows.get(label,{}).get('read',False) for label in OPENED if label not in MISSES)
    completed = len(rows) == len(OPENED) and not any(row['status']=='AWAKE_LIMIT' for row in rows.values())
    passed = completed and reads >= 7 and rescued >= 2 and retained == 5
    stamp('STAGE2', status='PASS' if passed else 'FAIL', branch=branch, complete=completed,
          reads=reads, verbatim=sum(row['verbatim'] for row in rows.values()),
          rescued=rescued, retained=retained, rows=rows, receipts=receipts,
          cpu_s=round(sum(row['cpu_s'] for row in rows.values()),6),
          missing=[label for label in OPENED if label not in rows])


def fetch_books(ids, role, end):
    from cz1759_sources import normalize
    from nj1775_run import parse_body

    assert len(set(ids)) == 4
    root = WORK/'sources'
    root.mkdir(exist_ok=True)
    specs = {}
    for label, identity in zip(pilot.LABELS, ids, strict=True):
        prior = subprocess.run(['git','grep','--threads=1','-liE',
                                f'(gutenberg.org/(ebooks|cache/epub)/|pg){identity}([^0-9]|$)',
                                '--','notes/',':(exclude,icase,glob)**/*cribtriage*',
                                ':(exclude,icase,glob)**/*corpustree*'], cwd=ROOT, capture_output=True, text=True)
        assert prior.returncode == 1, f'Book {identity} already recorded or check failed: {prior.stdout[:400]}'
        catalog = f'https://www.gutenberg.org/ebooks/{identity}'
        directory = '/'.join(str(identity)[:-1])
        archive = f'{directory}/{identity}/{identity}'
        urls = [f'https://www.gutenberg.org/cache/epub/{identity}/pg{identity}.txt',
                *(f'https://mirrors.xmission.com/gutenberg/{archive}{suffix}.txt' for suffix in ('-0', '-8', ''))]
        path = root/f'pg{identity}.txt'
        errors = []
        for url in urls:
            if awake() >= end:
                raise TimeoutError('Public source download reached stage clock')
            free_disk()
            try:
                with urlopen(url, timeout=min(20,end-awake())) as response:
                    content = response.read(2_000_001)
                assert 0 < len(content) <= 2_000_000
                text = content.decode('latin-1' if url.endswith('-8.txt') else 'utf-8-sig')
                _, body = parse_body(text)
            except (ValueError,OSError,AssertionError) as error:
                errors.append(f'{url}: {error}')
                continue
            path.write_text(text, encoding='utf-8')
            break
        else:
            raise RuntimeError(f'Public book {identity} unavailable: {errors}')
        normalized = sha256(normalize(body).encode()).hexdigest()
        assert len(corpus(path,normalized)) > 10000
        specs[label] = dict(id=identity, file=pin(path), url=url, catalog=catalog,
                            normalized_sha256=normalized, role=role)
    return specs


def check_freeze():
    freeze = read(OUT/'CC2130_FREEZE.json')
    for row in freeze['source'] + freeze['frozen_2123'] + [freeze['prereg']]:
        verify(row)
    return freeze


def seal_inputs(answers, path):
    packets = pilot.export(answers,path)
    evaluator = path/'evaluator'
    evaluator.mkdir(mode=0o700, exist_ok=True)
    for label, answer in answers.items():
        dest = evaluator/f'{label}.json'
        write(dest,answer)
        dest.chmod(0o600)
    return packets


def stage3(ids):
    from mp2130_engine import judge_steps, judge_pipeline

    assert read(OUT/'STAGE2.json')['status'] == 'PASS'
    branch = check_freeze()['branch']
    end = begin(3, 14400)
    books = fetch_books(ids, 'mp2130 pilot', end)
    stamp('STAGE3_PROTOCOL', status='FROZEN_BEFORE_FRESH_DRAW', books=books,
          rules=read(OUT/'PREREG.json')['fresh'], chain=pin(OUT/'CC2130_FREEZE.json'))
    group = 'mp2130-fresh'
    answers = pilot.draw(books,group,end)
    parent = answers[f'{group}-EN1']
    answers['tree-shuffle'] = shuffle_control(parent,pilot.seed(group,'tree-shuffle')) | {'crib':pilot.opening(parent)}
    answers['W4'] = pilot.archived_w4()
    path = WORK/'fresh'
    packets = seal_inputs(answers,path)
    stamp('STAGE3_PACKETS', status='INPUTS_SEALED', packets=packets)
    del answers, parent
    receipts = {}
    order = ('tree-shuffle',f'{group}-EN1','W4',f'{group}-FI1',f'{group}-EN2',f'{group}-FI2')
    for index in range(0,len(order),2):
        if awake() >= end - 1:
            break
        inputs = {}
        for label in order[index:index+2]:
            src = ROOT/verify(packets[label]['packet'])['path']
            inputs[label] = src,src.parent
        costs = solve_pair(inputs,end,branch,judge_steps,judge_pipeline)
        for label in costs:
            receipts[label] = pin(inputs[label][1]/'result.json')
        stamp('STAGE3_PROGRESS', status='RUNNING', last_pair=order[index:index+2], receipts=receipts)
    stamp('STAGE3_SEAL', status='OUTPUTS_SEALED_BEFORE_REVEAL', receipts=receipts,
          unlaunched=[label for label in packets if label not in receipts])
    rows = {}
    for label, spec in receipts.items():
        answer = read(path/'evaluator'/f'{label}.json')
        assert pilot.digest(answer) == packets[label]['answer_commitment']
        output = ROOT/verify(spec)['path']
        result = read(output)
        rows[label] = grade(answer,result,output.parent,threshold=MIN_CORRECT)
        if result['status']=='RUNNING':
            rows[label]['status'] = 'AWAKE_LIMIT'
    successes = sum(row['read'] for label,row in rows.items() if label.startswith(group+'-'))
    english = any(row['read'] for label,row in rows.items() if label.startswith(group+'-EN'))
    legal_controls = [label for label in CONTROLS if rows.get(label,{}).get('legal_key')]
    complete = len(rows) == 6 and not any(row['status']=='AWAKE_LIMIT' for row in rows.values())
    stamp('STAGE3', status='PASS' if complete and successes >= 3 and english and not legal_controls else 'FAIL',
          branch=branch, complete=complete, successes=successes, english=english, legal_controls=legal_controls,
          cpu_s=round(sum(row['cpu_s'] for row in rows.values()),6), rows=rows)


def seal_p40(ids):
    assert read(OUT/'STAGE3.json')['status'] == 'PASS'
    check_freeze()
    end = begin(4,300)
    prior = read(OUT/'STAGE3_PROTOCOL.json')['books']
    assert set(ids).isdisjoint(row['id'] for row in prior.values())
    books = fetch_books(ids,'P40',end)
    stage3 = read(OUT/'STAGE3.json')
    stamp('P40_PROTOCOL', status='PREREGISTERED_BEFORE_DRAW', books=books, chain=pin(OUT/'CC2130_FREEZE.json'),
          pilot=pin(OUT/'STAGE3.json'), minimum_reads=3, minimum_names=1007, one_english=True, reencryptions=9,
          controls=['W4','tree-shuffle','glyph-shuffle'], control_rule='No readable text or full legal key; capped search remains unresolved.',
          cpu_s_per_sheet=SHEET_CPU, run='SEALED ONLY')
    answers = pilot.draw(books,'P40',end)
    a,b,c = (answers['P40-'+label] for label in ('EN1','EN2','FI1'))

    def check():
        if awake() >= end:
            raise TimeoutError('P40 draw reached awake limit')

    answers['W4'] = w4_control(a,pilot.seed('P40','W4'),check) | {'crib':pilot.opening(a)}
    answers['tree-shuffle'] = shuffle_control(b,pilot.seed('P40','tree-shuffle')) | {'crib':pilot.opening(b)}
    answers['glyph-shuffle'] = dict(role='glyph-shuffle',glyphs=full_shuffle(c['glyphs'],'P40','glyph-shuffle'),crib=pilot.opening(c))
    packets = seal_inputs(answers,WORK/'P40')
    stamp('P40_PACKETS', status='SEALED_UNRUN', packets=packets, estimated_eye_chain_cpu_s=SHEET_CPU,
          pilot_plant_cpu_s=sorted(row['cpu_s'] for row in stage3['rows'].values() if row['role']=='plant'),
          estimated_eye_total_cpu='Frozen 30-cell screen cost plus up to 2,400 CPU seconds for one survivor sheet.',
          eye_runs=0)


if __name__ == '__main__':
    environment(WORK/'tmp')
    interruptible()
    mode, *arguments = sys.argv[1:]
    if mode == 'develop':
        stage2()
    elif mode == 'fresh':
        stage3(list(map(int,arguments)))
    elif mode == 'seal-p40':
        seal_p40(list(map(int,arguments)))
    else:
        raise ValueError(mode)
