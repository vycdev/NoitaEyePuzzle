"""Public solver scaling and 83-of-101 hole controls; zero fresh-gate credit."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import random
import subprocess
import sys
import time

from affine_deck_csp import solve
from affine_deck_public import packet

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'results/affine_track_a_20261017'
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]
DEADLINE = datetime(2026, 10, 19, 8, 53, 13, tzinfo=timezone.utc)


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as out:
        json.dump(obj, out, indent=2); out.write('\n')


def construct(q, n, k, lengths, seed):
    rng = random.Random(seed)
    coords = rng.sample(range(q), n)
    actions = [(rng.randrange(1, q), r) for r in rng.sample(range(1, q), k)]
    occupied = set(coords)
    plains = []
    for length in lengths:
        u, v, plain = 1, 0, []
        for _ in range(length):
            legal = [j for j, (a, r) in enumerate(actions) if (v + u * r) % q in occupied]
            if not legal:
                raise ValueError('public constructor has no admissible plaintext action')
            j = rng.choice(legal); a, r = actions[j]
            plain.append(j); v = (v + u * r) % q; u = u * pow(a, -1, q) % q
        plains.append(plain)
    return packet(q, coords, actions, plains, case_id=f'public_q{q}_k{k}_{seed}')


def hole_controls(z3, worker_solve=solve):
    coords = [x for x in range(101) if x not in set(range(2, 38, 2))]
    assert len(coords) == 83 and len(set(coords)) == 83
    acts = [(3, 1), (5, 3), (7, 5)]
    # Build public admissible paths, deliberately visiting a nonconsecutive occupied set.
    rng = random.Random(1710101); occupied = set(coords); plains = []
    for _ in range(3):
        u, v, plain = 1, 0, []
        for _ in range(70):
            choices = [j for j, (_, r) in enumerate(acts) if (v + u * r) % 101 in occupied]
            if not choices:
                break
            j = rng.choice(choices); a, r = acts[j]
            plain.append(j); v = (v + u * r) % 101; u = u * pow(a, -1, 101) % 101
        plains.append(plain)
    assert all(len(p) >= 2 for p in plains)
    p, key = packet(101, coords, acts, plains, case_id='public_83_of_101_occupied')
    positive = worker_solve(p, z3, timeout_ms=5000, pin=key)
    assert positive['status'].startswith('SAT'), positive
    # r=2 lands in a hole on the first event. Substituting a visible card must fail.
    negative_packet = {'case_id': 'public_83_of_101_empty_forbidden', 'q': 101,
                       'nlabels': 83, 'class_limit': 1, 'selector_policy': 'general',
                       'reset': 'common_identity_apply_then_read0', 'streams': [[0, 1]]}
    negative = worker_solve(negative_packet, z3, timeout_ms=5000,
                     pin={'coordinates': coords, 'actions': [(3, 2)], 'latent': [[0, 0]]})
    assert negative['status'] == 'UNSAT', negative
    return {'positive': positive['status'], 'negative': negative['status'],
            'occupied': 83, 'empty': 18, 'full_replay_events': positive['materialized_replay_events']}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--name', required=True)
    parser.add_argument('--encoding', choices=['field', 'log'], default='field')
    parser.add_argument('--public-controls', action='store_true')
    parser.add_argument('--check-ms', type=int, default=15000)
    parser.add_argument('--wall-seconds', type=int, default=45)
    args = parser.parse_args()
    dest = BASE / 'generated' / args.name
    if dest.exists() or not args.name.replace('_', '').isalnum():
        raise ValueError('fresh simple benchmark name required')
    if datetime.now(timezone.utc) >= DEADLINE:
        raise RuntimeError('research deadline reached')
    dest.mkdir()
    deps = BASE / 'generated/deps'
    sys.path.insert(0, str(deps))
    import z3
    worker_path = ROOT / 'scripts' / ('affine_deck_csp_log.py' if args.encoding == 'log' else 'affine_deck_csp.py')
    worker_solve = solve
    if args.encoding == 'log':
        from affine_deck_csp_log import solve as worker_solve
    holes = hole_controls(z3, worker_solve)
    if args.public_controls:
        import affine_deck_public
        affine_deck_public.solve = worker_solve
        controls = affine_deck_public.controls(z3)
        save(BASE / f'{args.name.upper()}_PUBLIC_CONTROL.json', {'controls': controls, 'holes': holes, 'worker_sha256': hashlib.sha256(worker_path.read_bytes()).hexdigest()})
        print(json.dumps({'public_control_status': controls['status'], 'count': controls['count']}), flush=True)
    print(json.dumps({'hole_controls': holes}), flush=True)
    specs = [(7, 7, 2, [25] * 4, 1707001),
             (11, 11, 3, [32] * 6, 1711001),
             (17, 17, 4, [50] * 6, 1717001),
             (83, 83, 27, LENGTHS, 1783001),
             (101, 83, 30, LENGTHS, 17101001)]
    rows = []
    for q, n, k, lengths, seed in specs:
        if datetime.now(timezone.utc) >= DEADLINE:
            break
        p, key = construct(q, n, k, lengths, seed)
        ipath, opath = dest / f'q{q}_input.json', dest / f'q{q}_output.json'
        save(ipath, p); save(dest / f'q{q}_PUBLIC_KEY.json', key)
        cmd = [sys.executable, str(worker_path), '--packet', str(ipath),
               '--output', str(opath), '--deps', str(deps), '--timeout-ms', str(args.check_ms)]
        started = time.monotonic()
        try:
            run = subprocess.run(cmd, capture_output=True, text=True, timeout=args.wall_seconds)
            if run.returncode:
                row = {'q': q, 'status': 'CRASH_UNKNOWN', 'exit_code': run.returncode,
                       'error': run.stderr[-2000:]}
            else:
                result = json.loads(opath.read_text(encoding='utf-8'))
                expected = [{'a': a, 'r': r, 'b': -a * r % q} for a, r in key['actions']]
                row = {'q': q, 'status': result['status'], 'build_ms': result['build_ms'],
                       'solve_ms': result['solve_ms'], 'reason': result.get('reason'),
                       'exact_complete_key': result.get('label_coordinates') == key['coordinates']
                                             and result.get('actions') == expected,
                       'training_events': sum(lengths), 'nlabels': n, 'classes': k}
        except subprocess.TimeoutExpired:
            row = {'q': q, 'status': 'WALL_CAP_UNKNOWN', 'wall_seconds': args.wall_seconds}
        row['elapsed_seconds'] = time.monotonic() - started
        rows.append(row); print(json.dumps(row), flush=True)
    manifest = [{'name': p.name, 'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
                for p in sorted(dest.iterdir()) if p.is_file()]
    receipt = {'status': 'PUBLIC_DEVELOPMENT_ONLY', 'hole_controls': holes, 'cases': rows,
               'encoding': args.encoding, 'check_ms': args.check_ms, 'wall_seconds_per_case': args.wall_seconds,
               'fresh_gate_credit': 0, 'actual_input_runs': 0, 'manifest': manifest,
               'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               'worker_sha256': hashlib.sha256(worker_path.read_bytes()).hexdigest()}
    save(BASE / f'{args.name.upper()}_RESULT.json', receipt)


if __name__ == '__main__':
    main()
