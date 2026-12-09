"""Matched delayed-order conversion on additional width-nine source draws."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from itertools import pairwise
import os
from pathlib import Path
import signal
import subprocess
import sys
from time import process_time
from unittest.mock import patch

from cc2123_chain import JUDGE_CPU
from dr2012_model import SPACE
from experiment import STRATA, occupied_offsets, seal
from ft1578_runtime import ROOT, awake, environment, pin, read, verify, write
from jl1966_cases import pattern
import packets
from pl1988_model import Sheets, seed
from run import gauged_move, utc
from sz1996_practice import digest
from verify import audit_first, audit_order, audit_short, check_arcs, grade_selected, validate_seal, verify_full
from worker import (CONTINUATION_LAUNCH, MODES, PROPOSAL_CAP, RESULTS, WORK, ShortFirst,
                    first_offer, json_lines, tape)

NAMESPACE = 'W431/20261209/late-conversion-v1'
FOLDER = WORK / 'conversion'
WALL_LIMIT = '2026-12-09T19:37:00Z'
WIDTH = 9


def make_inputs(end):
    reservations = read(RESULTS / 'reservations.json')
    intake = read(RESULTS / 'conversion_admission_attempt1.json')
    old = reservations['fresh'] + [w for stage in reservations['prior'].values() for w in stage]
    runos = packets.runos()
    by_rune = dict(runos)
    fragments = [digest(list(by_rune[roman][lo:hi])) for roman, lo, hi in old]
    factory = Sheets(read(packets.FRAME)['geometry']['frame'], fragments)
    assert len(factory.known_fragments) == len(old) == 280
    inputs, truth = {}, {}
    admission_failures = {}

    def check_deadline():
        if awake() >= end:
            raise TimeoutError('Conversion admission deadline')

    for i, (start, stop) in enumerate(STRATA, 1):
        if intake and i == intake['failed_stratum']:
            admission_failures[i] = intake['reason']
            continue
        group = runos[start:stop]
        label = f'{NAMESPACE}/cohort/{i}'
        occupied = occupied_offsets(group, old)
        try:
            text, source = packets.draw_source(factory, group, occupied, f'{label}/plant', True, end)
        except RuntimeError as error:
            if not str(error).endswith('exhausted the fixed source admission menu'):
                raise
            admission_failures[i] = str(error)
            continue
        for attempt in range(1, 129):
            with patch('cd2089_run.check', check_deadline):
                key, raw, move_draws = packets.draw_cipher(text, NAMESPACE, f'{label}/key/{attempt}', WIDTH,
                                                            align_glyph=False)
            glyphs, key, first = packets.rename_wire(raw, key)
            if packets.frame_ok(glyphs):
                break
        else:
            raise RuntimeError(f'{label}: full inventory/framing admission failed')
        euler, draws = packets.euler_sheet(glyphs, label)
        head = pattern([row[:30] for row in text], SPACE)[0]
        ticket = f'{seed(f"{label}/ticket"):064x}'[:16]
        box = FOLDER / 'proposals' / ticket
        box.mkdir(parents=True)
        packet = dict(ticket=ticket, glyphs=glyphs, crib=head)
        path = box / 'packet.json'
        write(path, packet)
        if i == 1 and intake:
            verify(intake['earlier_packet'], path)
        twin = packet | {'glyphs': euler}
        answer = dict(role='plant', group=i, key=key, plain=text, twin=twin, source=source, key_attempt=attempt,
                      label_before_rename=first, legal_move_draws=move_draws, euler_draws=draws)
        truth[ticket] = answer
        inputs[ticket] = dict(packet=pin(path), answer_commitment=digest(answer))
    current = [window for answer in truth.values() for window in answer['source']['windows']]
    all_windows = sorted(old + current)
    assert len(current) == 14 * len(truth) and len(factory.known_fragments) == 280 + len(current)
    assert all(a[0] != b[0] or a[2] <= b[1] for a, b in pairwise(all_windows))
    write(RESULTS / 'conversion_inputs.json', dict(inputs=inputs, fresh_windows=current,
                                                  admission_failures=admission_failures))
    return inputs, truth


def supervise(action, jobs, end):
    def run(folder):
        command = [sys.executable, '-B', __file__, action, str(folder), str(end)]
        with (folder / 'worker.log').open('w') as stream:
            proc = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)
            try:
                while awake() < end:
                    try:
                        code = proc.wait(timeout=min(20., max(.1, end-awake())))
                        print(f'{utc()} conversion {action} {folder.name} rc={code}', flush=True)
                        return None if code == 0 else f'WORKER_EXIT_{code}'
                    except subprocess.TimeoutExpired:
                        continue
                return 'DEADLINE'
            finally:
                if proc.poll() is None:
                    os.killpg(proc.pid, signal.SIGKILL)
                    proc.wait()

    with ThreadPoolExecutor(max_workers=2) as pool:
        return {box.name: error for box, error in zip(jobs, pool.map(run, jobs), strict=True) if error}


def continue_pair(folder, end):
    packet = read(folder / 'packet.json')
    menu = read(folder / 'moves.json')
    build = read(folder / 'build.json')
    for mode in MODES:
        box = folder / mode
        box.mkdir()
        if mode == 'first_offer':
            result = first_offer(packet, box, end, build, menu)
        else:
            result = ShortFirst(packet, box, end, CONTINUATION_LAUNCH).run(menu, JUDGE_CPU, True)
        write(box / 'summary.json', result)
        print(f'{utc()} {folder.name} {mode} {result["cpu_s"]:.2f} CPU s', flush=True)


def main():
    started = process_time()
    seconds = (datetime.fromisoformat(WALL_LIMIT) - datetime.fromisoformat(utc())).total_seconds()
    end = awake() + seconds
    assert seconds > 300 and not FOLDER.exists()
    main_grades = read(RESULTS / 'grades.json')['cases']
    assert sum(row.get('generating', 0) not in (None, 0, 1) for row in main_grades.values()) <= 1
    protocol = RESULTS / 'conversion_protocol.md'
    note = (ROOT / 'notes/work/WORK_W431.md').read_text()
    protocol.write_text(note[note.index('### Follow-up C'):note.index('## What was run')])
    write(RESULTS / 'conversion_freeze.json', dict(utc=utc(), protocol=pin(protocol), width=WIDTH,
        namespace=NAMESPACE, code=[pin(Path(__file__)), pin(Path(__file__).with_name('verify.py'))],
        main_pins=[pin(RESULTS / name) for name in ('freeze.json', 'main_seal.json', 'reservations.json')],
        admission_recovery=pin(RESULTS / 'conversion_admission_attempt1.json')
        if (RESULTS / 'conversion_admission_attempt1.json').exists() else None))
    inputs, truth = make_inputs(end)
    tapes = [FOLDER / 'proposals' / ticket for ticket in inputs]
    failures = supervise('propose', tapes, end)
    tape_seal = seal('conversion_tape', tapes, failures)
    rows = {}
    jobs = []
    opening_cells = 0
    for box in tapes:
        ticket = box.name
        answer = truth[ticket]
        packet = read(box / 'packet.json')
        assert digest(answer) == inputs[ticket]['answer_commitment']
        assert verify_full(answer['key'], answer['plain'], packet)
        proposal = read(box / 'proposal.json')
        row = rows[ticket] = dict(group=answer['group'], proposal=proposal, failure=failures.get(ticket))
        if row['failure'] or proposal is None:
            continue
        actual = gauged_move(answer['key'])
        order = audit_order(box, packet, proposal)
        moves = order['moves']
        opening_cells += sum(check_arcs(packet, move) for move in moves)
        real = next((move for move in moves if move['move'] == actual), None)
        row['natural_rank'] = None if real is None else real['index']
        eligible = (len(moves) >= 10 and real is not None and proposal['total_cpu_s'] <= PROPOSAL_CAP
                    and proposal['status'] in {'CPU_CAP', 'COVERED_16', 'EXHAUSTED'})
        row['eligible'] = eligible
        if not eligible or len(jobs) >= 4:
            continue
        menu = [move for move in moves if move != real][:9] + [real]
        build = json_lines(box / 'events.jsonl')[0]
        row['controlled_order'] = [move['index'] for move in menu]
        for role, wire in (('plant', packet), ('euler', answer['twin'])):
            job = FOLDER / 'continuation' / digest([ticket, role])[:16]
            job.mkdir(parents=True)
            write(job / 'packet.json', wire)
            write(job / 'moves.json', menu)
            write(job / 'build.json', build)
            jobs.append((job, ticket, role))
    boxes = [job for job, _, _ in jobs]
    continuation_failures = supervise('continue', boxes, end)
    full_seal = seal('conversion_continuation', boxes, continuation_failures)
    reveal = dict(conversion_tape_seal=pin(tape_seal), conversion_continuation_seal=pin(full_seal))
    validate_seal(reveal, 'conversion_tape')
    validate_seal(reveal, 'conversion_continuation')
    write(FOLDER / 'reveal.json', dict(utc=utc(), seals=reveal, truth=truth))
    for job, ticket, role in jobs:
        row = rows[ticket]
        result = row[role] = dict(failure=continuation_failures.get(job.name))
        if result['failure']:
            continue
        menu = read(job / 'moves.json')
        packet = read(job / 'packet.json')
        assert row['controlled_order'] == [m['index'] for m in menu]
        assert menu[-1]['move'] == gauged_move(truth[ticket]['key'])
        opening_cells += sum(check_arcs(packet, move) for move in menu)
        if role == 'euler':
            original = read(FOLDER / 'proposals' / ticket / 'packet.json')
            assert original['ticket'] == packet['ticket'] and original['crib'] == packet['crib']
            assert packets.frame_ok(packet['glyphs'])
            for body, twin in zip(original['glyphs'], packet['glyphs'], strict=True):
                assert body[:30] == twin[:30] and body[-1] == twin[-1] and body != twin
                assert Counter(pairwise(body)) == Counter(pairwise(twin))
        for mode in MODES:
            arm = job / mode
            output = read(arm / 'summary.json')
            audit = (audit_first(arm, packet, menu, output) if mode == 'first_offer' else
                     audit_short(packet, menu, output, CONTINUATION_LAUNCH, JUDGE_CPU, True))
            result[mode] = audit | grade_selected(output, packet, truth[ticket] | {'role': role}, row['proposal'])
            if mode == 'first_offer':
                result[mode]['attempts'] = output['attempts']
            result[mode]['generating_judged'] = menu[-1]['index'] in audit['judged']
            result[mode]['generating_advanced'] = menu[-1]['index'] in audit['advanced']
    write(RESULTS / 'conversion.json', dict(utc=utc(), cases=rows, tape_seal=pin(tape_seal),
                                            continuation_seal=pin(full_seal), opening_cells=opening_cells,
                                            controller_cpu_s=process_time()-started))


if __name__ == '__main__':
    environment(WORK / 'tmp')
    if len(sys.argv) == 1:
        main()
    else:
        _, mode, directory, deadline = sys.argv
        action = {'propose': tape, 'continue': continue_pair}[mode]
        action(Path(directory), float(deadline))
