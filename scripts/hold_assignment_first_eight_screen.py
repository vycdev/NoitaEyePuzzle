"""Bounded 83-hold screen for the cached distinct-address necessary bound.

This is a prepared runner, not authorization to execute it. Before invocation,
the parent must create results/hold_assignment_first_eight_screen_v1/STARTED.json
with the exact schema checked below and PASS receipts for all four gates.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = Path(__file__).resolve()
INPUT = ROOT / 'scratch' / 'luna_first_eight_input_v1.json'
OUT = ROOT / 'results' / 'hold_assignment_first_eight_screen_v1'
STARTED = OUT / 'STARTED.json'
INPUT_SHA256 = 'f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
MODEL = ROOT / 'scripts' / 'general_orbit_probe.py'
OPTIMIZED = ROOT / 'results' / 'hold_assignment_bound_optimized_v1' / 'optimized_calibrate.py'
EXPECTED_MODEL_SHA256 = '31df6a9f0d4fb3fcdd848f400507738305053a0624451eb965344f9ac0b99fcc'
EXPECTED_OPTIMIZED_SHA256 = 'ec743532902b19fa9119ac318c9048785e7216f2ce092f3fc5aec949ee9fb4ac'
SIZE = 83
TOTAL = 82
HOLDS = list(range(SIZE))
GATE_NAMES = {
    'toy_independent_controls',
    'physical_calibration',
    'optimized_controls',
    'physical_independent_audit',
}


def sha256_path(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def load_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f'cannot import pinned dependency: {path}')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def verify_gate_receipts(menu: dict) -> None:
    receipts = menu.get('gate_receipts')
    if not isinstance(receipts, list):
        raise RuntimeError('STARTED gate_receipts must be a list')
    by_name = {item.get('name'): item for item in receipts if isinstance(item, dict)}
    if set(by_name) != GATE_NAMES:
        raise RuntimeError(f'gate receipts must be exactly {sorted(GATE_NAMES)}')
    for name in sorted(GATE_NAMES):
        item = by_name[name]
        if item.get('status') != 'PASS' or not item.get('path'):
            raise RuntimeError(f'gate is not PASS: {name}')
        path = (ROOT / item['path']).resolve()
        if ROOT.resolve() not in path.parents:
            raise RuntimeError(f'gate path escapes workspace: {name}')
        if sha256_path(path) != item.get('sha256'):
            raise RuntimeError(f'gate hash mismatch: {name}')
        if path.suffix.lower() == '.json':
            receipt = load_json(path)
            if not isinstance(receipt, dict) or receipt.get('status') != 'PASS':
                raise RuntimeError(f'gate JSON lacks top-level PASS status: {name}')


def verify_started() -> dict:
    if not STARTED.is_file():
        raise RuntimeError('parent STARTED marker is missing; input has not been read')
    menu = load_json(STARTED)
    if sha256_path(MODEL) != EXPECTED_MODEL_SHA256:
        raise RuntimeError('model dependency bytes changed before input access')
    if sha256_path(OPTIMIZED) != EXPECTED_OPTIMIZED_SHA256:
        raise RuntimeError('optimized dependency bytes changed before input access')
    expected = {
        'runner_source_sha256': sha256_path(SCRIPT),
        'input_path': 'scratch/luna_first_eight_input_v1.json',
        'input_sha256': INPUT_SHA256,
        'model_source_sha256': EXPECTED_MODEL_SHA256,
        'optimized_source_sha256': EXPECTED_OPTIMIZED_SHA256,
        'hold_menu': HOLDS,
        'workers': 3,
        'per_hold_timeout_seconds': 60,
        'retry_count': 0,
        'unknown_policy': 'retain UNKNOWN; do not skip or retry',
        'aggregate_policy': 'minimum only if all 83 holds are terminal VALID_BOUND or FORBIDDEN_HOLD',
        'scope': 'fixed-hold/common-reset/arbitrary-base/nonhold-code support; no plaintext motifs or key recovery',
    }
    for key, value in expected.items():
        if menu.get(key) != value:
            raise RuntimeError(f'STARTED mismatch for {key}: expected {value!r}')
    if menu.get('gate_status') != 'PASS':
        raise RuntimeError('gate_status is not PASS')
    verify_gate_receipts(menu)
    source_hashes = menu.get('source_hashes')
    if source_hashes != {
        'runner': sha256_path(SCRIPT),
        'model': EXPECTED_MODEL_SHA256,
        'optimized_bound': EXPECTED_OPTIMIZED_SHA256,
    }:
        raise RuntimeError('source_hashes do not match pinned runner and dependencies')
    return menu


def read_checked_input(menu: dict) -> tuple[dict, dict[str, list[int]]]:
    # This is the first read/hash of the isolated input. Call only after the
    # parent STARTED and prerequisite gate receipts have been verified.
    blob = INPUT.read_bytes()
    digest = hashlib.sha256(blob).hexdigest()
    if digest != INPUT_SHA256 or digest != menu['input_sha256']:
        raise RuntimeError('isolated input hash mismatch')
    data = json.loads(blob.decode('utf-8-sig'))
    rows = data.get('body_rows')
    if not isinstance(rows, list) or len(rows) != 8:
        raise RuntimeError('input must contain exactly eight body_rows')
    bodies: dict[str, list[int]] = {}
    for row in rows:
        if not isinstance(row, list) or len(row) != 2:
            raise RuntimeError('malformed body_rows pair')
        name, values = row
        if not isinstance(name, str) or name in bodies or not isinstance(values, list):
            raise RuntimeError('invalid or duplicate body row')
        if any(type(value) is not int or value < 0 or value >= SIZE for value in values):
            raise RuntimeError(f'invalid numeric label in body {name}')
        bodies[name] = values
    if sum(map(len, bodies.values())) != 914:
        raise RuntimeError('input must contain exactly914 body labels')
    return data, bodies


def hold_record(hold: int) -> dict:
    menu = verify_started()
    _, bodies = read_checked_input(menu)
    model = load_module('hold_screen_general_orbit_model', MODEL)
    optimized = load_module('hold_screen_cached_pairwise_bound', OPTIMIZED)
    times, forbidden = model.times_for(bodies, hold, SIZE)
    identity = {
        'hold': hold,
        'input_sha256': menu['input_sha256'],
        'model_source_sha256': EXPECTED_MODEL_SHA256,
        'optimized_source_sha256': EXPECTED_OPTIMIZED_SHA256,
        'scope': 'first-eight numeric body labels only; no plaintext or language inference',
    }
    if times is None:
        return {**identity, 'status': 'FORBIDDEN_HOLD',
                'literal_certificate': forbidden,
                'disposition': 'fixed-hold transition is contradicted at the recorded first forbidden selection'}
    expected_labels = set(range(SIZE)) - {hold}
    missing = sorted(expected_labels - set(times))
    extra = sorted(set(times) - expected_labels)
    if missing or extra:
        return {**identity, 'status': 'UNKNOWN', 'reason': 'missing or unexpected frame labels; no unseen-coordinate extension used',
                'missing_nonhold_labels': missing, 'unexpected_labels': extra,
                'observed_times': {str(label): sorted(values) for label, values in sorted(times.items())}}

    heavy = sorted(times, key=lambda label: (-len(times[label]), label))[:4]
    costs, _basic = model.costs_for(times, heavy, TOTAL, {})
    old_result = model.partition_dp(costs, TOTAL, len(heavy))
    if old_result is None:
        return {**identity, 'status': 'UNKNOWN', 'reason': 'four-heavy DP has no terminal result',
                'observed_times': {str(label): sorted(values) for label, values in sorted(times.items())}}
    old_bound, old_witness = old_result
    new_bound, new_meta = optimized.optimized_bound(sorted(times), times)
    combined = max(old_bound, new_bound)
    cycle_matrix = [
        [costs.get((length, mask)) for mask in range(1 << len(heavy))]
        for length in range(1, TOTAL + 1)
    ]
    return {
        **identity,
        'status': 'VALID_BOUND',
        'observed_nonhold_labels': len(times),
        'observed_times': {str(label): sorted(values) for label, values in sorted(times.items())},
        'four_heavy': {
            'selected_labels': heavy,
            'necessary_support_bound': old_bound,
            'relaxing_partition': old_witness,
            'cycle_cost_matrix': cycle_matrix,
        },
        'eight_designated_pairwise': {
            'selected_labels': new_meta['designated'],
            'necessary_support_bound': new_bound,
            'metadata': new_meta,
        },
        'combined_necessary_support_bound': combined,
        'decision': 'bound only; no key recovery or plaintext claim',
    }


def write_exclusive(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')


def worker(hold: int) -> int:
    if hold not in HOLDS:
        raise RuntimeError(f'hold outside fixed menu: {hold}')
    record_path = OUT / f'hold_{hold:02d}.json'
    if record_path.exists():
        raise RuntimeError(f'record already exists; retries are prohibited: {record_path.name}')
    try:
        record = hold_record(hold)
    except Exception as exc:
        record = {
            'hold': hold, 'status': 'UNKNOWN',
            'reason': f'worker error: {type(exc).__name__}: {exc}',
            'scope': 'single fixed hold; no retry',
        }
        print(json.dumps(record))
        return 2
    print(json.dumps(record))
    return 0


def unknown_record(hold: int, reason: str) -> dict:
    return {'hold': hold, 'status': 'UNKNOWN', 'reason': reason,
            'scope': 'single fixed hold; timed out/crashed; no retry'}


def parent_run() -> dict:
    menu = verify_started()
    if not OUT.is_dir():
        raise RuntimeError('parent output directory must exist before run')
    completion_path = OUT / 'completion.json'
    if completion_path.exists():
        raise RuntimeError('completion record already exists; reruns are prohibited')
    record_paths = [OUT / f'hold_{hold:02d}.json' for hold in HOLDS]
    if any(path.exists() for path in record_paths):
        raise RuntimeError('one or more per-hold records already exist; no retries or overwrite')

    waiting = iter(HOLDS)
    active = {}
    statuses: dict[int, str] = {}
    next_hold = next(waiting, None)
    while next_hold is not None or active:
        while next_hold is not None and len(active) < menu['workers']:
            command = [sys.executable, str(SCRIPT), '--worker', str(next_hold)]
            log_path = OUT / f'hold_{next_hold:02d}.log'
            log = log_path.open('xb')
            try:
                proc = subprocess.Popen(command, cwd=ROOT, stdout=log,
                                        stderr=subprocess.STDOUT)
            except Exception:
                log.close()
                raise
            active[proc] = (next_hold, time.monotonic(), log, log_path)
            next_hold = next(waiting, None)
        finished = []
        now = time.monotonic()
        for proc, (hold, launched, log, log_path) in list(active.items()):
            elapsed = now - launched
            if proc.poll() is None and elapsed >= menu['per_hold_timeout_seconds']:
                proc.kill()
                proc.wait()
                log.close()
                path = OUT / f'hold_{hold:02d}.json'
                write_exclusive(path, unknown_record(hold, 'per-hold 60 second subprocess timeout'))
                statuses[hold] = 'UNKNOWN'
                print(json.dumps({'hold': hold, 'status': 'UNKNOWN', 'reason': 'TIME_CAP'}), flush=True)
                finished.append(proc)
                continue
            if proc.poll() is not None:
                log.close()
                output = log_path.read_text(encoding='utf-8', errors='replace')
                path = OUT / f'hold_{hold:02d}.json'
                try:
                    row = json.loads(output.strip()) if output.strip() else None
                except json.JSONDecodeError:
                    row = None
                if proc.returncode != 0 or not isinstance(row, dict) or row.get('hold') != hold:
                    reason = f'worker exited {proc.returncode} without a valid result record'
                    if output.strip():
                        reason += ': ' + output.strip()[-1000:]
                    row = unknown_record(hold, reason)
                write_exclusive(path, row)
                statuses[hold] = row.get('status', 'UNKNOWN')
                print(json.dumps({'hold': hold, 'status': statuses[hold],
                                  'combined': row.get('combined_necessary_support_bound'),
                                  'four_heavy': row.get('four_heavy', {}).get('necessary_support_bound'),
                                  'eight_pair': row.get('eight_designated_pairwise', {}).get('necessary_support_bound')}), flush=True)
                finished.append(proc)
        for proc in finished:
            del active[proc]
        if active:
            time.sleep(0.05)

    records = [load_json(path) for path in record_paths]
    if [row.get('hold') for row in records] != HOLDS:
        raise RuntimeError('per-hold records do not exactly match fixed menu order')
    terminal = all(row.get('status') in {'VALID_BOUND', 'FORBIDDEN_HOLD'} for row in records)
    valid = [row['combined_necessary_support_bound'] for row in records if row.get('status') == 'VALID_BOUND']
    if not terminal:
        aggregate = {'status': 'UNKNOWN', 'global_minimum_bound': None,
                     'reason': 'at least one hold is UNKNOWN; do not skip unknown holds'}
    elif valid:
        aggregate = {'status': 'COMPLETE', 'global_minimum_bound': min(valid),
                     'valid_hold_count': len(valid),
                     'forbidden_hold_count': sum(row['status'] == 'FORBIDDEN_HOLD' for row in records)}
    else:
        aggregate = {'status': 'ALL_HOLDS_FORBIDDEN', 'global_minimum_bound': None}
    completion = {
        **aggregate,
        'hold_menu': HOLDS,
        'terminal_hold_count': len(records),
        'status_counts': {status: sum(row.get('status') == status for row in records)
                          for status in ('VALID_BOUND', 'FORBIDDEN_HOLD', 'UNKNOWN')},
        'input_sha256': menu['input_sha256'],
        'runner_source_sha256': menu['runner_source_sha256'],
        'scope': 'first-eight numeric-label fixed-hold necessary-bound screen; no key/language/plaintext claim',
    }
    write_exclusive(completion_path, completion)
    return completion


def main() -> int:
    if sys.flags.optimize:
        raise RuntimeError('optimized Python mode forbidden')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--worker', type=int)
    args = parser.parse_args()
    if args.worker is not None:
        return worker(args.worker)
    result = parent_run()
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
