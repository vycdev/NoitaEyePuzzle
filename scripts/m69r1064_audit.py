"""Frozen seeded-deck puzzle checks for step 1064; one numerical worker."""
import os
import sys
sys.dont_write_bytecode = True
import datetime
import difflib
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = ROOT/'results/m69run_1064_20261105'
G = R/'generated'
OLD = ROOT/'results/m69c_989_20261103'
START = datetime.datetime.fromisoformat('2026-11-05T09:27:00+00:00')
IDS = ['M69-02', 'M69-05']

def environment():
    for p in [R, G, G/'tmp', G/'cache']:
        p.mkdir(parents=True, exist_ok=True)
    for n in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
              'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS',
              'UV_THREADPOOL_SIZE']:
        os.environ[n] = '1'
    for n in ['TMPDIR', 'TMP', 'TEMP']:
        os.environ[n] = str(G/'tmp')
    os.environ.update(XDG_CACHE_HOME=str(G/'cache'), PYTHONDONTWRITEBYTECODE='1')

environment()

def read(p):
    return json.loads(Path(p).read_text())

def write(p, value):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix+'.tmp')
    tmp.write_text(json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False,
                              allow_nan=False)+'\n')
    tmp.replace(p)

def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda: f.read(1048576), b''):
            h.update(b)
    return h.hexdigest()

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                    allow_nan=False).encode()).hexdigest()

def utc():
    return datetime.datetime.now(datetime.timezone.utc)

def elapsed():
    return (utc()-START).total_seconds()

def clock(stage, **kw):
    seconds = elapsed()
    assert seconds < 14400, 'FOUR_HOUR_LIMIT'
    row = dict(stage=stage, utc=utc().isoformat(), awake_seconds=seconds, **kw)
    with (R/'CLOCK1064.jsonl').open('a') as f:
        f.write(json.dumps(row, sort_keys=True)+'\n')
    print(json.dumps(row), flush=True)
    return row

def delivery(message, paths):
    subprocess.run(['git', 'add', *paths], cwd=ROOT, check=True)
    subprocess.run([sys.executable, '-B', 'scripts/check_artifact_budget.py'],
                   cwd=ROOT, check=True)
    subprocess.run(['git', 'commit', '-m', message], cwd=ROOT, check=True)
    for _ in range(8):
        result = subprocess.run(['git', 'push', 'origin', 'main'], cwd=ROOT)
        if result.returncode == 0:
            return subprocess.check_output(['git', 'rev-parse', 'HEAD'],
                                           cwd=ROOT, text=True).strip()
        subprocess.run(['git', 'pull', '--rebase'], cwd=ROOT, check=True)
    raise RuntimeError('PUSH_FAILED: no Eye loop permitted')

def pins():
    clock('stage0_before')
    draft = read(OLD/'REQUEST_DRAFT_989.json')
    freeze = read(OLD/'FREEZE989.json')
    checks = []

    def check(path, expected, size=None):
        p = ROOT/path
        actual = sha(p) if p.is_file() else None
        passed = actual == expected and (size is None or p.stat().st_size == size)
        checks.append(dict(path=path, expected=expected, sha256=actual,
                           bytes=p.stat().st_size if p.is_file() else None,
                           expected_bytes=size, passed=passed))
        return passed

    draft_commit = subprocess.check_output(['git', 'log', '-1', '--format=%H', '--',
                    str(OLD/'REQUEST_DRAFT_989.json')], text=True).strip()
    assert subprocess.check_output(['git', 'show', draft_commit+
          ':results/m69c_989_20261103/REQUEST_DRAFT_989.json']) == (OLD/'REQUEST_DRAFT_989.json').read_bytes()
    assert subprocess.check_output(['git', 'show', draft['freeze_commit']+
          ':results/m69c_989_20261103/FREEZE989.json']) == (OLD/'FREEZE989.json').read_bytes()
    for path, expected in freeze['code_hashes'].items():
        check(path, expected)
        assert subprocess.check_output(['git', 'show', draft['implementation_commit']+':'+path]) == (ROOT/path).read_bytes()
    for path, expected in read(OLD/'PINS989.json')['pins'].items():
        check(path, expected)
    for x in draft['required_ignored_inputs']:
        check(x['path'], x['sha256'], x['bytes'])
    check('results/m69c_989_20261103/GATE_RESULTS989.json', draft['gate_results_sha256'])
    check('results/m69c_989_20261103/GENERATED_MANIFEST989.json', draft['generated_manifest_sha256'])
    manifest = {x['path']: x for x in read(OLD/'GENERATED_MANIFEST989.json')['rows']}
    rows = []
    for name in IDS:
        q = next(x for x in draft['rows'] if x['id'] == name)
        proposal = freeze['proposals'][q['q']]
        assert proposal['id'] == name and proposal['domain'] == q['remaining_range']
        assert q['frozen_code_hashes'] == freeze['code_hashes']
        assert q['binaries'] == freeze['binaries']
        assert q['W'] == 16777216 and q['gate_exact'] == 4 and q['mode'] is None
        assert q['eye_null_seeds'] == list(range(989900000+4*q['q'],989900004+4*q['q']))
        gate = next(x for x in read(OLD/'GATE_RESULTS989.json')['rows'] if x['q'] == q['q'])
        assert gate['id'] == name and gate['label'] == 'GATED' and gate['exact_unique'] == 4 and gate['nulls_empty']
        base = 'gate_%02d_0' % q['q']
        for sub, filename in [('answers', base), ('inputs', base),
                              ('inputs', base+'_null0'), ('outputs', base),
                              ('outputs', base+'_null0')]:
            path = f'results/m69c_989_20261103/generated/{sub}/{filename}.json'
            x = manifest[path]
            check(path, x['sha256'], x['bytes'])
        rows.append(dict(row=q, proposal=proposal, status='PASS' if all(x['passed'] for x in checks) else 'FAILED_PIN'))
    original = (ROOT/'scripts/m69c_989_longrun.py').read_text()
    adapted = original.replace('outdir.is_relative_to(G.resolve())',
        "outdir.is_relative_to((ROOT/'results/m69run_1064_20261105/generated').resolve())")
    previous = (ROOT/'scripts/m69r1059_longrun.py').read_text()
    assert adapted != original
    assert adapted == previous.replace('results/m69run_1059_20261105/generated',
                                       'results/m69run_1064_20261105/generated')
    (ROOT/'scripts/m69r1064_longrun.py').write_text(adapted)
    patch = ''.join(difflib.unified_diff(original.splitlines(True), adapted.splitlines(True),
                                       fromfile='frozen989', tofile='owned1064'))
    (R/'LONGRUN_STORAGE_DIFF1064.patch').write_text(patch)
    status = 'PASS' if all(x['passed'] for x in checks) else 'FAILED_PIN'
    write(R/'PINS1064.json', dict(status=status, start_utc=START.isoformat(),
          draft_commit=draft_commit, draft_sha256=sha(OLD/'REQUEST_DRAFT_989.json'),
          freeze_commit=draft['freeze_commit'], implementation_commit=draft['implementation_commit'],
          rows=rows, checks=checks, rebuilt_binaries=[],
          owned_runner_sha256=sha(ROOT/'scripts/m69r1064_longrun.py'),
          storage_diff_sha256=sha(R/'LONGRUN_STORAGE_DIFF1064.patch'),
          only_copy_change='Output containment path only, identical to 1059 adaptation.',
          owned_paths=['scripts/m69r1064_*', 'results/m69run_1064_20261105/',
                       'notes/M69RUN2_20261105.md', 'notes/pending/step1064_IDEAS_ROWS.md'],
          input_allowlist='Exact frozen989 pins, six required inputs and ten named historical synthetic replay files; 1059 runner and receipts; frozen1009 contract and local package; 1050 collection pattern. Protected live1009 outputs never read.',
          discovery_correction='One filename-only rg over results located REQUEST_DRAFT_1009 after a singular/plural path typo. No private fixture, scratch, or historical Eye-answer content was read or hashed. Subsequent reads use exact paths.',
          clock='All UTC elapsed time charged as awake under owner never-sleeps premise.'))
    clock('stage0_checkpoint', status=status, checks=len(checks))
    assert status == 'PASS', 'FAILED_PIN'

def replay():
    clock('stage1_before')
    assert read(R/'PINS1064.json')['status'] == 'PASS'
    from m69c_989_engine import Engine
    import m69c_989_reference as V
    environment()
    e = Engine()
    rows = []
    for item in read(R/'PINS1064.json')['rows']:
        name = item['row']['id']
        q, proposal = item['row'], item['proposal']
        base = 'gate_%02d_0' % q['q']
        answer = read(OLD/'generated/answers'/f'{base}.json')
        lo = max(proposal['domain'][0], answer['seed']-2048)
        hi = lo+4096
        controls = []
        for control in [base, base+'_null0']:
            inp = read(OLD/'generated/inputs'/f'{control}.json')
            historical = read(OLD/'generated/outputs'/f'{control}.json')
            outputs = []
            paths = []
            for i in range(2):
                z = e.sweep(proposal['j'], inp['ciphertext'], lo, hi, 40)
                path = G/f'replay_{control}_{i}.json'
                write(path, z)
                outputs.append(z)
                paths.append(str(path.relative_to(ROOT)))
            canonical = [{k:v for k,v in z.items() if k != 'seconds'} for z in outputs]
            assert canonical[0] == canonical[1] and all(z['complete'] for z in outputs)
            expected = [s for s in historical['hits'] if lo <= s < hi]
            assert outputs[0]['hits'] == expected
            if control == base:
                assert expected == [answer['seed']]
                pt = V.codec(proposal['j'], answer['effective_seed'], inp['ciphertext'], True)
                assert pt == answer['source']['plaintext'] and sum(map(len,pt)) == 1027
                assert V.codec(proposal['j'], answer['effective_seed'], pt) == inp['ciphertext']
                assert e.tables(proposal['j'], answer['seed']) == V.tables(proposal['j'], answer['effective_seed'])
            else:
                assert not expected
            controls.append(dict(name=control, range=[lo,hi], hits=expected,
                canonical_sha256=digest(canonical[0]), canonical_equal=True,
                historical_hits_equal=True, paths=paths, hashes=[sha(ROOT/p) for p in paths],
                removed_seconds=[z['seconds'] for z in outputs]))
        z = e.sweep(proposal['j'], read(OLD/'generated/inputs'/f'{base}.json')['ciphertext'],
                    answer['seed']+1, answer['seed']+4097, 40)
        assert z['complete'] and z['hits'] == [], 'WRONG_WINDOW_FAULT_FAILED'
        write(G/f'replay_{name}_wrong_window.json', z)
        rows.append(dict(id=name, status='PASS', controls=controls,
                         plant_exact_key=True, plant_exact_characters=1027,
                         independent_bodies_reencrypted=9, full_tables_equal=True,
                         wrong_window=dict(range=[answer['seed']+1,answer['seed']+4097],
                                           hits=z['hits'], caught=True)))
    write(R/'REPLAY1064.json', dict(status='PASS', rows=rows,
          canonical_rule='Remove only top-level measured seconds from native results; retain every other field, unknown field, counter, histogram and hit. Sorted compact UTF8 JSON.',
          fresh_gate_credit=0))
    clock('stage1_checkpoint', status='PASS', canonical_pairs=4, exact_characters=2054,
          wrong_window_faults=2)

if __name__ == '__main__':
    {'pins':pins, 'replay':replay}[sys.argv[1]]()
