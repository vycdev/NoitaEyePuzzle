"""Verify the retained synthetic certificates and inventory this step's files."""
import stat

from fs1830_run import OUT, ROOT, WORK, checked, checkpoint, track
from ft1578_runtime import pin, read, verify


def attempts():
    oracle = read(OUT / 'STAGE1.json')
    for tag, case in oracle['cases'].items():
        for k, trial in case['trials'].items():
            if trial.get('timing'):
                yield f'oracle/{tag}/k{k}', trial
    for stage in (2, 3):
        seal = read(OUT / f'STAGE{stage}_SEALED.json')
        if seal:
            for tag, case in seal['cases'].items():
                for trial in case['attempts']:
                    yield f"{stage}/{tag}/{trial['attempt']}", trial


def close():
    from fs1795_reader import certify
    from fs1811_repair import prefix
    from jl1778_outer import reset_contradiction

    grade = track(OUT / 'GRADE1820.json', 'origin/main')
    replays = {}
    for tag, case in grade.get('cases', {}).items():
        decision = case['decision']
        if decision.get('witness'):
            copied = grade['copied_grader_inputs']
            packet = checked(copied[decision['input']['path']])['packet']
            key = checked(copied[decision['witness']['path']])
            replays[f'1820/{tag}'] = certify(packet, key)
        if decision['status'] == 'PROVED_KEYLESS':
            packet = checked(grade['copied_grader_inputs'][decision['input']['path']])['packet']
            assert reset_contradiction(prefix(packet)) == case['proof']
    count = 0
    for label, trial in attempts():
        count += 1
        timing = trial['timing']
        assert timing['reaped'] and timing['footprint_confirmed']
        assert timing['footprint_limit_bytes'] == 5 << 30 and timing['free_bytes_before'] >= 6 << 30
        assert timing['peak_sampled_threads'] == 1 and timing['cpu_seconds'] <= trial['ceiling']
        packet = checked(trial['input'])['packet']
        if trial['output']:
            verify(trial['output'])
        if trial['witness']:
            replays[label] = certify(packet, checked(trial['witness']))
            assert replays[label] == trial['replay']
        if trial['status'] == 'PROVED_KEYLESS' and isinstance(trial['proof'], dict):
            assert reset_contradiction(prefix(packet)) == trial['proof']
    assert all(row == dict(messages=9, letters=1027, forward=True, reverse=True) for row in replays.values())
    checkpoint('POSTCHECK', status='PASS', child_attempts=count, forward_reverse_replays=replays,
               shared_files_written=False, eye_access=False, recovery_gate_credit=False)

    # An initial flat copy collided on two equal filenames. Only the verified tree is retained.
    for name in ('fs1817-s5-sealed-en0.json', 'fs1817-s5-sealed-en0.witness.json'):
        (WORK / 'grade1820' / name).unlink(missing_ok=True)
    locked = {}
    if intake := read(OUT / 'FRESH_INPUTS.json'):
        locked = {spec['path']: spec for spec in (*intake['answers'].values(), intake['seed'])}
    files = []
    for path in sorted(WORK.rglob('*')):
        if not path.is_file():
            continue
        name = str(path.relative_to(ROOT))
        if name in locked:
            assert stat.S_IMODE(path.stat().st_mode) == 0
            files.append(locked[name] | {'mode': '000'})
        else:
            files.append(pin(path))
    total = sum(row['bytes'] for row in files)
    assert total < 1 << 30, 'Trim owned transient assets and rerun the inventory'
    checkpoint('RETENTION', status='KEPT', bytes=total, files=files,
               replay=['export FS1830_START_UTC=$(date -u +%Y-%m-%dT%H:%M:%S+00:00)',
                       'python -B scripts/fs1830_run.py 0', 'python -B scripts/fs1830_run.py 1'],
               prerequisites='Apple Silicon, Python 3.12, repository puzzle venv, pinned 1817/1820/1822 inputs; '
                             'stage 0 grade publishes its receipt and uses the origin seal and lane 2 evaluator vault')


if __name__ == '__main__':
    close()
