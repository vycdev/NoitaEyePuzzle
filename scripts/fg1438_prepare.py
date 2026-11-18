"""Pin, generate and test the synthetic 3/8 puzzle gate without changing the engine."""
import argparse
from copy import deepcopy
from datetime import datetime
import hashlib
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

import fg1412_sources as generation
from fg1438_runtime import PREFIXES, PRACTICE_BUDGET, PRACTICE_CASES, configure
from lb1394_common import ROOT, awake, evaluate_witness, free_disk, load, pin, utc, verify_pin, write

BULK = ROOT / 'generated/fg1438'
RECEIPTS = ROOT / 'results/freshgate38_1438_20261118'
OLD = ROOT / 'results/freshgate716c_1412_20261118'
INTERNAL = OLD.relative_to(ROOT)
JOB = INTERNAL / 'generated'
ASSETS = JOB / 'intake/assets'
PACKETS = JOB / 'intake/packets'
GRADE_COMMIT = '9c12d8fbd'
LAUNCH_COMMIT = '580857c93'
GEN_COMMIT = '3d3485a91'
TOTAL = 1027


def require(condition, message):
    if not condition:
        raise ValueError(message)


def checkpoint(name, **fields):
    start = load(RECEIPTS / 'START.json')
    result = dict(utc=utc(), awake_seconds=awake() - start['awake_clock'],
                  free_bytes=shutil.disk_usage(ROOT).free, **fields)
    write(RECEIPTS / f'{name}.json', result)
    require(result['awake_seconds'] < 10800, 'Three-hour measured awake limit')
    return result


def stage_start(index, cap=None):
    free_disk()
    entry = checkpoint(f'STAGE{index}_START', cap_seconds=cap)
    return min(awake() + cap if cap is not None else float('inf'),
               load(RECEIPTS / 'START.json')['awake_clock'] + 10800)


def at_commit(path, commit):
    relative = path.relative_to(ROOT)
    original = subprocess.check_output(['git', 'show', f'{commit}:{relative}'], cwd=ROOT, timeout=30)
    actual = pin(path)
    require((len(original), hashlib.sha256(original).hexdigest()) ==
            (actual['bytes'], actual['sha256']), f'Pin mismatch against {commit}: {relative}')
    return actual


def relative_pin(path, tree):
    return dict(pin(path), path=str(path.relative_to(tree)))


def adapt_generator():
    configure()
    generation.PREFIXES = PREFIXES


def prior():
    return load(OLD / 'GENERATION_FREEZE.json')


def model():
    frozen = prior()['framing']
    return generation.prior_generator.model_source(frozen)


def setup_tree(tree, name, entries, *, budget, cutoffs):
    tree.mkdir(parents=True)
    (tree / PACKETS).mkdir(parents=True)
    freeze = load(OLD / 'RUN_FREEZE.json')
    for spec in [*freeze['code'], *freeze['assets']]:
        source = ROOT / spec['path']
        verify_pin(spec)
        target = tree / spec['path']
        target.parent.mkdir(parents=True, exist_ok=True)
        # Clone the pinned asset bytes without modifying either copy.
        subprocess.run(['/bin/cp', '-c', source, target], check=True, timeout=30)
        verify_pin(spec, target)
    shutil.copyfile(ROOT / 'scripts/fg1438_runtime.py', tree / 'scripts/fg1438_runtime.py')
    freeze.update(seconds_per_case=budget, cutoffs_seconds=list(cutoffs),
                  known_fraction='3/8', known_prefixes=list(PREFIXES), known_characters=sum(PREFIXES),
                  panel=name, workers=2 if name == 'sealed fresh' else 1)
    write(tree / INTERNAL / 'RUN_FREEZE.json', freeze)
    rows = []
    for case, language, packet, seed, answer in entries:
        target = tree / PACKETS / f'{case}.txt'
        result = serialize(target, packet, seed, budget)
        row = dict(case=case, language=language, input=relative_pin(target, tree),
                   known=sum(PREFIXES))
        if answer:
            require(len(evaluate_witness(answer, result)) == TOTAL, 'Plant failed independent replay')
        rows.append(row)
    return rows


def serialize(path, packet, seed, budget):
    # The byte-identical fg1412 serializer uses these two globals in its packet header and paths.
    generation.BUDGET = budget
    generation.INTAKE = ROOT / JOB / 'intake'
    return generation.serialize(path, packet, seed)


def packet_for(text, ciphertext, language):
    return dict(ciphertext=ciphertext, language=language, readers=list(generation.READERS),
                crib=[body[:n] + [None] * (len(body) - n)
                      for body, n in zip(text, PREFIXES, strict=True)])


def opened(case):
    spec, = [row for row in load(OLD / 'SEALED_INPUTS.json')['rows'] if row['case'] == case]
    return load(ROOT / verify_pin(spec['answer'])['path'])


def run_control(directory, original, witness, label, limit):
    lines = original.read_text().splitlines()
    lines[1:29] = [' '.join(map(str, row)) for row in [witness['q'], *witness['T']]]
    lines[-6] = str(OLD / 'generated/intake/assets/lm_en.bin')
    lines[-3] = str(OLD / 'generated/intake/assets/S_en.bin')
    packet = directory / f'{label}.txt'
    packet.write_text('\n'.join(lines) + '\n')
    out = directory / f'{label}.json'
    free_disk()
    with (directory / f'{label}.log').open('w') as stream:
        child = subprocess.run([ROOT / ASSETS / 'refill', packet, out], cwd=ROOT, timeout=limit,
                               stdout=stream, stderr=subprocess.STDOUT, check=True)
    info = load(out)
    return dict(native=pin(out), returncode=child.returncode, status=info['status'],
                certificates=info['distinct_texts']), Path(str(out) + '.texts.jsonl')


def stage0():
    deadline = stage_start(0, 1200)
    checks = []
    freeze_path = OLD / 'RUN_FREEZE.json'
    checks.append(at_commit(freeze_path, GEN_COMMIT))
    checks.append(at_commit(OLD / 'GENERATION_FREEZE.json', GEN_COMMIT))
    for spec in [*load(freeze_path)['code'], *load(freeze_path)['assets'], *prior()['source_model_pins'],
                 load(freeze_path)['stage0']]:
        checks.append(verify_pin(spec))
    for commit, names in [(GRADE_COMMIT, ['scripts/fg1412_grade.py']),
                          (LAUNCH_COMMIT, ['scripts/fg1433_launch.py', 'scripts/fg1433_preflight.py',
                                           'results/fgsubmit_1433_20261118/LAUNCH_AMENDMENT.json'])]:
        checks.extend(at_commit(ROOT / name, commit) for name in names)
    fast_record = load(OLD / 'STAGE0.json')['fast_build']
    build = load(ROOT / verify_pin(fast_record)['path'])
    directory = BULK / 'known'
    directory.mkdir(exist_ok=True)
    source = directory / 'fast.cpp'
    base = next(spec for spec in load(OLD / 'STAGE0.json')['verified']
                if spec['path'] == 'scripts/fg1386_refill.cpp')
    checks.append(verify_pin(base))
    checks += [verify_pin(spec) for spec in [build['patch'], *build['headers']]]
    subprocess.run(['patch', '-s', '-o', source, ROOT / base['path'], '-i',
                    ROOT / build['patch']['path']], cwd=ROOT, check=True, timeout=10)
    checks.append(verify_pin(build['source'], source))
    checks.append(verify_pin(build['binary'], ROOT / ASSETS / 'refill'))
    from lb1394_common import parse_packet, rows
    answer = opened('en0')
    old_packet = ROOT / 'results/freshgate716c_1412_20261118/generated/intake/packets/en0.txt'
    old_spec = load(OLD / 'SEALED_INPUTS.json')['rows'][0]['input']
    verify_pin(old_spec, old_packet)
    old_ciphertext = parse_packet(old_packet)['ciphertext']
    plant_model = model()
    ciphertext = plant_model['encrypt'](answer['plaintext'], answer, 29)
    require(list(map(tuple, ciphertext)) == old_ciphertext, 'Opened ciphertext differs from the pinned packet')
    adapt_generator()
    packet = directory / 'blank.txt'
    parsed = serialize(packet, packet_for(answer['plaintext'], ciphertext, 'en'), 1438001000, 15)
    right, texts = run_control(directory, packet, answer, 'right', 25)
    returned, = rows(texts)
    correct = evaluate_witness(returned['witness'], parsed)
    require(correct == evaluate_witness(answer, parsed) and len(correct) == TOTAL
            and right['certificates'] == 1, 'Known key did not recover the nine opened messages')
    wrong = deepcopy(answer)
    for seed in range(1438002000, 1438002100):
        alternative, _ = plant_model['keygen'](seed, 29)
        wrong['T'][1] = alternative['T'][1]
        wrong_ct = plant_model['encrypt'](answer['plaintext'], wrong, 29)
        if any(a[:n] != b[:n] for a, b, n in zip(ciphertext, wrong_ct, PREFIXES, strict=True)):
            break
    else:
        raise RuntimeError('No legal wrong row changed a known-prefix card')
    rejected, _ = run_control(directory, packet, wrong, 'wrong', 25)
    require(rejected['status'] == 'UNSAT' and rejected['certificates'] == 0, 'Wrong row was not rejected')
    require(awake() < deadline, 'Stage 0 cap elapsed')
    checkpoint('STAGE0', status='PASS', checks=checks, known_prefixes=PREFIXES,
               characters_correct=len(correct), exact_messages=9, supplied_key=right, wrong_row=rejected)


def stop_wrapper(process, deadline):
    if process.poll() is None:
        process.terminate()
    try:
        return process.wait(timeout=max(1, min(15, deadline - awake())))
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        process.wait()
        raise


def stage1():
    deadline = stage_start(1, 3000)
    require(load(RECEIPTS / 'STAGE0.json')['status'] == 'PASS', 'Stage 0 prerequisite failed')
    adapt_generator()
    tree = BULK / 'practice'
    plant_model = model()
    entries, truths = [], {}
    for i, case in enumerate(PRACTICE_CASES):
        text = opened(case)['plaintext']
        key_seed, search_seed = 11438001000000 + i, 1438001001 + i
        key, _ = plant_model['keygen'](key_seed, 29)
        ciphertext = plant_model['encrypt'](text, key, 29)
        packet = packet_for(text, ciphertext, case[:2])
        require(plant_model['decrypt'](ciphertext, key, 29) == text, 'Practice key failed replay')
        truths[case] = dict(key, plaintext=text)
        entries.append((case, case[:2], packet, search_seed, truths[case]))
    inputs = setup_tree(tree, 'revealed practice', entries, budget=PRACTICE_BUDGET, cutoffs=(PRACTICE_BUDGET,))
    freeze = relative_pin(tree / INTERNAL / 'RUN_FREEZE.json', tree)
    write(tree / INTERNAL / 'SEALED_INPUTS.json',
          dict(run_freeze=freeze, rows=inputs, answers_sealed=True, decode_started=False))
    job_dir = tree / JOB
    progress_path = job_dir / 'PROGRESS.json'
    command = [sys.executable, '-B', 'scripts/fg1438_runtime.py', '--fg1438-practice']

    def launch(label):
        free_disk()
        with (tree / f'{label}.log').open('w') as stream:
            return subprocess.Popen(command, cwd=tree, env=dict(os.environ, LONGJOB_WORKERS='1'),
                                    stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)

    before = launch('before')
    try:
        first_deadline = min(deadline, awake() + PRACTICE_BUDGET + 80)
        while awake() < first_deadline and before.poll() is None:
            snapshot = load(progress_path) if progress_path.exists() else {}
            active = snapshot.get('running', {}).get('fi0')
            if active and (tree / active['attempt'] / 'native.json').exists():
                break
            time.sleep(1)
        else:
            raise RuntimeError('Practice runner did not reach active fi0 after en0')
        first, = snapshot['finished']
        first_path = tree / first['attempt'] / 'SEALED.json'
        first_pin = pin(first_path)
        exit_status = stop_wrapper(before, deadline)
        require(exit_status == 128 + signal.SIGTERM and
                f'reaped interrupted fi0 pid={active["pid"]}' in (tree / 'before.log').read_text() and
                not (tree / active['attempt'] / 'SEALED.json').exists(),
                'Interrupted practice child was not reaped')
    finally:
        stop_wrapper(before, deadline)

    after = launch('after')
    try:
        require(after.wait(timeout=min(PRACTICE_BUDGET + 80, deadline - awake())) == 0,
                'Resumed practice wrapper failed')
    finally:
        stop_wrapper(after, deadline)
    result = load(job_dir / 'RESULT.json')
    verify_pin(first_pin, first_path)
    log = (tree / 'after.log').read_text()
    require('skip finished en0' in log and 'launch en0' not in log and result['finished'][0] == first
            and result['finished'][1]['attempt'] != active['attempt']
            and load(progress_path)['finished'] == result['finished'], 'Restart checkpoint mismatch')
    import fg1412_grade
    fg1412_grade.PREFIXES = PREFIXES
    from lb1394_common import parse_packet
    grades = []
    for outcome, entry in zip(result['finished'], inputs, strict=True):
        require(outcome['native_status'] != 'ERROR', 'Native practice case failed')
        case = entry['case']
        parsed = parse_packet(tree / entry['input']['path'])
        decision, = outcome['evaluations']
        lm = (tree / ASSETS / f'lm_{entry["language"]}.bin').read_bytes()
        witness = tree / decision['witness']['path'] if 'witness' in decision else None
        score = fg1412_grade.evaluate_case(decision, witness, parsed, evaluate_witness(truths[case], parsed), lm)
        # Offer a diagnostic count for the highest-S retained certificate even on abstention.
        from lb1394_common import rows
        top = next(rows(tree / outcome['attempt'] / 'native.json.texts.jsonl'), None)
        best = None if top is None else sum(a == b for a, b in zip(
            evaluate_witness(top['witness'], parsed), evaluate_witness(truths[case], parsed), strict=True))
        native = load(tree / outcome['attempt'] / 'native.json')
        grades.append(dict(case=case, key_seed=11438001000000 + len(grades), search_seed=parsed['seed'],
                           endpoint=outcome['native_status'], native_seconds=native['elapsed_seconds'],
                           best_retained_correct=best, **score))
    require(awake() < deadline, 'Stage 1 cap elapsed')
    checkpoint('STAGE1', status='PASS', report_only=True, workers=1, grades=grades,
               interrupted=active['attempt'], reaped_pid=active['pid'], signal_exit=exit_status,
               completed_before_restart=first_pin, completed_after_restart=pin(first_path),
               resumed_attempt=result['finished'][1]['attempt'], progress=pin(progress_path),
               logs=[pin(tree / name) for name in ('before.log', 'after.log')])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('start', 'pins', 'practice'))
    args = parser.parse_args()
    generation.own_environment(BULK)
    if args.stage == 'start':
        wall = datetime.fromisoformat('2026-11-18T22:15:02+00:00')
        offset = (datetime.fromisoformat(utc()) - wall).total_seconds()
        write(RECEIPTS / 'START.json', dict(utc=wall.isoformat(), awake_clock=awake() - offset,
                                           free_gib_rounded_down=109, hard_seconds=10800))
    else:
        stage = 0 if args.stage == 'pins' else 1
        try:
            (stage0 if stage == 0 else stage1)()
        except Exception as error:
            checkpoint(f'STAGE{stage}', status='FAIL', reason=str(error))
            raise
