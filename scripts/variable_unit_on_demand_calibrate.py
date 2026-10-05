"""Fixed whole-book natural controls for the independently audited lazy domains.

No Eye data. Each child has the unchanged 200,000-node / 60-second caps.
STARTED is exclusive and precedes every corpus or planted-fixture read/hash.
"""
import argparse
import hashlib
import importlib.util
import json
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOLVER = 'results/variable_unit_lazy_domains_v1/attempt_02/solver.py'
SOLVER_SHA = 'f6e712b83c0971d190429dabf4e990e1ab06005066aee25e15cd48b062e4b153'
PG = 'scripts/homophonic_source_screen.py'
CASES = {
    'EN': {
        'corpus': 'data/reference_texts/kalevala_english_pg5186.txt',
        'corpus_sha256': 'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017',
        'fixture': 'scratch/variable_unit_natural_calibration_v2/EN_result.json',
        'fixture_sha256': 'b77f2d575704e075f6cb50ded6622c8ee994f27e707ab7ac31252d30c4ad9880',
        'alphabet': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'length': 643025, 'window_start': 417966},
    'FI': {
        'corpus': 'data/reference_texts/kalevala_finnish_pg7000.txt',
        'corpus_sha256': '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631',
        'fixture': 'scratch/variable_unit_natural_calibration_v2/FI_result.json',
        'fixture_sha256': 'feb44a1535a77001b996fc41d251da72c5a0db4004501cb25749ec0c3a0a7b35',
        'alphabet': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6',
        'length': 452976, 'window_start': 294434},
}
SETTINGS = {
    'menu': ['EN', 'FI'], 'source': 'entire normalized book',
    'normalization': 'PG envelope, NFC, uppercase, NFC, exact declared alphabet',
    'plants': 'Unchanged original eight-body natural plants; no resampling.',
    'max_unit_length': 3, 'node_cap': 200000, 'child_timeout_seconds': 60,
    'criterion': 'Literal witnesses must match every used planted key, plaintext and absolute source span. Caps remain UNKNOWN; no tuning or retry.',
    'cases': CASES, 'eye_input': False,
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def module(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def worker(out, language):
    marker = read(out / 'STARTED.json')
    if marker['settings'] != SETTINGS:
        raise ValueError('settings changed')
    for relative, expected in marker['sources'].items():
        if sha((ROOT / relative).read_bytes()) != expected:
            raise ValueError('source changed: ' + relative)
    case = CASES[language]
    corpus = (ROOT / case['corpus']).read_bytes()
    fixture_bytes = (ROOT / case['fixture']).read_bytes()
    if sha(corpus) != case['corpus_sha256'] or sha(fixture_bytes) != case['fixture_sha256']:
        raise ValueError('frozen corpus or fixture identity mismatch')
    fixture = json.loads(fixture_bytes)
    body = module('calibration_pg', PG).pg_body(corpus.decode('utf-8'))
    text = unicodedata.normalize('NFC', unicodedata.normalize('NFC', body).upper())
    text = ''.join(c for c in text if c in case['alphabet'])
    if len(text) != case['length']:
        raise ValueError('normalization mismatch')
    plant = fixture['plant']
    bodies = plant['bodies']
    if len(bodies) != 8 or list(map(len, bodies)) != [98, 102, 117, 101, 136, 123, 118, 119]:
        raise ValueError('plant shape')
    solver = module('calibration_solver', SOLVER)
    began = time.perf_counter()
    result = solver.solve(bodies, [text] * 8, max_unit_length=3, node_cap=200000)
    elapsed = time.perf_counter() - began
    checks, plains, spans = {}, None, None
    if result['status'] == 'MATCHED_FINITE_SOURCE':
        key, places = result['key'], result['placements']
        used = {c for row in bodies for c in row}
        plains = [''.join(key[c] for c in row) for row in bodies]
        spans = [list(places[i]) for i in range(8)]
        expected = [[a + case['window_start'], b + case['window_start']]
                    for a, b in zip(plant['starts'], plant['ends'])]
        checks = {
            'all_used_keys_exact': set(key) == used and all(key[c] == fixture['dictionary'][c] for c in used),
            'all_plaintexts_exact': plains == plant['plaintexts'],
            'all_spans_exact': spans == expected,
            'all_source_slices_exact': len(places) == 8 and all(
                0 <= a < b <= len(text) and text[a:b] == plain for (a, b), plain in zip(spans, plains)),
        }
    elif result['status'] not in ('UNKNOWN_NODE_CAP', 'EXCLUDED_FINITE_SOURCE'):
        raise ValueError('unexpected solver result')
    verified_status = result['status']
    if (result['status'] == 'MATCHED_FINITE_SOURCE' and not all(checks.values())) or result['status'] == 'EXCLUDED_FINITE_SOURCE':
        verified_status = 'CALIBRATION_FAILED'
    record = {'language': language, 'status': verified_status, 'checks': checks,
              'elapsed_solver_seconds': elapsed, 'normalized_sha256': sha(text.encode()),
              'decoded_plaintexts': plains, 'spans': spans, 'solver_result': result,
              'scope': 'Known-answer calibration only; no Eye input.'}
    save(out / (language + '_result.json'), record)
    print(json.dumps({'language': language, 'status': verified_status,
                      'checks': checks, 'nodes': result['nodes'], 'seconds': elapsed}), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    parser.add_argument('--audit')
    parser.add_argument('--worker', choices=tuple(CASES))
    args = parser.parse_args()
    if sys.flags.optimize != 0:
        raise ValueError('assertion optimization must be disabled')
    out = (ROOT / args.output).resolve()
    out.relative_to(ROOT)
    if args.worker:
        worker(out, args.worker)
        return
    audit_path = (ROOT / args.audit).resolve()
    audit = read(audit_path)
    if audit.get('status') != 'PASS' or audit.get('solver_sha256') != SOLVER_SHA:
        raise ValueError('independent audit PASS for this solver required')
    sources = {p.relative_to(ROOT).as_posix(): sha(p.read_bytes()) for p in
               (Path(__file__).resolve(), ROOT / SOLVER, ROOT / PG, audit_path)}
    if sources[SOLVER] != SOLVER_SHA:
        raise ValueError('solver identity mismatch')
    out.mkdir(parents=True, exist_ok=False)
    save(out / 'STARTED.json', {'settings': SETTINGS, 'sources': sources,
                              'created_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())})
    results = []
    for language in SETTINGS['menu']:
        path = out / (language + '_result.json')
        began = time.perf_counter()
        with (out / (language + '.log')).open('xb') as log:
            try:
                process = subprocess.run([sys.executable, str(Path(__file__).resolve()),
                    '--output', str(out.relative_to(ROOT)), '--worker', language],
                    cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, timeout=60)
                if process.returncode:
                    if path.exists():
                        raise RuntimeError('child failed after saving result')
                    save(path, {'status': 'ERROR', 'returncode': process.returncode})
            except subprocess.TimeoutExpired:
                if path.exists():
                    raise RuntimeError('child timed out after saving result')
                save(path, {'status': 'UNKNOWN_PROCESS_CAP', 'seconds': 60})
        result = read(path)
        results.append({'language': language, 'status': result['status'],
                        'checks': result.get('checks', {}), 'elapsed_seconds': time.perf_counter()-began,
                        'result_sha256': sha(path.read_bytes())})
        print(json.dumps(results[-1]), flush=True)
    save(out / 'COMPLETION.json', {'cases': results, 'eye_goal': 'ACTIVE_UNSOLVED'})


if __name__ == '__main__':
    main()
