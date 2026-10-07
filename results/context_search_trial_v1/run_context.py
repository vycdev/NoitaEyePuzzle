"""Freeze the context refinement menu and run without constructed truth access."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
SOLVER = ROOT / 'scripts/context_rerank_v1.py'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(obj, handle, indent=2)
        handle.write('\n')


def main():
    mode = sys.argv[1]
    if mode == 'initialize':
        prepared = json.loads((OUT / 'PREPARE_RESULT.json').read_bytes())
        paths = [Path(__file__), SOLVER, ROOT / 'results/context_rerank_v1/PROTOCOL.md']
        paths += [OUT / f'baseline_case_{i:02d}.json' for i in range(1, 5)]
        save('CONTEXT_STARTED.json', {
            'utc': datetime.now(timezone.utc).isoformat(),
            'pins': {p.relative_to(ROOT).as_posix(): sha(p.read_bytes()) for p in paths},
            'expected_fixture_sha256': prepared['fixture_sha256'],
            'models': {m['file']: m['sha256'] for m in prepared['models']},
            'cases': [f'case_{i:02d}' for i in range(1, 5)],
            'menu': 'All12baseline restart winners; twochannels of5steepest single-label changes; legalchannel onlyfromlegal starts; max32finalists.',
            'selection': 'Highest context likelihood among physically legal finalists; unconstrained winner reported separately. No truth reading or reselection.',
            'process_cap_seconds': 300,
            'scope': 'Fresh constructed control recovery, fitted all8bodies. Model and source assumptions remain restricted.',
        })
        process = subprocess.run([sys.executable, str(SOLVER), '--self-test'], capture_output=True, timeout=30)
        save('CONTEXT_NATIVE_CONTROL_REPLAY.json', {
            'returncode': process.returncode, 'stdout': process.stdout.decode(), 'stderr': process.stderr.decode()})
        assert process.returncode == 0
        print('CONTEXT_READY')
        return
    started = json.loads((OUT / 'CONTEXT_STARTED.json').read_bytes())
    assert mode in started['cases']
    for path, expected in started['pins'].items():
        assert sha((ROOT / path).read_bytes()) == expected
    for path, expected in started['models'].items():
        assert sha((OUT / path).read_bytes()) == expected
    save('CONTEXT_EXECUTION_' + mode + '.json', {'utc': datetime.now(timezone.utc).isoformat()})
    raw = (OUT / 'SOLVER_INPUT.json').read_bytes()
    assert sha(raw) == started['expected_fixture_sha256']
    case = next(c for c in json.loads(raw)['cases'] if c['case_id'] == mode)
    baseline = json.loads((OUT / ('baseline_' + mode + '.json')).read_bytes())
    assert baseline['status'] == 'COMPLETE'
    payload = {'format': 'context-rerank-input-v1', **case,
               'seed_maps': [{'id': 'restart_' + str(r['restart']), 'map': r['map']}
                             for r in baseline['candidate']['restart_results']]}
    save('context_input_' + mode + '.json', payload)
    model = 'en.ngram.json.gz' if int(mode[-2:]) <= 2 else 'fi.ngram.json.gz'
    candidate_path = OUT / ('context_candidate_' + mode + '.json')
    assert not candidate_path.exists()
    begin = time.monotonic()
    try:
        process = subprocess.run([sys.executable, str(SOLVER), '--model', str(OUT / model),
                                  '--input', str(OUT / ('context_input_' + mode + '.json')),
                                  '--output', str(candidate_path)], capture_output=True, timeout=300, cwd=ROOT)
        result = {'status': 'COMPLETE' if process.returncode == 0 else 'UNKNOWN_EXECUTION_ERROR',
                  'returncode': process.returncode, 'stderr': process.stderr.decode(errors='replace'),
                  'stdout': process.stdout.decode(errors='replace')}
        if process.returncode == 0:
            result['candidate_sha256'] = sha(candidate_path.read_bytes())
    except subprocess.TimeoutExpired:
        result = {'status': 'UNKNOWN_TIME_CAP'}
    result.update(case_id=mode, elapsed_seconds=time.monotonic()-begin)
    save('context_' + mode + '.json', result)
    print(json.dumps(result))


if __name__ == '__main__':
    main()
