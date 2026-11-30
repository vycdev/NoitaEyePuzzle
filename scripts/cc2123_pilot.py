"""Freeze and grade the synthetic crib-seeded repair chain pilot."""
from collections import deque
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from random import Random
import subprocess
import sys
from time import sleep
from urllib.request import urlopen

from cc2123_chain import SHEET_CPU, repair, try_read
from cc2123_common import (
    BUILD, ORDER, OUT, READER, ROOT, SHEETS, WORK, awake, begin, free_disk, launch, pin,
    prepare, python_worker, read, reap, seed, stamp, verify, write,
)
from cd2089_run import draw_cipher
from cz1759_model import prefix_lengths
from cz1759_sources import normalize
from dr2012_model import CELLS, LENGTHS, MIN_CORRECT, SPACE, corpus, encrypt, replay, shuffle_control, w4_control
from jl1966_cases import pattern, rotate
from nj1775_run import parse_body
from pl1988_model import Sheets
from sf2097_cases import full_shuffle
from sz1996_practice import digest

CG = ROOT / 'results/cribgate_2100_20261129'
LABELS = ('EN1', 'FI1', 'EN2', 'FI2')


def frame():
    item = next(x for x in read(READER / 'FREEZE.json')['inputs'] if '/forkdrift3_' in x['path'])
    return read(ROOT / verify(item)['path'])['geometry']['frame']


def books(root, ids, end):
    base = WORK/'sources'
    base.mkdir(exist_ok=True)
    assert len(ids) == len(set(ids)) == 4
    result = {}
    for label, title_id in zip(LABELS, ids, strict=True):
        prior = subprocess.run(['git', 'grep', '--threads=1', '-liE',
                                f'gutenberg.org/(ebooks|cache/epub)/{title_id}([^0-9]|$)', '--', 'notes/'],
                               capture_output=True, text=True, check=False, cwd=ROOT)
        assert prior.returncode == 1, f'Book {title_id} appeared in repository notes: {prior.stdout[:400]}'
        destination = base / f'pg{title_id}.txt'
        catalog = f'https://www.gutenberg.org/ebooks/{title_id}'
        directory = '/'.join(str(title_id)[:-1])
        archive = f'{directory}/{title_id}/{title_id}-0.txt'
        urls = [f'https://www.gutenberg.org/cache/epub/{title_id}/pg{title_id}.txt',
                f'https://mirrors.xmission.com/gutenberg/{archive}',
                f'https://mirrors.xmission.com/gutenberg/{archive.replace("-0.txt", "-8.txt")}',
                f'https://mirrors.xmission.com/gutenberg/{archive.replace("-0.txt", ".txt")}',
                f'https://mirror.aarnet.edu.au/pub/gutenberg/{archive}']
        url = urls[0]
        if not destination.exists():
            errors = []
            for url in urls:
                free_disk()
                try:
                    with urlopen(url, timeout=min(end-awake(), 20)) as connection:
                        content = connection.read(2_000_001)
                    assert 0 < len(content) <= 2_000_000
                    encoding = 'latin-1' if url.endswith('-8.txt') else 'utf-8-sig'
                    decoded = content.decode(encoding)
                    parse_body(decoded)
                except (OSError, ValueError, AssertionError) as error:
                    errors.append(f'{url}: {error}')
                    continue
                destination.write_text(decoded, encoding='utf-8')
                break
            else:
                raise RuntimeError(f'Public book {title_id} unavailable: {errors}')
        _, body = parse_body(destination.read_text(encoding='utf-8-sig'))
        # The same normalized bytes are used by the deckready corpus adapter.
        normalized = normalize(body)
        result[label] = dict(id=title_id, file=pin(destination), url=url, catalog=catalog, role=root,
                             normalized_sha256=sha256(normalized.encode()).hexdigest())
        assert len(corpus(destination, result[label]['normalized_sha256'])) > 10_000
    return result


def draw(book_specs, group, end):
    factory = Sheets(frame(), ())
    cases = {}
    for label, spec in book_specs.items():
        assert awake() < end
        tag = f'{group}/{label}'
        width = Random(seed(tag, 'frozen-width')).randint(8,16)
        raw = ROOT / verify(spec['file'])['path']
        middle = corpus(raw, spec['normalized_sha256'])

        def check():
            if awake() >= end:
                raise TimeoutError('Synthetic source generation reached the awake limit')

        plain, offsets, retry = factory.source(middle, tag, check)
        # Use the same independent reset, reader and legal space-move law as 2111.
        from unittest.mock import patch
        with patch('cd2089_run.check', check):
            key, glyphs, move_rejections = draw_cipher(plain, 'cc2123-v1', tag, width, align_glyph=False)
        assert key['advance'] == 1 and encrypt(key, plain) == glyphs
        assert all(a != b for row in glyphs for a,b in pairwise(row))
        assert prefix_lengths(glyphs) == factory.forks
        cases[f'{group}-{label}'] = dict(role='plant', key=key, glyphs=glyphs, plain=plain,
                                       source=dict(book=spec['id'], offsets=offsets,
                                                   attempts=retry, move_draws=move_rejections))
    return cases


def opening(case):
    return pattern([row[:30] for row in case['plain']], SPACE)[0]


def archived_w4():
    label = read(CG/'STAGE2.json')['results']['W4']['opaque']
    spec = read(CG/'P31_PACKETS.json')['packets'][label]
    packet = read(ROOT / verify(spec)['path'])
    return dict(role='W4', glyphs=packet['ciphertext'], crib=packet['pattern'], provenance=spec)


def plant_move(case):
    k = case['key']
    return rotate(dict(q=k['physical'], sites=k['sites'], separator_row=k['row'],plaintext=[]),
                  k['sites'][SPACE])['separator_row']


def export(cases, folder):
    jobs = {}
    for label, case in cases.items():
        ticket = f'{seed(folder.name, label, "ticket"):016x}'
        job = folder / ticket
        job.mkdir(parents=True, exist_ok=True)
        path = job/'packet.json'
        crib = case['crib'] if 'crib' in case else opening(case)
        write(path, dict(ticket=ticket, glyphs=case['glyphs'], crib=crib))
        jobs[label] = dict(packet=pin(path), answer_commitment=digest(case))
    return jobs


def grade(case, result, folder):
    output = result.get('legal_key')
    true = case['role'] == 'plant'
    named, read_success = 0, False
    if output:
        assert replay(output['key'], output['plaintext'], case['glyphs']) == LENGTHS
        if true:
            named = sum(a == b for left,right in zip(output['plaintext'],case['plain'],strict=True)
                        for a,b in zip(left,right,strict=True))
            read_success = named >= MIN_CORRECT and output['crib_matches']
    stat = dict(role=case['role'], status=result['status'], cpu_s=result.get('cpu_s',0),
                size_attempts=len(result.get('widths',{})), judged=len(result.get('judges', [])),
                repaired=len(result.get('repairs',[])), legal_key=bool(output), named=named if true else None,
                read=read_success, source=case.get('source'))
    if output:
        path = folder/'legal.json'
        write(path,output)
        stat['witness'] = pin(path)
    if true and not read_success:
        move = plant_move(case)
        width = sum(i != p for i,p in enumerate(move))
        moves = read(folder/f'moves-{width}.json') or []
        judged = result.get('judges',[])
        repairs = result.get('repairs',[])
        if output:
            miss = 'read failed'
        elif move not in moves:
            miss = 'move not proposed'
        elif not any(row['move'] == move for row in judged):
            miss = 'move not judged before cap'
        elif not any(row['move'] == move for row in repairs):
            miss = 'judge ranked another move higher'
        else:
            miss = 'repair stalled' if all(row['depth'] != CELLS for row in repairs if row['move']==move) else 'read failed'
        stat['miss'] = miss
    return stat


def stop(job):
    process = job[0]
    if process.returncode is None:
        process.terminate()
        try:
            process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def panel(end, book_specs):
    path = WORK/'pilot'
    cases = draw(book_specs,'fresh',end)
    parent = cases['fresh-EN1']
    cases['tree-shuffle'] = shuffle_control(parent,seed('pilot','shuffle')) | {'crib':opening(parent)}
    cases['W4'] = archived_w4()
    cases.update({name: read(SHEETS/f'{name}.json') | {'role':'plant'} for name in ORDER})
    jobs = export(cases,path)
    stamp('STAGE2_PACKETS',status='INPUTS_SEALED',jobs=jobs)
    pending = deque(jobs)
    active, receipts = {}, {}
    try:
        while pending or active:
            while pending and len(active)<2 and awake()<end:
                label = pending.popleft()
                wire = ROOT/verify(jobs[label]['packet'])['path']
                target = wire.parent
                active[label] = launch(python_worker('cc2123_chain.py',wire,target,end),target,'worker'), target
            if not active:
                break
            for label,(job,folder) in list(active.items()):
                observed = reap(job,end)
                if observed is None:
                    continue
                del active[label]
                if observed['returncode'] and awake()<end:
                    raise RuntimeError(job[2].read_text()[-2500:])
                result = folder/'result.json'
                receipts[label] = dict(worker=observed, partial=bool(observed['returncode']), result=pin(result) if result.exists() else None)
                print(label,read(result).get('status') if result.exists() else 'CLOCK_STOP',flush=True)
                write(OUT/'STAGE2_PROGRESS.json',receipts)
            if active:
                sleep(.2)
    finally:
        for job,_ in active.values():
            stop(job)
    stamp('STAGE2_SEAL', status='OUTPUTS_SEALED_BEFORE_FRESH_GRADING', receipts=receipts, unlaunched=list(pending))
    grader = path/'evaluator'
    grader.mkdir(exist_ok=True)
    rows = {}
    for label,case in cases.items():
        assert jobs[label]['answer_commitment'] == digest(case)
        write(grader/f'{label}.json',case)
        receipt = receipts.get(label,{})
        spec = receipt.get('result')
        data = read(ROOT/verify(spec)['path']) if spec else dict(status='UNLAUNCHED')
        rows[label] = grade(case,data,(ROOT/jobs[label]['packet']['path']).parent)
        if receipt.get('partial') or data['status'] in ('RUNNING','AWAKE_LIMIT'):
            rows[label]['status'] = 'AWAKE_LIMIT'
    fresh = [label for label in rows if label.startswith('fresh-')]
    opened = sum(rows[label]['read'] for label in ORDER)
    n_fresh = sum(rows[label]['read'] for label in fresh)
    complete = all(row['status'] not in ('AWAKE_LIMIT','UNLAUNCHED') for row in rows.values())
    legal_controls = [label for label in ('tree-shuffle','W4') if rows[label]['legal_key']]
    passed = complete and n_fresh>=3 and any(rows[label]['read'] for label in ('fresh-EN1','fresh-EN2')) and not legal_controls
    stamp('STAGE2',status='PASS' if passed else 'FAIL',rows=rows,opened_reads=opened,fresh_reads=n_fresh,
          legal_controls=legal_controls,complete=complete,cpu_s=sum(row['cpu_s'] for row in rows.values()))


def freeze_and_pilot(ids):
    assert read(OUT/'STAGE1.json')['branch']=='A'
    earlier = read(OUT/'STAGE2_START.json')
    end = earlier['deadline_awake'] if earlier else begin('STAGE2', 9600)
    if awake() >= end:
        raise TimeoutError('Stage 2 expired before the pilot could launch')
    prereg = read(OUT/'PREREG.json')
    for spec in prereg['stage1_sources']:
        verify(spec)
    assert all(row['true_input_exact_S']==0 for row in read(OUT/'STAGE0.json')['rows'].values())
    assert read(OUT/'STAGE1_PLANTED_AUDIT.json')['pinned_formula_accepts']==6
    smoke = WORK/'chain_smoke'
    smoke.mkdir(exist_ok=True)
    diagnostics = {}
    remaining_smoke = () if read(OUT/'STAGE2_SMOKE.json') else ('EN2', 'FI1')
    for tag in remaining_smoke:
        case = read(SHEETS/f'{tag}.json') | {'ticket':f'smoke-{tag}', 'role':'plant'}
        case['crib'] = opening(case)
        key = case['key']
        rot = rotate(dict(q=key['physical'], sites=key['sites'], separator_row=key['row'], plaintext=[]),
                     key['sites'][SPACE])
        result = repair(case,smoke,f'known-{tag}',rot['q'],rot['separator_row'],3,end)
        assert result['score']==0 and result['depth']==CELLS
        witness, cost = try_read(case,smoke,result,rot['separator_row'],60,end)
        assert witness['bodies']==9 and witness['crib_matches']
        diagnostics[tag] = dict(score=0, bodies=9, repair_cpu_s=result['cpu_s'], naming_cpu_s=cost)
    if diagnostics:
        stamp('STAGE2_SMOKE',status='PASS',checks=diagnostics)
    specs = books('pilot',ids,end)
    files = [pin(ROOT/'scripts'/name) for name in ('cc2123_chain.py','cc2123_pilot.py','cc2123_namer.cpp','cc2123_baseline.py')]
    files.extend(pin(path) for path in sorted(BUILD.iterdir()) if path.is_file())
    stamp('CC2123_FREEZE',status='FROZEN_BEFORE_FRESH_DRAW',book_specs=specs,build=files,protocol=prereg['stage2'],
          parameter_note='125 CPU seconds per width and up to two thousand rows. When the first pass yields no proposal, unresolved widths can use another capped opening call. K24 short repair runs up to seven seconds per move and exact S ranks each result. Top three share the remaining CPU. A full legal read can end the search. Co2012 namer is supplied the unlabelled repaired structure.',
          sheet_cpu_s=SHEET_CPU, known_twin_exact_S=6, opening_toy_oracles=12)
    panel(end,specs)


def seal_p39(ids):
    assert read(OUT/'STAGE2.json')['status']=='PASS'
    end = begin('P39_SEAL',300)
    freeze = read(OUT/'CC2123_FREEZE.json')
    for spec in freeze['build']:
        verify(spec)
    specs = books('P39',ids,end)
    assert set(ids).isdisjoint(row['id'] for row in freeze['book_specs'].values())
    stamp('P39_PROTOCOL',status='PREREGISTERED_BEFORE_GENERATION',books=specs,chain=pin(OUT/'CC2123_FREEZE.json'),
          roots='fresh deterministic P39 roots, different book IDs from pilot',
          success='At least three of four exact replay keys with at least 1007 names correct, certified differences and one English read. Matched controls must yield no readable text. Any capped control is unresolved.',
          controls=['W4','tree-shuffle','glyph-shuffle'],run='SEALED ONLY',cpu_s_per_sheet=SHEET_CPU)
    path = WORK/'P39'
    cases = draw(specs,'P39',end)
    a,b,c = (cases[f'P39-{label}'] for label in ('EN1','EN2','FI1'))
    check = lambda: awake() < end or sys.exit('P39 generation clock')
    cases['W4'] = w4_control(a,seed('P39','W4'),check) | {'crib':opening(a)}
    cases['tree-shuffle'] = shuffle_control(b,seed('P39','tree-shuffle')) | {'crib':opening(b)}
    cases['glyph-shuffle'] = dict(role='glyph-shuffle', glyphs=full_shuffle(c['glyphs'],'cc2123-v1','P39'),crib=opening(c))
    jobs = export(cases,path)
    grader = path/'evaluator'
    grader.mkdir(mode=0o700)
    for label,case in cases.items():
        dest = grader / f'{label}.json'
        write(dest,case)
        dest.chmod(0o600)
    stamp('P39_PACKETS',status='SEALED_UNRUN',jobs=jobs,
          eye_price=dict(cpu_s=SHEET_CPU,minimum_single_sheet_awake_s_at_full_cpu=SHEET_CPU,
                         actual_input_uses=0,precondition='Owner-authorized frozen screen and separate fresh recovery gate'))


if __name__ == '__main__':
    prepare()
    mode,*ids = sys.argv[1:]
    (seal_p39 if mode=='seal-p39' else freeze_and_pilot)(list(map(int,ids)))
