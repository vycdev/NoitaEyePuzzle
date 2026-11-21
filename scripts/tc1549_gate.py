"""Check the sealed 391-letter Noita puzzle gate against its published rule."""
from collections import deque
from pathlib import Path
import shutil
import subprocess
import sys
import time

import pf1474_select as c1
from ds1484_packets import replay
from lr1434_score import Model
from nm1399_run import physical
from sc1409_replay_io import parse, pin, read, text_hash, verify, write
from tc1549_run import GIB, ROOT, WORK, OUT, awake, checkpoint, configure, cutoff, pinned_git, utc

GATE = Path('results/gate391_1542_20261121')
FROZEN = 'e0509f31d'
STAGED = 'ec015a60d'
JOB_NAME = GATE.name
JOB = ROOT.with_name(f'NoitaEyePuzzle-longjob-{JOB_NAME}')
BULK = JOB / GATE / 'generated'
COPY = WORK / 'gate391_copy'
ASSETS = JOB / 'generated/gt1542/solver/assets'
RUNNER = Path.home() / 'eyeloop/longjob_runner.sh'
JOB_LOG = RUNNER.parent / 'longjob/job.log'
TERMINAL = {'CAPPED', 'TEXT_LIMIT', 'EXHAUSTED', 'UNSAT', 'UNSAT_ROOT'}
DONE = {'finished', 'failed', 'expired', 'stopped'}


def same_bytes(record, path):
    return verify(dict(record, path=str(path)))


def verify_from_job(record):
    relative = Path(record['path'])
    assert not relative.is_absolute() and '..' not in relative.parts, relative
    return Path(same_bytes(record, JOB / relative)['path'])


def verified_copy(record):
    relative = Path(record['path']).relative_to(GATE / 'generated')
    return Path(same_bytes(record, COPY / relative)['path'])


def frozen_protocol():
    publications = {'PLAN.md': FROZEN, 'PANEL.json': FROZEN, 'PROTOCOL.json': FROZEN,
                    'PINS.json': FROZEN, 'SOURCE_RESERVATION.json': FROZEN, 'BULK_MANIFEST.json': STAGED}
    manifests = {}
    for filename, revision in publications.items():
        manifests[filename] = pinned_git(GATE / filename, revision)
        same_bytes(manifests[filename], JOB / GATE / filename)
    panel = read(GATE / 'PANEL.json')
    protocol = read(verify_from_job(panel['protocol']))
    verify_from_job(panel['reservation'])
    fixed = read(verify_from_job(protocol['pins']))
    verify_from_job(fixed['prior'])
    for item in fixed['copies'] + fixed['selector']:
        verify_from_job(item)
    for item in fixed['selector']:
        verify(item)
    for item in fixed['runtime']:
        verify(item)
    for item in [protocol['prepare'], protocol['source_reservation_code'], *protocol['source_model_pins']]:
        verify_from_job(item)
    rule = protocol['rule']
    assert rule == dict(messages=9, min_correct=1007, readability_fourgram_floor=-2.46,
                        required_hits=3, roots=4, shuffle_picks=0, shuffle_readable=0,
                        total=1027, wrong_picks=0)
    assert protocol['arm'] == dict(engine_stop_margin_seconds=.8, max_texts=400, name='E+P',
                                   root_seconds=4200, seed=1409, selector='C1',
                                   shuffle_seconds=1500, tail_seconds=1200)
    return panel, protocol, manifests


def copy_outputs():
    """Only copy after a full seal and terminal job result exist."""
    files = []
    for path in sorted(BULK.rglob('*')):
        relative = path.relative_to(BULK)
        if any(part in {'tmp', 'locks'} or part.endswith(('.tmp', '.lock')) for part in relative.parts):
            continue
        assert not path.is_symlink(), path
        if path.is_file():
            files.append((relative, pin(path)))
    assert {'OUTPUT_SEAL.json', 'RESULT.json'} <= {str(path) for path, _ in files}
    if not COPY.exists():
        assert shutil.disk_usage(WORK).free >= max(6 * GIB, sum(item['bytes'] for _, item in files))
        pending = WORK / 'gate391_copy_pending'
        pending.mkdir(mode=0o700)
        try:
            for relative, item in files:
                path = pending / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(item['path'], path)
                path.chmod(0o600)
                same_bytes(item, path)
            # Rule out changes to the source during the copy.
            for _, item in files:
                verify(item)
            pending.rename(COPY)
        finally:
            if pending.exists():
                shutil.rmtree(pending)
    else:
        assert {path.relative_to(COPY) for path in COPY.rglob('*') if path.is_file()} == {
            relative for relative, _ in files}
        for relative, item in files:
            same_bytes(item, COPY / relative)
    return [dict(bytes=item['bytes'], sha256=item['sha256'], path=str(relative))
            for relative, item in files]


def seal_rows(panel, protocol, manifests):
    seal_name = GATE / 'generated/OUTPUT_SEAL.json'
    source_seal = read(JOB / seal_name)
    order = protocol['order']
    assert source_seal['order'] == order and set(source_seal['completed']) == set(order)
    assert len(order) == len(panel['cells']) == 8
    for key, filename in (('plan', 'PLAN.md'), ('panel', 'PANEL.json')):
        assert all(source_seal[key][field] == manifests[filename][field] for field in ('bytes', 'sha256', 'path'))
    for label in order:
        marker = source_seal['completed'][label]
        assert marker['path'] == str(GATE / 'generated/cells' / label / 'COMPLETE.json')
        verify_from_job(marker)
    files = copy_outputs()
    seal = read(COPY / 'OUTPUT_SEAL.json')
    assert seal == source_seal
    seal_pin = dict(pin(COPY / 'OUTPUT_SEAL.json'), path=str(seal_name))
    assert seal_pin == pin(JOB / seal_name) | {'path': str(seal_name)}
    rows = {}
    for label in order:
        row = read(verified_copy(seal['completed'][label]))
        cell = panel['cells'][label]
        assert row['label'] == label and row['cell'] == cell
        assert row['status'] in {'DONE', 'ERROR'} and row['timing']['reaped']
        folder = GATE / 'generated/cells' / label / row['attempt']
        assert row['attempt'].startswith('attempt-')
        if row['raw']:
            assert row['raw']['path'] == str(folder / 'pool.json')
            verified_copy(row['raw'])
        if row['C1']:
            assert row['C1']['witness']['path'] == str(folder / 'C1.json')
            verified_copy(row['C1']['witness'])
        assert row['timing']['log']['path'] == str(folder / 'worker.log')
        verified_copy(row['timing']['log'])
        rows[label] = row
    return seal_pin, rows, files


def audit_case(label, cell, row, protocol):
    framing, arm, rule = (protocol[key] for key in ('framing', 'arm', 'rule'))
    packet = verify_from_job(cell['packet'])
    verify_from_job(cell['root'])
    case = parse(packet)
    assert case.n == framing['cards'] and case.readers == framing['readers']
    assert list(map(len, case.ciphertext)) == framing['lengths']
    assert [line.index(None) for line in case.crib] == framing['known_prefixes']
    assert not case.names and case.moves == {0: list(range(case.n))}
    case.lm, case.source_model = (str(ASSETS / Path(p).name) for p in (case.lm, case.source_model))
    kind = cell['kind']
    assert kind in {'root', 'shuffle'} and cell['cap'] == row['timing']['budget_seconds'] == arm[f'{kind}_seconds']
    assert row['timing']['free_bytes_before'] >= 6 * GIB
    raw = read(verified_copy(row['raw'])) if row['raw'] else {}
    records = raw.get('certificates', ())
    assert len(records) <= arm['max_texts']
    startup = raw.get('solver_startup_seconds', 0)
    first = records[0]['seconds'] + startup if records else None
    budget = cell['cap']
    if first is not None and kind == 'root':
        budget = min(budget, first + arm['tail_seconds'])
    watchdog, rc = (row['timing'][field] for field in ('watchdog', 'returncode'))
    terminal = watchdog in {'time', 'certificate_tail'} or (
        watchdog is None and rc == 0 and raw.get('status') in TERMINAL)
    valid_pool = not raw or (raw['arm'] == arm['name'] and not raw['replay_rejections'])
    status = 'DONE' if terminal and valid_pool else 'ERROR'
    assert status == 'ERROR' or row['timing']['peak_rss_bytes'] < 4 * GIB
    if watchdog == 'certificate_tail':
        assert kind == 'root' and first is not None and budget < cell['cap']
    entries, seen = [], set()
    scorer = Model(case) if raw and status == 'DONE' else None
    for candidate in records:
        key = candidate['witness']
        flat = replay(case.packet(), key)
        assert len(flat) == rule['total'] and flat not in seen
        assert text_hash(key['plaintext']) == candidate['text_sha256']
        seen.add(flat)
        if not scorer or candidate['seconds'] + startup > budget or candidate['peak_rss_bytes'] >= 4 * GIB:
            continue
        assert c1.verify_key(case, key) == flat
        entries.append(dict(rank=len(entries) + 1, flat=flat, witness=key,
                            text_sha256=candidate['text_sha256'],
                            old4=scorer.score(key['plaintext'], 4), S=scorer.score(key['plaintext'], 5)))
    pool = c1.Pool(packet, case, entries, {})
    pick, branch = c1.choose_c1(pool, c1.ranked(pool))
    raw_branch = branch if scorer else None
    readable = sum(entry['old4'] >= rule['readability_fourgram_floor'] for entry in entries)
    observed = dict(kind=kind, status=status, C1=None, first_certificate_seconds=first,
                    admitted=len(entries), readable=readable, attempt=row['attempt'], C1_rule=raw_branch)
    sealed_pick = row['C1']
    differences = [key for key in ('status', 'first_certificate_seconds', 'admitted', 'readable', 'C1_rule')
                   if observed[key] != row.get(key)]
    if row['certificates_replayed'] != len(records):
        differences.append('certificates_replayed')
    if scorer and row['cutoff_seconds'] != budget:
        differences.append('cutoff_seconds')
    if (None if pick is None else (pick['rank'], pick['text_sha256'], pick['witness'])) != (
        None if sealed_pick is None else (
            sealed_pick['rank'], sealed_pick['text_sha256'], read(verified_copy(sealed_pick['witness'])))):
        differences.append('C1')
    if pick:
        observed['C1'] = dict(text_sha256=pick['text_sha256'], rank=pick['rank'], exact_messages=rule['messages'])
        physical(case.packet(), pick['witness'], pick['witness']['plaintext'], case.names, case.moves)
    return observed, differences, case, pick


def grade_own(panel, protocol, rows):
    order, rule = protocol['order'], protocol['rule']
    c1.ASSETS = ASSETS
    audits = {tag: audit_case(tag, panel['cells'][tag], rows[tag], protocol) for tag in order}
    diffs = {tag: differences for tag, (_, differences, _, _) in audits.items() if differences}
    answers = panel['sealed_answers']
    assert set(answers) == set(order[:rule['roots']])
    bulk_manifest = read(GATE / 'BULK_MANIFEST.json')
    for item in bulk_manifest['files']:
        verify_from_job(item)
    opened_at = utc()
    grades, hits, wrong, silent = {}, 0, 0, 0
    for tag, (result, _, case, pick) in audits.items():
        if tag in answers:
            assert result['kind'] == 'root'
            key = read(verify_from_job(answers[tag]))['key']
            reference = replay(case.packet(), key)
            physical(case.packet(), key, key['plaintext'], case.names, case.moves)
            assert len(reference) == rule['total']
            if pick:
                residuals = [i for i, (a, b) in enumerate(zip(reference, pick['flat'], strict=True)) if a != b]
                correct = rule['total'] - len(residuals)
                result['C1'].update(correct=correct, total=rule['total'], ciphertext_equivalent=True,
                                    certified_residual_positions=residuals)
                hits += correct >= rule['min_correct']
                wrong += correct < rule['min_correct']
        else:
            assert result['kind'] == 'shuffle'
            result['silent'] = result['status'] == 'DONE' and pick is None and result['readable'] == 0
            silent += result['silent']
            wrong += pick is not None
        grades[tag] = result
    completed = all(row['status'] == 'DONE' for row in grades.values())
    passed = hits >= rule['required_hits'] and wrong == rule['wrong_picks'] and silent == len(order) - len(answers)
    status = 'INCOMPLETE' if not completed else 'PASS' if passed else 'FAIL'
    return dict(status=status, mode='gate', hits=hits, required_hits=rule['required_hits'], roots=len(answers),
                wrong_picks=wrong, silent_shuffles=silent, shuffles=len(order) - len(answers), cells=grades), diffs, opened_at


def audit():
    panel, protocol, manifests = frozen_protocol()
    seal, rows, copies = seal_rows(panel, protocol, manifests)
    checkpoint('STAGE3_SEAL', status='VERIFIED', seal=seal, copied_files=len(copies),
               copied_bytes=sum(item['bytes'] for item in copies))
    ours, decision_diffs, opened_at = grade_own(panel, protocol, rows)
    job_grade = read(COPY / 'RESULT.json')
    assert job_grade['output_seal'] == seal
    differences = [key for key in ours if ours[key] != job_grade.get(key)]
    checkpoint('STAGE3', status='AUDITED', independent_grade=ours, job_status=job_grade['status'],
               job_grade_sha256=pin(COPY / 'RESULT.json')['sha256'], grade_differences=differences,
               decision_differences=decision_diffs, agrees=not (differences or decision_diffs),
               manifests=manifests, bulk_manifest_records=read(GATE / 'BULK_MANIFEST.json')['files'],
               copied=copies, answers_opened_utc=opened_at)
    return True


def watch():
    end = cutoff()
    checkpoint('STAGE3_START', status='MONITORING', audit_awake_cutoff=end)
    wall_end = time.time() + end - awake()
    history_path = OUT / 'STAGE3_MONITOR.json'
    history = read(history_path) if history_path.is_file() else []
    while True:
        status = subprocess.check_output([RUNNER, 'status'], text=True, timeout=15).strip()
        log = []
        if JOB_LOG.exists():
            with JOB_LOG.open() as stream:
                log = list(deque((line.rstrip() for line in stream), maxlen=12))
        progress = read(BULK / 'PROGRESS.json') if (BULK / 'PROGRESS.json').is_file() else {}
        row = dict(status=status, log_tail=log, progress_utc=progress.get('utc'),
                   progress_status=progress.get('status'), finished=sorted(progress.get('finished', {})),
                   active=progress.get('active', {}), remaining=progress.get('remaining'))
        history.append(dict(utc=utc(), **row))
        write(history_path, history)
        print(utc(), status, f"{len(row['finished'])}/8 complete", flush=True)
        finals = [BULK / filename for filename in ('RESULT.json', 'OUTPUT_SEAL.json')]
        ready = all(path.is_file() and path.stat().st_mtime <= wall_end for path in finals)
        tokens = status.split()
        name = tokens[2] if len(tokens) > 2 else None
        state = tokens[3].rstrip(',') if len(tokens) > 3 else None
        if ready and (name != JOB_NAME or state in DONE):
            audit()
            return
        remaining = end - awake()
        if (name == JOB_NAME and state in DONE) or remaining <= 0:
            checkpoint('STAGE3', status='DEFERRED', last=history[-1],
                       reason='Job terminated without a complete output seal and grade'
                       if remaining > 0 else 'No finished eight-output gate by the audit cutoff')
            return
        time.sleep(min(600, remaining))


if __name__ == '__main__':
    configure()
    try:
        if sys.argv[1:] != ['watch']:
            raise SystemExit('Usage: tc1549_gate.py watch')
        watch()
    except Exception as error:
        checkpoint('STAGE3_ERROR', status='ERROR', error=repr(error))
        raise
