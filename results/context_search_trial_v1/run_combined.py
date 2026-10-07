"""Execute the pre-truth combined candidate menu, keeping both prior tracks."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

BASE = Path(__file__).resolve().parent
OUT = BASE / 'combined'
ROOT = BASE.parents[1]
SOLVER = ROOT / 'scripts/context_rerank_v1.py'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(obj, handle, indent=2)
        handle.write('\n')


def main():
    OUT.mkdir(exist_ok=True)
    mode = sys.argv[1]
    if mode == 'initialize':
        prepared = json.loads((BASE / 'PREPARE_RESULT.json').read_bytes())
        paths = [Path(__file__), SOLVER, BASE / 'COMBINATION_PLAN.json']
        paths += [BASE / f'baseline_case_{i:02d}.json' for i in range(1, 5)]
        paths += [BASE / 'soft_attempt02' / f'soft_case_{i:02d}.json' for i in range(1, 5)]
        save('STARTED.json', {
            'utc': datetime.now(timezone.utc).isoformat(),
            'pins': {p.relative_to(ROOT).as_posix(): sha(p.read_bytes()) for p in paths},
            'expected_fixture_sha256': prepared['fixture_sha256'],
            'models': {m['file']: m['sha256'] for m in prepared['models']},
            'cases': [f'case_{i:02d}' for i in range(1, 5)],
            'menu': json.loads((BASE / 'COMBINATION_PLAN.json').read_bytes()),
            'repair': 'Soft attempt02 serializer repair; original failed attempts are preserved.',
        })
        print('COMBINED_READY')
        return
    started = json.loads((OUT / 'STARTED.json').read_bytes())
    assert mode in started['cases']
    for path, expected in started['pins'].items():
        assert sha((ROOT / path).read_bytes()) == expected
    for path, expected in started['models'].items():
        assert sha((BASE / path).read_bytes()) == expected
    save('EXECUTION_' + mode + '.json', {'utc': datetime.now(timezone.utc).isoformat()})
    raw = (BASE / 'SOLVER_INPUT.json').read_bytes()
    assert sha(raw) == started['expected_fixture_sha256']
    case = next(c for c in json.loads(raw)['cases'] if c['case_id'] == mode)
    baseline = json.loads((BASE / ('baseline_' + mode + '.json')).read_bytes())
    soft = json.loads((BASE / 'soft_attempt02' / ('soft_' + mode + '.json')).read_bytes())
    if baseline['status'] != 'COMPLETE' or soft['status'] != 'COMPLETE':
        save('result_' + mode + '.json', {'status': 'UNKNOWN_UPSTREAM_FAILURE', 'case_id': mode})
        print('UNKNOWN_UPSTREAM_FAILURE')
        return
    seeds = [{'id': 'baseline_' + str(r['restart']), 'map': r['map']}
             for r in baseline['candidate']['restart_results']]
    for r in soft['candidate']['restart_results']:
        for channel in ['unconstrained', 'legal']:
            if r[channel] is not None:
                seeds.append({'id': 'soft_' + channel + '_' + str(r['restart']), 'map': r[channel]['snapshot']['map']})
    payload = {'format': 'context-rerank-input-v1', **case, 'seed_maps': seeds}
    save('input_' + mode + '.json', payload)
    model = 'en.ngram.json.gz' if int(mode[-2:]) <= 2 else 'fi.ngram.json.gz'
    candidate_path = OUT / ('candidate_' + mode + '.json')
    assert not candidate_path.exists()
    begin = time.monotonic()
    try:
        process = subprocess.run([sys.executable, str(SOLVER), '--model', str(BASE / model),
                                  '--input', str(OUT / ('input_' + mode + '.json')),
                                  '--output', str(candidate_path)], capture_output=True, timeout=300, cwd=ROOT)
        result = {'status': 'COMPLETE' if process.returncode == 0 else 'UNKNOWN_EXECUTION_ERROR',
                  'returncode': process.returncode, 'stderr': process.stderr.decode(errors='replace'),
                  'stdout': process.stdout.decode(errors='replace')}
        if process.returncode == 0:
            result['candidate_sha256'] = sha(candidate_path.read_bytes())
    except subprocess.TimeoutExpired:
        result = {'status': 'UNKNOWN_TIME_CAP'}
    result.update(case_id=mode, seed_count=len(seeds), elapsed_seconds=time.monotonic()-begin)
    save('result_' + mode + '.json', result)
    print(json.dumps(result))


if __name__ == '__main__':
    main()
