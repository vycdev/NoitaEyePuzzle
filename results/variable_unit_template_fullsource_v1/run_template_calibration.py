"""Run unchanged natural calibration plants through the frozen template solver.
Corpus reads occur only after a per-attempt STARTED marker and PASS receipts.
"""
import contextlib
import hashlib
import importlib.util
import json
import math
import os
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SOLVER = ROOT / 'scratch/variable_unit_template_solver_v1/solver.py'
PG = ROOT / 'scripts/homophonic_source_screen.py'
RUN_REPLAYS = ROOT / 'scratch/variable_unit_template_solver_v1/run_replays.py'
PRODUCER = ROOT / 'scratch/variable_unit_template_solver_v1/COMPLETION.json'
NATURAL_DRIVER = ROOT / 'scratch/variable_unit_natural_calibration_v2/run.py'
NATURAL = {
    'EN': ('data/reference_texts/kalevala_english_pg5186.txt', 'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017', 870311, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'),
    'FI': ('data/reference_texts/kalevala_finnish_pg7000.txt', '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631', 658382, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6'),
}
FIXTURES = {k: ROOT / f'scratch/variable_unit_natural_calibration_v2/{k}_result.json' for k in NATURAL}
CAP = 200000
WALL_SECONDS = 60


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def file_sha(path):
    return sha(path.read_bytes())


def load_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def started_for(stage):
    return HERE / ('attempt_1_window' if stage == 'window' else 'attempt_2_whole') / 'STARTED.json'


def verify_frozen(m):
    for path, expected in m['source_hashes'].items():
        if file_sha(ROOT / path) != expected:
            raise ValueError(f'frozen source changed: {path}')


def worker(stage, lang):
    marker = started_for(stage)
    if not marker.exists():
        raise FileNotFoundError(f'missing exclusive STARTED marker: {marker}')
    m = load_json(marker)
    verify_frozen(m)
    # PASS gates and all source/fixture hashes are checked before corpus access.
    if m['producer_pass'] is not True or m['independent_audit_pass'] is not True:
        raise ValueError('producer or independent source audit is not PASS')
    if stage == 'whole':
        prior = HERE / 'attempt_1_window' / f'{lang}_result.json'
        prev = load_json(prior)
        if prev['status'] != 'MATCHED_FINITE_SOURCE' or not all(prev['checks'].values()):
            raise ValueError('window replay did not pass; whole-source stage is unauthorized')
    entry = next(x for x in m['corpora'] if x['language'] == lang)
    corpus_path = ROOT / entry['path']
    blob = corpus_path.read_bytes()
    got = sha(blob)
    print(json.dumps({'phase':'corpus_read_hashed','language':lang,'bytes':len(blob),'sha256':got}), flush=True)
    if len(blob) != entry['bytes'] or got != entry['sha256']:
        raise ValueError('corpus bytes/hash mismatch')
    spec = importlib.util.spec_from_file_location('template_pg_helper', PG)
    pg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pg)
    body = pg.pg_body(blob.decode('utf-8', errors='strict'))
    normalized = unicodedata.normalize('NFC', unicodedata.normalize('NFC', body).upper())
    normalized = ''.join(c for c in normalized if c in entry['alphabet'])
    if len(normalized) != entry['normalized_length']:
        raise ValueError(f'normalized length mismatch: {len(normalized)}')
    if stage == 'window':
        source = normalized[entry['window_start']:entry['window_start'] + 8000]
        if len(source) != 8000:
            raise ValueError('fixed source window unavailable')
    else:
        source = normalized
    fixture = load_json(FIXTURES[lang])
    plant = fixture['plant']
    bodies = plant['bodies']
    if plant['status'] != 'PLANTED' or len(bodies) != 8:
        raise ValueError('fixed planted bodies unavailable')
    sys.path.insert(0, str(SOLVER.parent))
    import solver
    output_dir = marker.parent
    log_path = output_dir / f'{lang}_solver.log'
    old_stdout = sys.stdout
    with log_path.open('w', encoding='utf-8') as log:
        class Tee:
            def write(self, text):
                old_stdout.write(text); log.write(text); self.flush()
            def flush(self):
                old_stdout.flush(); log.flush()
        sys.stdout = Tee()
        try:
            print(json.dumps({'phase':'solver_start','language':lang,'stage':stage,'source_chars':len(source),'node_cap':CAP}), flush=True)
            begin = time.monotonic()
            result = solver.solve(bodies, [source] * len(bodies), max_unit_length=3, node_cap=CAP)
            elapsed = time.monotonic() - begin
            print(json.dumps({'phase':'solver_return','status':result['status'],'nodes':result['nodes'],'elapsed_seconds':elapsed}), flush=True)
        finally:
            sys.stdout = old_stdout
    if result['status'] == 'MATCHED_FINITE_SOURCE':
        solver.verify(bodies, [source] * len(bodies), result, max_unit_length=3)
    decoded = None if result['key'] is None else [''.join(result['key'][c] for c in b) for b in bodies]
    used = sorted({c for b in bodies for c in b})
    key_exact = bool(result['key'] is not None and all(result['key'].get(c) == fixture['dictionary'][c] for c in used))
    plaintext_exact = decoded == plant['plaintexts']
    placements = result['placements']
    literal_checks = []
    normalized_starts = []
    if result['status'] == 'MATCHED_FINITE_SOURCE':
        for i, (cipher, plain) in enumerate(zip(bodies, decoded)):
            lo, hi = placements[i]
            literal = source[lo:hi] == plain and plain == ''.join(result['key'][c] for c in cipher)
            literal_checks.append(literal)
            normalized_starts.append(lo)
    actual_spans = [list(placements[i]) for i in range(len(bodies))] if placements is not None else []
    base_offset = entry['window_start'] if stage == 'whole' else 0
    expected_spans = [[plant['starts'][i] + base_offset, plant['ends'][i] + base_offset] for i in range(len(bodies))]
    offsets_exact = actual_spans == expected_spans
    checks = {'planted_key_used_labels_exact':key_exact, 'planted_plaintexts_exact':plaintext_exact,
              'all_returned_witnesses_literal':bool(literal_checks) and all(literal_checks),
              'planted_offsets_exact':offsets_exact}
    out = {'schema':'variable-unit-template-natural-result-v1','language':lang,'stage':stage,
           'status':result['status'],'node_cap':CAP,'elapsed_seconds':elapsed,
           'source_path':entry['path'],'source_sha256':got,'normalized_length':len(normalized),
           'source_chars_searched':len(source),'window_start':entry.get('window_start') if stage=='window' else None,
           'dictionary_sha256':fixture['dictionary_sha256'],'used_labels':used,
           'checks':checks,'normalized_starts':normalized_starts,'actual_spans':actual_spans,'expected_spans':expected_spans,'planted_starts':plant['starts'],
           'decoded_plaintexts':decoded,'literal_checks':literal_checks,'solver_result':result,
           'log_path':str(log_path.relative_to(ROOT))}
    (output_dir / f'{lang}_result.json').write_text(json.dumps(out, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({'phase':'result_saved','language':lang,'stage':stage,'status':out['status'],'checks':checks,'nodes':result['nodes']}), flush=True)


def coordinator(stage):
    marker = started_for(stage)
    if not marker.exists():
        raise FileNotFoundError('create exclusive STARTED marker after source/audit PASS before running')
    m = load_json(marker)
    verify_frozen(m)
    if m['producer_pass'] is not True or m['independent_audit_pass'] is not True:
        raise ValueError('producer or audit PASS gate missing')
    results = []
    for lang in ('EN','FI'):
        dest = marker.parent
        cmd = [sys.executable, str(Path(__file__).resolve()), '--worker', stage, lang]
        try:
            p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=WALL_SECONDS)
            (dest / f'{lang}_process.log').write_text(p.stdout + p.stderr, encoding='utf-8')
            if p.returncode != 0:
                status = 'PROCESS_ERROR'
                detail = (p.stdout + p.stderr)[-4000:]
                (dest / f'{lang}_process_status.json').write_text(json.dumps({'status':status,'detail':detail},indent=2)+'\n',encoding='utf-8')
                results.append({'language':lang,'status':status})
            else:
                saved = load_json(dest / f'{lang}_result.json')
                results.append({'language':lang,'status':saved['status'],'checks':saved['checks']})
        except subprocess.TimeoutExpired as exc:
            out = exc.stdout or ''; err = exc.stderr or ''
            if isinstance(out, bytes): out = out.decode('utf-8',errors='replace')
            if isinstance(err, bytes): err = err.decode('utf-8',errors='replace')
            (dest / f'{lang}_process.log').write_text(out + err, encoding='utf-8')
            timeout = {'language':lang,'status':'UNKNOWN_TIMEOUT','seconds':WALL_SECONDS,'latest_phase_log':(out+err)[-2000:]}
            (dest / f'{lang}_process_status.json').write_text(json.dumps(timeout,indent=2)+'\n',encoding='utf-8')
            results.append(timeout)
            break
    status = 'PASS_BOTH' if all(x['status']=='MATCHED_FINITE_SOURCE' and all(x.get('checks',{}).values()) for x in results) else 'INCOMPLETE_OR_UNKNOWN'
    (marker.parent/'COMPLETION.json').write_text(json.dumps({'status':status,'stage':stage,'results':results},indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':status,'results':results}),flush=True)


if __name__ == '__main__':
    if len(sys.argv) >= 2 and sys.argv[1] == '--worker':
        worker(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 2 and sys.argv[1] in ('window','whole'):
        coordinator(sys.argv[1])
    else:
        raise SystemExit('usage: run_template_calibration.py window|whole | --worker window|whole EN|FI')
