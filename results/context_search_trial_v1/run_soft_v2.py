"""Run the frozen soft-constraint search with the baseline proposal budget."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

FIXTURE_DIR = Path(__file__).resolve().parent
OUT = FIXTURE_DIR / 'soft_attempt02'
OUT.mkdir(exist_ok=True)
ROOT = FIXTURE_DIR.parents[1]
PRIOR = ROOT / 'results/recency_language_trial_v1'
SOLVER_DIR = ROOT / 'results/soft_recency_search_attempt02'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(obj, handle, indent=2)
        handle.write('\n')


def main():
    mode = sys.argv[1]
    if mode == 'initialize':
        prepared = json.loads((FIXTURE_DIR / 'PREPARE_RESULT.json').read_bytes())
        paths = [Path(__file__), SOLVER_DIR / 'soft_recency_anneal.cpp', SOLVER_DIR / 'soft_recency_anneal.exe',
                 PRIOR / 'case_01.weights.txt', PRIOR / 'case_02.weights.txt']
        save('SOFT_STARTED.json', {
            'utc': datetime.now(timezone.utc).isoformat(),
            'pins': {p.relative_to(ROOT).as_posix(): sha(p.read_bytes()) for p in paths},
            'expected_fixture_sha256': prepared['fixture_sha256'],
            'cases': [f'case_{i:02d}' for i in range(1, 5)],
            'seeds': [10062001, 10062002, 10062003, 10062004],
            'menu': {'restarts': 12, 'proposals_per_restart': 200000,
                     'temperature': [20, 0.05], 'swap_probability': 0.2,
                     'violation_penalty': '20*(proposal-1)/(P-1), reset schedule perrestart',
                     'process_cap_seconds': 60},
            'selection': 'Highest purequadgram text objective among physicallylegal encountered candidates, including rejected proposals; separately retain unrestricted best. All8bodies fitted, no truth access.',
        })
        controls = []
        for flag in ['--recency-check', '--incremental-check']:
            process = subprocess.run([str(SOLVER_DIR / 'soft_recency_anneal.exe'), flag], capture_output=True, timeout=30)
            assert process.returncode == 0, process.stderr.decode(errors='replace')
            controls.append({'flag': flag, 'result': json.loads(process.stdout), 'returncode': process.returncode})
        save('SOFT_NATIVE_CONTROL_REPLAY.json', {'status': 'PASS', 'controls': controls})
        print('SOFT_READY')
        return
    started = json.loads((OUT / 'SOFT_STARTED.json').read_bytes())
    assert mode in started['cases']
    for path, expected in started['pins'].items():
        assert sha((ROOT / path).read_bytes()) == expected
    save('SOFT_EXECUTION_' + mode + '.json', {'utc': datetime.now(timezone.utc).isoformat()})
    raw = (FIXTURE_DIR / 'SOLVER_INPUT.json').read_bytes()
    assert sha(raw) == started['expected_fixture_sha256']
    case = next(c for c in json.loads(raw)['cases'] if c['case_id'] == mode)
    ordinal = int(mode[-2:])
    seed = 10062000 + ordinal
    weight = PRIOR / ('case_01.weights.txt' if ordinal <= 2 else 'case_02.weights.txt')
    payload = (f'HOMOPHONIC_ANNEAL_V1\n{len(case["alphabet"])}\n{seed} 12 200000\n20 0.05 0.2\n'
               + weight.read_text(encoding='ascii') + '8 0\n'
               + ''.join(str(len(b)) + ' ' + ' '.join(map(str, b)) + '\n' for b in case['ciphertext_bodies'])).encode('ascii')
    begin = time.monotonic()
    try:
        process = subprocess.run([str(SOLVER_DIR / 'soft_recency_anneal.exe')], input=payload,
                                 capture_output=True, timeout=60, cwd=ROOT)
        result = {'status': 'COMPLETE' if process.returncode == 0 else 'UNKNOWN_EXECUTION_ERROR',
                  'returncode': process.returncode, 'stderr': process.stderr.decode(errors='replace')}
        with (OUT / ('raw_' + mode + '.json')).open('xb') as handle:
            handle.write(process.stdout)
        if process.returncode == 0:
            try:
                result['candidate'] = json.loads(process.stdout)
                assert len(result['candidate']['restart_results']) == 12
            except (ValueError, AssertionError) as exc:
                result.update(status='UNKNOWN_OUTPUT_ERROR', parse_error=str(exc))
        else:
            result['stdout'] = process.stdout.decode(errors='replace')
    except subprocess.TimeoutExpired:
        result = {'status': 'UNKNOWN_TIME_CAP'}
    result.update(case_id=mode, seed=seed, elapsed_seconds=time.monotonic()-begin, stdin_sha256=sha(payload))
    save('soft_' + mode + '.json', result)
    print(json.dumps({k: result[k] for k in ['case_id', 'status', 'elapsed_seconds']}))


if __name__ == '__main__':
    main()
