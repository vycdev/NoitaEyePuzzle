"""Freeze and dispatch the finite 25-cell source menu; benchmark uses synthetic data only."""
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
RUNNER = ROOT / 'scripts/aki_25cell_source_screen.py'
RUNNER_SHA = 'cb791c618fc17bc35a1134bfdfac26b8cbe84d2b2529dbebb33d8ddf614fe7c5'
POLICIES = ['letters_only', 'letters_collapsed_space']
SOURCES = {
    'english': ('data/reference_texts/kalevala_english_pg5186.txt', 'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017'),
    'finnish': ('data/reference_texts/kalevala_finnish_pg7000.txt', '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631'),
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write_new(out, name, value):
    with (out / name).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def load_runner():
    if sha(RUNNER.read_bytes()) != RUNNER_SHA:
        raise ValueError('Frozen runner changed')
    if sys.flags.optimize:
        raise ValueError('Assertions must be enabled')
    spec = importlib.util.spec_from_file_location('frozen_aki_runner', RUNNER)
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    return runner


def benchmark(out):
    runner = load_runner()
    write_new(out, 'STARTED.json', {'started_utc': datetime.now(timezone.utc).isoformat(),
        'wrapper_sha256': sha(Path(__file__).read_bytes()), 'runner_sha256': RUNNER_SHA,
        'actual_or_corpus_access': False, 'seed': 2026100610,
        'source_length': 800000, 'body_lengths': [98,102,117,101,136,123,118,119],
        'phases': [0,1,2], 'seconds': 60,
        'menu': 'Uniform synthetic source over25 letters with24 distinct-map emitted windows inserted consecutively at its tail; scan every body/phase and require all planted witnesses including final eligible offset.'})
    begun = time.monotonic()
    deadline = begun + 60
    rng = random.Random(2026100610)
    alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXY'
    plants = []
    for body, length in enumerate([98,102,117,101,136,123,118,119]):
        values = [rng.randrange(83) for _ in range(length)]
        initial = tuple(rng.sample(alphabet, 25))
        for phase in range(3):
            labels, _ = runner.label_tape(values, phase)
            chars, _ = runner.simulate(initial, values, phase)
            if tuple(initial[i] for i in labels) != chars:
                raise ValueError('Plant simulation disagrees')
            plants.append({'body': body, 'phase': phase, 'labels': labels,
                           'window': ''.join(chars), 'initial': initial, 'values': values})
    prefix_length = 800000 - sum(len(row['window']) for row in plants)
    source = ''.join(rng.choices(alphabet, k=prefix_length)) + ''.join(row['window'] for row in plants)
    offset = prefix_length
    records = []
    for row in plants:
        result = runner.scan_windows(row['labels'], source, deadline=deadline)
        found = [match for match in result['matches'] if match['offset_normalized_codepoints'] == offset]
        expected = {str(i): row['initial'][i] for i in set(row['labels'])}
        if result['status'] != 'COMPLETE':
            write_new(out, 'result.json', {'status': 'UNKNOWN_BENCHMARK_CAP', 'completed': records,
                'last_result': result, 'elapsed_seconds': time.monotonic()-begun})
            print('UNKNOWN_BENCHMARK_CAP')
            return
        if len(found) != 1 or found[0]['mapping'] != expected or not runner.pairwise_oracle(row['labels'], source[offset:offset+len(row['labels'])]):
            raise ValueError('Full-source plant witness missing')
        records.append({'body': row['body'], 'phase': row['phase'], 'offset': offset,
                        'expected_key': expected, 'scan': result})
        offset += len(row['window'])
    if offset != len(source) or time.monotonic() > deadline:
        raise ValueError('Incomplete benchmark or elapsed cap')
    write_new(out, 'result.json', {'status': 'PASS_SYNTHETIC_FULL_SOURCE',
        'records': records, 'source_sha256': sha(source.encode()),
        'source_length': len(source), 'body_events': 914, 'phase_plants': 24,
        'elapsed_seconds': time.monotonic()-begun})
    write_new(out, 'COMPLETION.json', {'status': 'PASS_SYNTHETIC_FULL_SOURCE',
        'runner_sha256': RUNNER_SHA, 'result_sha256': sha((out/'result.json').read_bytes())})
    print(json.dumps({'status': 'PASS_SYNTHETIC_FULL_SOURCE', 'seconds': time.monotonic()-begun}))


def freeze(out):
    runner = load_runner()
    brief = (ROOT / 'scratch/luna_breadth_brief_v3.md').read_text(encoding='utf-8-sig')
    literal = re.findall(r'^SHA256: ([0-9a-f]{64})\s*$', brief, re.M)
    if len(literal) != 1:
        raise ValueError('Expected one literal input SHA in brief')
    manifest_raw = (ROOT / runner.MANIFEST_PATH).read_bytes()
    if sha(manifest_raw) != runner.MANIFEST_SHA:
        raise ValueError('Reference metadata changed')
    manifest = json.loads(manifest_raw)
    marker = {'started_utc': datetime.now(timezone.utc).isoformat(),
        'wrapper_sha256': sha(Path(__file__).read_bytes()), 'runner_sha256': RUNNER_SHA,
        'input_sha256_from_brief': literal[0], 'source_specs': SOURCES, 'policies': POLICIES,
        'permutations': runner.PERMS, 'digits': '[n//25,(n//5)%5,n%5] in forward order',
        'phase_menu': [0,1,2], 'independent_reset_per_body': True,
        'reset_symbols_distinct': True, 'shared_key_asserted': False,
        'seconds_per_case_internal': 60, 'seconds_per_process_external': 60,
        'match_cap_per_body_phase': 5000, 'actual_or_corpus_read_during_freeze': False,
        'case_protocol_sha256': {}}
    for language, (path, expected) in SOURCES.items():
        meta = next(row for row in manifest if row['path'] == path)
        if meta['sha256'] != expected:
            raise ValueError('Public source identity differs from fixed menu')
        for policy in POLICIES:
            destination = out / (language + '_' + policy)
            destination.mkdir(exist_ok=False)
            protocol = {'mode': 'source_screen', 'script_sha256': RUNNER_SHA,
                'wrapper_sha256': sha(Path(__file__).read_bytes()),
                'created_utc': datetime.now(timezone.utc).isoformat(),
                'source_path': path, 'source_sha256': expected, 'source_language': meta['language'],
                'normalization': policy, 'input': {'path': runner.INPUT_PATH, 'sha256': literal[0]},
                'input_hash_origin': 'Literal SHA256 field parsed from scratch/luna_breadth_brief_v3.md before any actual input access',
                'permutations': runner.PERMS, 'body_count': 8, 'body_events': 914,
                'phase_menu': [0,1,2], 'phase_formula': 'Tap19 iff(i+phase)%3==1 else tap3',
                'digits': '[n//25,(n//5)%5,n%5], forward only',
                'independent_reset_per_body': True, 'reset_symbols_distinct': True,
                'match_cap_per_body_phase': 5000, 'time_cap_seconds_per_case': 60.0,
                'scope': 'Complete contiguous normalized-source windows; separate body maps/phases are a relaxation for rejection, not a shared key.',
                'actual_or_corpus_read_before_marker': False}
            write_new(destination, 'STARTED.json', protocol)
            marker['case_protocol_sha256'][destination.name] = sha((destination/'STARTED.json').read_bytes())
    write_new(out, 'MENU_STARTED.json', marker)
    print('FROZEN_WITHOUT_ACTUAL_OR_CORPUS_ACCESS')


def run(out):
    marker = json.loads((out / 'MENU_STARTED.json').read_text(encoding='utf-8'))
    if marker['wrapper_sha256'] != sha(Path(__file__).read_bytes()) or marker['runner_sha256'] != sha(RUNNER.read_bytes()):
        raise ValueError('Frozen dispatch sources changed')
    expected_cases = {language + '_' + policy for language in SOURCES for policy in POLICIES}
    if set(marker.get('case_protocol_sha256', {})) != expected_cases:
        raise ValueError('Frozen case-marker inventory differs from menu')
    for name, expected in marker['case_protocol_sha256'].items():
        if sha((out/name/'STARTED.json').read_bytes()) != expected:
            raise ValueError('Frozen case protocol changed: ' + name)
    results = []
    for language in SOURCES:
        for policy in POLICIES:
            directory = out / (language + '_' + policy)
            output = directory / 'result.json'
            if sha((directory/'STARTED.json').read_bytes()) != marker['case_protocol_sha256'][directory.name]:
                raise ValueError('Case protocol changed before launch')
            if output.exists() or (directory / 'PROCESS.json').exists():
                raise ValueError('Case already attempted')
            command = [sys.executable, str(RUNNER), '--protocol', str(directory/'STARTED.json'), '--output', str(output)]
            try:
                process = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=60)
                item = {'case': [language, policy], 'exit_code': process.returncode,
                        'stdout': process.stdout, 'stderr': process.stderr,
                        'result_sha256': sha(output.read_bytes()) if output.exists() else None}
            except subprocess.TimeoutExpired:
                item = {'case': [language, policy], 'status': 'UNKNOWN_EXTERNAL_CAP',
                        'result_exists': output.exists()}
            write_new(directory, 'PROCESS.json', item)
            results.append(item)
            print(json.dumps(item), flush=True)
    write_new(out, 'PROCESS_COMPLETION.json', {'cases': results})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['benchmark', 'freeze', 'run'])
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    out = args.output.resolve()
    if not out.is_relative_to(ROOT / 'results'):
        raise ValueError('Output must be within results')
    if args.mode != 'run':
        out.mkdir(parents=True, exist_ok=False)
    {'benchmark': benchmark, 'freeze': freeze, 'run': run}[args.mode](out)
