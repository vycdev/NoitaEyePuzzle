"""Rehearse and submit the sealed puzzle job through the owner's runner."""
import argparse
from datetime import UTC, datetime, timedelta
from pathlib import Path
import os
import re
import subprocess
import time

import fg1433_preflight
import fg1438_launch as launch
from fg1438_freeze import NAME, SEAL, TREE, WATCH, git
from fg1438_prepare import (
    BULK, INTERNAL, JOB, PACKETS, RECEIPTS, ROOT, adapt_generator, awake,
    checkpoint, free_disk, generation, load, pin, relative_pin, require, serialize, stage_start,
    utc, verify_pin, write,
)
from lb1394_common import parse_packet

RUNNER_DIR = ROOT.parent.parent / 'eyeloop'
CURRENT = RUNNER_DIR / 'longjob/current.json'
RUNNER = RUNNER_DIR / 'longjob_runner.sh'
AMENDMENT = RECEIPTS / 'LAUNCH_AMENDMENT.json'
READY = RECEIPTS / 'REQUEST_READY.json'
ANSWER_INVENTORY = BULK / 'generated/ANSWER_PINS.json'
OLD_LAUNCH = ROOT / 'results/fgsubmit_1433_20261118'
REQUEST = dict(name=NAME, step=1438, max_hours=18, workers=2,
               command=[launch.PYTHON, '-B', 'scripts/fg1438_launch.py'],
               purpose='Run the frozen Noita puzzle engine on four sealed fresh 3/8 plants and a matched null, then seal the four cutoff results.')


def existing_commitments():
    """Use historical manifests and metadata, with no historical answer-file reads."""
    baseline = OLD_LAUNCH / 'generated/ANSWER_PINS.json'
    old_amendment = load(OLD_LAUNCH / 'LAUNCH_AMENDMENT.json')
    verify_pin(dict(path=str(baseline), bytes=old_amendment['answer_inventory_bytes'],
                    sha256=old_amendment['answer_inventory_sha256']))
    prior = load(baseline)
    current = {str(launch.LOCAL_ANSWERS / Path(row['answer']['path']).name):
               dict(bytes=row['answer']['bytes'], sha256=row['answer']['sha256'],
                    hash_source=str(SEAL.relative_to(ROOT)))
               for row in load(SEAL)['rows'] if 'answer' in row}
    directories = list(launch.route.answer_dirs())
    for directory in directories:
        files = {str(path): path.stat().st_size for path in launch.route.source_files(directory)}
        for path, size in files.items():
            if path in prior and prior[path]['bytes'] == size:
                current[path] = prior[path]
        missing = files.keys() - current.keys()
        if missing:
            require(directory != launch.LOCAL_ANSWERS, 'Fresh answer seal is incomplete')
            _, available = fg1433_preflight.local_pins(directory)
            require(missing <= available.keys(),
                    f'Historical commitments missing in {directory}: {sorted(missing - available.keys())}')
            current.update((path, available[path]) for path in missing)
    return current, directories


def export_pins(tree):
    freeze = load(tree / INTERNAL / 'RUN_FREEZE.json')
    manifest = load(tree / INTERNAL / 'SEALED_INPUTS.json')
    return [relative_pin(tree / INTERNAL / name, tree) for name in ('RUN_FREEZE.json', 'SEALED_INPUTS.json')] + [
        *freeze['code'], *freeze['assets'], *(row['input'] for row in manifest['rows'])]


def prepare():
    require(load(RECEIPTS / 'STAGE2.json')['status'] == 'READY_TO_PUBLISH', 'Fresh panel must be sealed first')
    launch.configure_route()
    inventory, dirs = existing_commitments()
    ANSWER_INVENTORY.parent.mkdir(exist_ok=True)
    write(ANSWER_INVENTORY, inventory)
    scripts = load(RECEIPTS / 'GRADING_FREEZE.json')
    amendment = dict(
        step=1438, name=NAME, command=REQUEST['command'], workers=2, max_hours=18,
        route=next(row for row in load(RECEIPTS / 'STAGE0.json')['checks']
                   if row['path'] == 'scripts/fg1433_launch.py'),
        prefix_adapter=scripts['framing_adapter'], launch_adapter=scripts['launch_adapter'],
        allowlisted_inputs=export_pins(TREE), answer_inventory_sha256=pin(ANSWER_INVENTORY)['sha256'],
        answer_inventory_bytes=ANSWER_INVENTORY.stat().st_size,
        answer_directories=len(dirs), answer_entries=len(inventory),
        copy_launch_root=str(TREE.relative_to(ROOT)), answer_paths_committed_before_launch=True)
    for row in amendment['allowlisted_inputs']:
        verify_pin(row, TREE / row['path'])
    require(not any((TREE / JOB / name).exists() for name in ('PROGRESS.json', 'RESULT.json', 'attempts')),
            'Fresh runtime already started')
    write(AMENDMENT, amendment)
    write(READY, REQUEST)


def published(path):
    expected = path.read_bytes()
    name = path.relative_to(ROOT)
    require(git('show', f'HEAD:{name}') == expected and git('show', f'origin/main:{name}') == expected,
            f'Freeze file unpublished or different: {name}')


def freeze_commit():
    for path in (SEAL, AMENDMENT, READY, *(RECEIPTS / f'{stem}.json' for stem in
                 ('FRESH_CHOICE', 'GENERATION_FREEZE', 'RUN_FREEZE', 'GRADING_FREEZE'))):
        published(path)
    for key in ('launch_adapter', 'prefix_adapter'):
        spec = load(AMENDMENT)[key]
        verify_pin(spec)
        published(ROOT / spec['path'])
    return git('log', '-1', '--format=%H', '--', str(SEAL.relative_to(ROOT))).decode().strip()


def prepare_dummy():
    """Build an independent revealed dummy intake and two literal sentinel answers."""
    adapt_generator()
    root = BULK / 'rehearsal_longjob-test' / ('NoitaEyePuzzle-longjob-' + NAME + '_dummy')
    tree = root / launch.TREE
    packets = tree / PACKETS
    packets.mkdir(parents=True)
    amendment = load(AMENDMENT)
    for spec in amendment['allowlisted_inputs']:
        if spec['path'].startswith(str(PACKETS) + '/') or spec['path'].endswith('/SEALED_INPUTS.json'):
            continue
        source, target = TREE / spec['path'], tree / spec['path']
        target.parent.mkdir(parents=True, exist_ok=True)
        os.link(source, target)
    (root / 'scripts').mkdir()
    for script in ('fg1433_launch.py', 'fg1438_launch.py'):
        os.link(ROOT / 'scripts' / script, root / 'scripts' / script)
    os.link(TREE / 'scripts/fg1438_runtime.py', tree / 'scripts/fg1438_runtime.py')
    truth = {}
    for case in ('en0', 'fi0'):
        parsed = parse_packet(BULK / 'practice' / PACKETS / f'{case}.txt')
        truth[case] = dict(ciphertext=[list(row) for row in parsed['ciphertext']], language=parsed['language'],
                           readers=list(generation.READERS),
                           crib=[[None if letter == -1 else letter for letter in row] for row in parsed['crib']])
    null, _ = generation.prior_generator.match_null(truth['en0'], 1438006000)
    packets_by_case = dict(en0=truth['en0'], en1=truth['en0'], fi0=truth['fi0'],
                           fi1=truth['fi0'], null_en0=null)
    rows = []
    for i, (case, packet) in enumerate(packets_by_case.items()):
        path = packets / f'{case}.txt'
        serialize(path, packet, 1438007000 + i, 14400)
        rows.append(dict(case=case, language=packet['language'], input=relative_pin(path, tree)))
    write(tree / INTERNAL / 'SEALED_INPUTS.json',
          dict(run_freeze=relative_pin(tree / INTERNAL / 'RUN_FREEZE.json', tree), rows=rows,
               answers_sealed=True, decode_started=False))
    dummy_dirs = [Path('results/fg1433_dummy/generated/answers'), launch.LOCAL_ANSWERS]
    dummy_inventory = {}
    for directory in dummy_dirs:
        target = root / directory / 'dummy.txt'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text('synthetic dummy answer\n')
        spec = relative_pin(target, root)
        dummy_inventory[spec['path']] = dict(bytes=spec['bytes'], sha256=spec['sha256'],
                                            hash_source='revealed dummy bytes')
    inventory_path = root / ANSWER_INVENTORY.relative_to(ROOT)
    inventory_path.parent.mkdir(parents=True)
    write(inventory_path, dummy_inventory)
    amended = root / AMENDMENT.relative_to(ROOT)
    amended.parent.mkdir(parents=True)
    write(amended, dict(amendment, allowlisted_inputs=export_pins(tree),
                        answer_inventory_sha256=pin(inventory_path)['sha256'],
                        answer_inventory_bytes=inventory_path.stat().st_size))
    request = dict(REQUEST, name=NAME + '_dummy', command=[*REQUEST['command'], '--verify-only'])
    require(re.fullmatch(r'[a-z0-9_]{3,60}', request['name']) and request['workers'] == 2 and
            request['max_hours'] == 18, 'Dummy request is malformed')
    write(root / 'DUMMY_REQUEST.json', request)
    return root, request, dummy_dirs


def rehearse():
    root, request, dummy_dirs = prepare_dummy()
    output = subprocess.run(request['command'], cwd=root, timeout=70, text=True,
                            env=dict(os.environ, LONGJOB_WORKERS='2', LONGJOB_NAME=request['name']),
                            check=True, capture_output=True)
    result = load(root / launch.OUTER / 'FG1438_START.json')
    require(result['purge_complete'] and result['verified_input_files'] == 17 and
            all(not (root / path).exists() for path in dummy_dirs) and
            not (root / launch.TREE / JOB / 'attempts').exists() and
            'Verified 5 packets' in output.stdout, 'Dummy intake rehearsal failed')
    checkpoint('REHEARSAL', status='PASS', runner_request_published=False, solver_children=0,
               request=request, stdout=output.stdout.splitlines(), launch_receipt=result)


def read_current():
    for _ in range(3):
        try:
            return load(CURRENT) if CURRENT.exists() else {}
        except (OSError, ValueError):
            time.sleep(.2)
    return {}


def epoch_utc(seconds):
    return datetime.fromtimestamp(seconds, UTC).isoformat()


def status_line():
    return subprocess.check_output([str(RUNNER), 'status'], text=True, timeout=15).strip()


def wait_acceptance(deadline, freeze, written):
    polls = []
    while awake() < deadline:
        current = read_current()
        line = status_line()
        polls.append(dict(utc=utc(), status=line))
        if current.get('name') == NAME and current.get('step') == 1438:
            require(current['workers'] == 2 and current['max_hours'] == 18 and
                    current['command'] == REQUEST['command'] and current['source'] == str(ROOT),
                    'Runner accepted different settings')
            start = journal = None
            slots = []
            if 'clone' in current:
                outer = Path(current['clone']) / launch.OUTER
                journal_path = outer / 'FG1438_START.json'
                if journal_path.is_file():
                    try:
                        journal = load(journal_path)
                    except (ValueError, OSError):
                        journal = None
                if journal and journal.get('purge_complete') and journal.get('verified_input_files') == 17:
                    start = datetime.fromisoformat(journal['last_start_utc'])
                    progress = outer / 'PROGRESS.json'
                    if progress.is_file():
                        slots = sorted(load(progress)['running'])
            accepted = datetime.fromtimestamp(current['accepted'], UTC)
            if (start and slots) or awake() + 40 >= deadline or ' failed,' in line:
                expected = (start or accepted) + timedelta(hours=12, minutes=18)
                return checkpoint('STAGE3', status='ACCEPTED', freeze_commit=freeze, request_written_utc=written,
                                  accepted_utc=accepted.isoformat(), deadline_utc=epoch_utc(current['deadline']),
                                  expected_end_utc=expected.isoformat(), timing='12.3 hours from verified launch or acceptance',
                                  runner_status=line, current=current, launch_verified=bool(start),
                                  running_cases_at_acceptance_poll=slots,
                                  launch_purge_directories=len(journal['answer_directories']) if journal else None,
                                  polls=polls)
        if not WATCH.exists() and WATCH.with_suffix('.json.rejected').is_file():
            rejected = load(WATCH.with_suffix('.json.rejected'))
            if rejected.get('name') == NAME:
                return checkpoint('STAGE3', status='REJECTED', freeze_commit=freeze, request_written_utc=written,
                                  runner_status=line, polls=polls)
        remaining = deadline - awake()
        if remaining <= 1:
            break
        time.sleep(min(120 if current.get('name') != NAME else 30, remaining - 0.5))
    return checkpoint('STAGE3', status='PENDING', freeze_commit=freeze, request_written_utc=written,
                      request_present=WATCH.exists(), runner_status=polls[-1]['status'], polls=polls)


def submit():
    stage_start(3)
    freeze = freeze_commit()
    rehearse()
    free_disk()
    require(not WATCH.exists(), 'Another request already occupies the lane-3 submission path')
    require(load(READY) == REQUEST, 'The frozen request differs')
    written = utc()
    request_pin = dict(pin(READY), path=str(WATCH.relative_to(ROOT)))
    write(WATCH, REQUEST)
    checkpoint('REQUEST_WRITTEN', freeze_commit=freeze, request_written_utc=written, request=request_pin)
    cap = min(awake() + 1200, load(RECEIPTS / 'START.json')['awake_clock'] + 10800)
    wait_acceptance(cap, freeze, written)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('prepare', 'submit'))
    args = parser.parse_args()
    generation.own_environment(BULK)
    if args.command == 'prepare':
        prepare()
    else:
        submit()
