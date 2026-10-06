"""Finite shared-key, one-null source screen; calibration is a separate command."""
from datetime import datetime, timezone
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
CAL = ROOT / 'results/homophonic_null_natural_v1/attempt_06/calibrate.py'
CAL_SHA = '2f945e682e8fae9cdf05bce2dab595fa57421476853157f5a98001ece956b9c6'
ORACLE = ROOT / 'results/homophonic_null_corrected_controls_v1/check.py'
ORACLE_SHA = '44ff675051e16ff5ef80778579da738e25114e65e7dd437f11f0922dbfe25234'
BRIEF = ROOT / 'scratch/luna_breadth_brief_v3.md'
INPUT = ROOT / 'scratch/luna_first_eight_input_v1.json'
SOURCES = {
    'english': ('data/reference_texts/kalevala_english_pg5186.txt', 'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017'),
    'finnish': ('data/reference_texts/kalevala_finnish_pg7000.txt', '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631'),
}
MENU = [(language, direction) for language in SOURCES for direction in ('forward', 'reverse')]
CAPS = {'seconds_per_case': 60, 'local_matches_per_body_per_q': 5000,
        'join_nodes_per_case': 2_000_000, 'witnesses_per_case': 1000}
MODEL = {
    'null': 'Exactly one observed label emits empty output everywhere',
    'key': 'Every other observed label emits one fixed character shared across all bodies; homophones allowed',
    'source': 'Each complete projected body is a contiguous source window, all eligible starts; overlaps allowed',
    'normalization': 'Inside PG envelope; NFC, uppercase, NFC; Unicode alphabetic codepoints only',
    'admissibility': 'Each projected body nonempty; at least two distinct emitted characters overall',
    'scope': 'First eight bodies reused, initial markers omitted; no ninth or unknown-source/language exclusion',
    'direction': 'One common forward or reversed ciphertext order; forward normalized source',
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write_new(out, name, value):
    with (out / name).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


def dependencies():
    found = {str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in (CAL, ORACLE)}
    if found[str(CAL.relative_to(ROOT))] != CAL_SHA or found[str(ORACLE.relative_to(ROOT))] != ORACLE_SHA:
        raise ValueError('Pinned matcher/oracle source changed')
    if sys.flags.optimize:
        raise ValueError('Assertions must remain enabled')
    return found


def match(bodies, source, deadline, cal):
    """Enumerate all q/window/shared-key witnesses, with necessary-condition pruning."""
    if not bodies or any(not body for body in bodies):
        raise ValueError('Nonempty cipher bodies required')
    gaps = cal.build_equal_gap_bits(source, max(map(len, bodies)) - 1, deadline)
    witnesses = set()
    records = []
    join_nodes = 0
    for null in sorted({v for body in bodies for v in body}):
        options = []
        counts = [None] * len(bodies)
        first_empty = None
        lengths = [len(body) - body.count(null) for body in bodies]
        for i, body in enumerate(bodies):
            if time.monotonic() > deadline:
                raise cal.BudgetUnknown('Time limit during candidate-null scan')
            local = cal.local_matches([v for v in body if v != null], source, gaps, deadline)
            counts[i] = len(local)
            if not local:
                first_empty = i
                break
            options.append(local)
        record = {'null': null, 'projected_lengths': lengths, 'local_counts': counts,
                  'first_empty_body': first_empty, 'complete_witnesses': 0}
        records.append(record)
        if first_empty is not None:
            continue
        order = sorted(range(len(bodies)), key=lambda i: (len(options[i]), i))

        def join(level, key, starts):
            nonlocal join_nodes
            if time.monotonic() > deadline:
                raise cal.BudgetUnknown('Time limit during shared-key join')
            if level == len(order):
                if len(set(key.values())) >= 2:
                    witness = (null, tuple(starts), tuple(sorted(key.items())))
                    witnesses.add(witness)
                    record['complete_witnesses'] += 1
                    if len(witnesses) > CAPS['witnesses_per_case']:
                        raise cal.BudgetUnknown('Complete witness cap')
                return
            body_index = order[level]
            for start, local in options[body_index]:
                join_nodes += 1
                if join_nodes > CAPS['join_nodes_per_case']:
                    raise cal.BudgetUnknown('Shared-key join cap')
                if all(label not in key or key[label] == char for label, char in local):
                    merged = dict(key)
                    merged.update(local)
                    located = starts.copy()
                    located[body_index] = start
                    join(level + 1, merged, located)
        join(0, {}, [None] * len(bodies))
    return {'witnesses': sorted(witnesses), 'null_cases': records, 'join_nodes': join_nodes,
            'dynamic_max_gap': max(map(len, bodies)) - 1}


def controls(out):
    deps = dependencies()
    write_new(out, 'STARTED.json', {'started_utc': datetime.now(timezone.utc).isoformat(),
        'source_sha256': sha(Path(__file__).read_bytes()), 'dependencies': deps,
        'seed': 2026100603, 'cases': 100, 'actual_input_access': False,
        'menu': 'Exact key-enumeration comparison on 100 tiny two-body cases; corrected planted witness; three provable negatives; 137-character final-offset window with equality gap136; PG normalization; two saved full-size plants re-matched against joined saved windows.',
        'seconds': 60})
    begun = time.monotonic()
    deadline = begun + 60
    cal = module('calibrated_null_index', CAL)
    oracle = module('null_key_oracle', ORACLE)
    rng = random.Random(2026100603)
    results = []
    for index in range(100):
        source = ''.join(rng.choice('ABC') for _ in range(7))
        bodies = [[rng.randrange(4) for _ in range(rng.randrange(3, 7))] for _ in range(2)]
        found = match(bodies, source, deadline, cal)['witnesses']
        expected = oracle.oracle_by_keys(bodies, source)
        if found != expected:
            raise ValueError('Tiny key-oracle mismatch ' + str(index))
        results.append({'index': index, 'source': source, 'bodies': bodies, 'witnesses': len(found)})
    source, bodies, planted = oracle.encoded_fixture()
    positive = match(bodies, source, deadline, cal)['witnesses']
    if positive != oracle.oracle_by_keys(bodies, source) or planted not in positive:
        raise ValueError('Complete planted witness mismatch')
    for name, cipher, reference in [
        ('shared-key-conflict', [[0, 7, 1], [1, 7, 0]], 'AB'),
        ('two-nulls-required', [[0, 7, 1, 8]], 'AB'),
        ('one-character-degeneracy', [[0, 7, 0, 7], [0, 7, 0]], 'AAAAAAAA')]:
        if match(cipher, reference, deadline, cal)['witnesses'] or oracle.oracle_by_keys(cipher, reference):
            raise ValueError('Negative failed: ' + name)
    # Projected length137, repeated label at distance136, final eligible start2.
    long_word = 'A' + 'B' * 135 + 'A'
    long_body = [0] + [1] * 135 + [0, 7]
    long_found = match([long_body], 'CC' + long_word, deadline, cal)
    long_planted = (7, (2,), ((0, 'A'), (1, 'B')))
    if long_planted not in long_found['witnesses'] or long_found['dynamic_max_gap'] != 137:
        raise ValueError('Long-gap/final-window control failed')
    envelope = ('*** START OF THE PROJECT GUTENBERG EBOOK TEST ***\r\n'
                'A\u0308! b 42\n*** END OF THE PROJECT GUTENBERG EBOOK TEST ***\r\n').encode('utf-8')
    if cal.normalize_source(envelope) != 'ÄB':
        raise ValueError('Normalization control failed')
    plants = []
    for language in SOURCES:
        saved = json.loads((CAL.parent / (language + '_result.json')).read_text(encoding='utf-8-sig'))
        windows = saved['source_windows']
        source = ''.join(windows)
        starts = tuple(sum(map(len, windows[:i])) for i in range(len(windows)))
        expected_key = tuple(sorted((int(k), v) for k, v in saved['planted_key'].items()))
        expected = (saved['planted_null_label'], starts, expected_key)
        found = match(saved['ciphertexts'], source, deadline, cal)
        if expected not in found['witnesses']:
            raise ValueError('Saved full-size positive failed: ' + language)
        plants.append({'language': language, 'events': sum(map(len, saved['ciphertexts'])),
                       'witness_count': len(found['witnesses']), 'full_planted_witness': True})
    if time.monotonic() > deadline:
        raise cal.BudgetUnknown('Control total time cap')
    write_new(out, 'result.json', {'status': 'PASS_SYNTHETIC_ONLY', 'tiny_cases': results,
        'tiny_positive_witnesses': len(positive), 'negative_cases': 3,
        'long_gap_and_final_offset': 'PASS', 'normalization': 'PASS', 'plants': plants,
        'scope': 'Constructed controls and saved-window plants only; full public sources not read',
        'elapsed_seconds': time.monotonic() - begun})
    write_new(out, 'COMPLETION.json', {'status': 'PASS_SYNTHETIC_ONLY',
        'result_sha256': sha((out / 'result.json').read_bytes()),
        'source_sha256': sha(Path(__file__).read_bytes())})


def case(out, language, direction):
    deps = dependencies()
    literal = re.findall(r'^SHA256: ([0-9a-f]{64})\s*$', BRIEF.read_text(encoding='utf-8-sig'), re.M)
    if len(literal) != 1:
        raise ValueError('Cannot obtain unique literal input SHA from brief')
    source_path, source_sha = SOURCES[language]
    write_new(out, 'STARTED.json', {'started_utc': datetime.now(timezone.utc).isoformat(),
        'source_sha256': sha(Path(__file__).read_bytes()), 'dependencies': deps,
        'model': MODEL, 'complete_menu': MENU, 'case': [language, direction], 'caps': CAPS,
        'input_path': str(INPUT.relative_to(ROOT)), 'input_sha256_from_brief': literal[0],
        'public_source': {'path': source_path, 'sha256': source_sha},
        'decision': 'EXHAUSTED_NO_WITNESS only after every observed null candidate is disproved; any cap/error UNKNOWN; any witness requires independent validation, not a solution claim.'})
    begun = time.monotonic()
    actual_read = False
    try:
        cal = module('calibrated_null_index', CAL)
        raw = INPUT.read_bytes()
        actual_read = True
        if sha(raw) != literal[0]:
            raise ValueError('Actual input hash differs from brief')
        rows = json.loads(raw)['body_rows']
        bodies = [body for name, body in rows]
        if len(bodies) != 8 or sum(map(len, bodies)) != 914 or any(type(v) is not int for b in bodies for v in b) or {v for b in bodies for v in b} != set(range(83)):
            raise ValueError('Actual dimensions/label domain mismatch')
        if direction == 'reverse':
            bodies = [list(reversed(body)) for body in bodies]
        public = (ROOT / source_path).read_bytes()
        if sha(public) != source_sha:
            raise ValueError('Public source hash mismatch')
        source = cal.normalize_source(public)
        result = match(bodies, source, begun + 60, cal)
        if time.monotonic() > begun + 60:
            raise cal.BudgetUnknown('Case time cap')
        result.update(status='COMPLETE_WITH_WITNESSES' if result['witnesses'] else 'EXHAUSTED_NO_WITNESS',
            language=language, direction=direction, body_names=[name for name, body in rows],
            body_lengths=list(map(len, bodies)), normalized_source_length=len(source),
            normalized_source_sha256=sha(source.encode('utf-8')), source_sha256=source_sha,
            input_sha256=literal[0], elapsed_seconds=time.monotonic()-begun,
            actual_input_read=actual_read, scope=MODEL)
    except Exception as exc:
        result = {'status': 'UNKNOWN', 'error_type': type(exc).__name__, 'reason': str(exc),
                  'actual_input_read': actual_read, 'elapsed_seconds': time.monotonic()-begun}
    write_new(out, 'result.json', result)
    write_new(out, 'COMPLETION.json', {'status': result['status'],
        'result_sha256': sha((out / 'result.json').read_bytes()),
        'source_sha256': sha(Path(__file__).read_bytes())})
    print(json.dumps({k: result[k] for k in ('status', 'elapsed_seconds')}))


def run_menu(out):
    deps = dependencies()
    write_new(out, 'MENU_STARTED.json', {'source_sha256': sha(Path(__file__).read_bytes()),
        'dependencies': deps, 'menu': MENU, 'model': MODEL, 'caps': CAPS,
        'external_seconds_per_case': 60, 'started_utc': datetime.now(timezone.utc).isoformat()})
    results = []
    for language, direction in MENU:
        destination = out / (language + '_' + direction)
        command = [sys.executable, str(Path(__file__).resolve()), 'case', '--output', str(destination),
                   '--language', language, '--direction', direction]
        try:
            process = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=60)
            results.append({'case': [language, direction], 'exit_code': process.returncode,
                            'stdout': process.stdout, 'stderr': process.stderr})
        except subprocess.TimeoutExpired:
            results.append({'case': [language, direction], 'status': 'UNKNOWN_EXTERNAL_CAP'})
    write_new(out, 'PROCESS_COMPLETION.json', {'processes': results})
    print(json.dumps(results))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['controls', 'case', 'menu'])
    parser.add_argument('--output', required=True)
    parser.add_argument('--language', choices=list(SOURCES))
    parser.add_argument('--direction', choices=['forward', 'reverse'])
    args = parser.parse_args()
    out = Path(args.output).resolve()
    if not out.is_relative_to(ROOT / 'results'):
        raise ValueError('Fresh output must be inside repository results')
    out.mkdir(parents=True, exist_ok=False)
    if args.mode == 'controls':
        controls(out)
        print('PASS_SYNTHETIC_ONLY')
    elif args.mode == 'case':
        if args.language is None or args.direction is None:
            raise ValueError('Case requires language and direction')
        case(out, args.language, args.direction)
    else:
        run_menu(out)
