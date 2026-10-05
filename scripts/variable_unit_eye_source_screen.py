"""Frozen finite-source variable-unit experiment, first eight Eye bodies only.

This driver is separate from the matcher. A capped run is UNKNOWN; a full
witness or finite exhaustion concerns only these exact texts and conventions.
"""
import argparse
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / 'scratch/luna_first_eight_input_v1.json'
BRIEF = ROOT / 'scratch/luna_breadth_brief_v3.md'
PG = ROOT / 'scripts/homophonic_source_screen.py'
REFERENCES = {
    'EN': ('data/reference_texts/kalevala_english_pg5186.txt',
           'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017',
           'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 643025),
    'FI': ('data/reference_texts/kalevala_finnish_pg7000.txt',
           '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631',
           'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6', 452976),
}
SETTINGS = {
    'model': 'One shared arbitrary label-to-nonempty-string map, lengths 1..3; homophones allowed. Each of eight complete decoded bodies is a substring of one common finite source.',
    'menu': [[language, direction] for language in ('EN', 'FI')
             for direction in ('forward', 'reverse')],
    'direction': 'Identity or full token-order reversal independently within every body, same direction for all eight. No digit reinterpretation.',
    'body_policy': 'Exactly the isolated eight body_rows; initial markers omitted; no ninth input.',
    'normalization': 'Exact PG envelope, NFC then uppercase then NFC, retain only exact declared language alphabet.',
    'max_unit_length': 3, 'node_cap': 200000,
    'process_cap_seconds': 60,
    'process_cap_scope': 'Entire child: source binding checks, input/corpus read, normalization, indexing, search and full witness validation.',
    'decision': 'MATCHED_FINITE_SOURCE only with all eight literal witnesses; EXCLUDED_FINITE_SOURCE only exhaustive solver termination; any cap UNKNOWN. A match needs independent scrutiny and later ninth prediction; it is not a solved-puzzle claim.',
    'data_reuse': 'First eight are extensively reused research data, not untouched validation.',
    'references': {k: {'path': v[0], 'expected_sha256': v[1], 'alphabet': v[2], 'normalized_length': v[3]}
                   for k, v in REFERENCES.items()},
    'randomness': 'None; no adaptation or retry based on results.',
}


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def save(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def import_file(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def worker(out, language, direction):
    marker = json.loads((out / 'STARTED.json').read_text(encoding='utf-8'))
    if marker['settings'] != SETTINGS:
        raise ValueError('settings changed')
    for path, expected in marker['sources'].items():
        if sha((ROOT / path).read_bytes()) != expected:
            raise ValueError('frozen source changed: ' + path)
    raw = INPUT.read_bytes()
    if sha(raw) != marker['input_expected_sha256_from_brief']:
        raise ValueError('isolated input identity')
    rows = json.loads(raw)['body_rows']
    bodies = [values for _, values in rows]
    if len(rows) != 8 or sum(map(len, bodies)) != 914:
        raise ValueError('isolated body shape')
    if any(type(c) is not int or not 0 <= c < 83 for body in bodies for c in body):
        raise ValueError('isolated label range')
    if direction == 'reverse':
        bodies = [body[::-1] for body in bodies]
    relative, expected, alphabet, normalized_length = REFERENCES[language]
    corpus = (ROOT / relative).read_bytes()
    if sha(corpus) != expected:
        raise ValueError('corpus identity')
    pg = import_file('finite_source_pg', PG)
    body = pg.pg_body(corpus.decode('utf-8', errors='strict'))
    normalized = unicodedata.normalize('NFC', unicodedata.normalize('NFC', body).upper())
    text = ''.join(c for c in normalized if c in alphabet)
    if len(text) != normalized_length:
        raise ValueError('normalized source length')
    print(json.dumps({'phase': 'source_ready', 'language': language,
                      'direction': direction, 'characters': len(text)}), flush=True)
    solver = import_file('finite_source_solver', ROOT / marker['solver'])
    started = time.perf_counter()
    result = solver.solve(bodies, [text] * 8, max_unit_length=3, node_cap=200000)
    if result['status'] not in ('MATCHED_FINITE_SOURCE', 'EXCLUDED_FINITE_SOURCE', 'UNKNOWN_NODE_CAP'):
        raise ValueError('unexpected solver status')
    plaintexts = None
    if result['status'] == 'MATCHED_FINITE_SOURCE':
        key, places = result['key'], result['placements']
        labels = {c for codes in bodies for c in codes}
        if set(key) != labels or set(places) != set(range(8)):
            raise ValueError('incomplete key or placements')
        if any(not isinstance(unit, str) or not 1 <= len(unit) <= 3 for unit in key.values()):
            raise ValueError('unit length')
        plaintexts = [''.join(key[c] for c in codes) for codes in bodies]
        for i, plain in enumerate(plaintexts):
            lo, hi = places[i]
            if not 0 <= lo < hi <= len(text) or text[lo:hi] != plain:
                raise ValueError('literal full-body mismatch')
    elif result['key'] is not None or result['placements'] is not None:
        raise ValueError('nonmatch contains a key')
    record = {'status': result['status'], 'language': language, 'direction': direction,
              'input_sha256': sha(raw), 'reference_sha256': sha(corpus),
              'normalized_source_sha256': sha(text.encode('utf-8')),
              'normalized_characters': len(text), 'body_names': [name for name, _ in rows],
              'solver_seconds': time.perf_counter() - started,
              'solver_result': result, 'plaintexts': plaintexts,
              'scope': SETTINGS['model'], 'eye_solution': False}
    save(out / f'{language}_{direction}_result.json', record)
    print(json.dumps({'phase': 'complete', 'status': record['status'],
                      'nodes': result.get('nodes')}), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--solver', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--worker', nargs=2, metavar=('LANGUAGE', 'DIRECTION'))
    args = parser.parse_args()
    out = ROOT / args.output
    if args.worker:
        if list(args.worker) not in SETTINGS['menu']:
            raise ValueError('not in fixed menu')
        worker(out, *args.worker)
        return
    if sys.flags.optimize != 0:
        raise ValueError('optimization must be disabled')
    solver = (ROOT / args.solver).resolve()
    solver_relative = solver.relative_to(ROOT).as_posix()
    brief = BRIEF.read_text(encoding='utf-8-sig')
    expected = re.search(r'^SHA256: ([0-9a-f]{64})$', brief, re.MULTILINE).group(1)
    sources = {p.relative_to(ROOT).as_posix(): sha(p.read_bytes())
               for p in (Path(__file__).resolve(), solver, PG)}
    out.mkdir(parents=True, exist_ok=False)
    save(out / 'STARTED.json', {'settings': SETTINGS, 'sources': sources,
         'solver': solver_relative, 'input_expected_sha256_from_brief': expected,
         'created_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
         'input_and_reference_read_after_marker': True})
    statuses = []
    for language, direction in SETTINGS['menu']:
        result_path = out / f'{language}_{direction}_result.json'
        log = out / f'{language}_{direction}.log'
        began = time.perf_counter()
        with log.open('xb') as stream:
            try:
                process = subprocess.run([sys.executable, str(Path(__file__).resolve()),
                    '--solver', solver_relative, '--output', args.output,
                    '--worker', language, direction], cwd=ROOT, timeout=60,
                    stdout=stream, stderr=subprocess.STDOUT)
                if process.returncode:
                    if result_path.exists():
                        raise RuntimeError('child failed after writing a result; inspect manually')
                    save(result_path, {'status': 'ERROR', 'returncode': process.returncode})
            except subprocess.TimeoutExpired:
                if result_path.exists():
                    raise RuntimeError('timeout after result write; inspect manually')
                save(result_path, {'status': 'UNKNOWN_PROCESS_CAP', 'seconds': 60,
                     'phase_evidence': log.name})
        result = json.loads(result_path.read_text(encoding='utf-8'))
        statuses.append({'language': language, 'direction': direction,
                         'status': result['status'], 'elapsed_seconds': time.perf_counter() - began,
                         'result_sha256': sha(result_path.read_bytes())})
        print(json.dumps(statuses[-1]), flush=True)
    save(out / 'COMPLETION.json', {'cases': statuses, 'eye_goal': 'ACTIVE_UNSOLVED'})


if __name__ == '__main__':
    main()
