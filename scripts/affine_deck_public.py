"""Public soundness/development tests only; never imports an Eye workflow."""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path
import random
import sys
import time

from affine_deck_csp import replay, solve

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'results/affine_track_a_20261017'


def packet(q, coordinates, actions, plains, policy='general', case_id='public'):
    streams = []
    for plain in plains:
        u, v, seq = 1, 0, []
        inverse = {x: c for c, x in enumerate(coordinates)}
        for j in plain:
            a, r = actions[j]
            v = (v + u * r) % q
            u = u * pow(a, -1, q) % q
            if v not in inverse:
                raise ValueError('empty positive-control emission')
            seq.append(inverse[v])
        streams.append(seq)
    replay(streams, coordinates, actions, q, plains)
    # Gauge scaling and class naming must not expose the hidden key to solve().
    delta = (coordinates[streams[0][1]] - coordinates[streams[0][0]]) % q
    scale = pow(delta, -1, q)
    seen = list(dict.fromkeys(j for plain in plains for j in plain))
    seen.extend(j for j in range(len(actions)) if j not in seen)
    renamed = {old: new for new, old in enumerate(seen)}
    key = {'coordinates': [scale * x % q for x in coordinates],
           'actions': [(actions[j][0], scale * actions[j][1] % q) for j in seen],
           'latent': [[renamed[j] for j in plain] for plain in plains]}
    p = {'schema': 'affine-deck-csp-v1', 'case_id': case_id, 'q': q,
         'nlabels': len(coordinates), 'class_limit': len(actions),
         'selector_policy': policy, 'reset': 'common_identity_apply_then_read0', 'streams': streams}
    return p, key


def fits(stream, coords, actions, q):
    states = {(1, 0)}
    for c in stream:
        states = {(u * pow(a, -1, q) % q, coords[c])
                  for u, v in states for a, r in actions if (v + u * r) % q == coords[c]}
        if not states:
            return False
    return True


def brute(p):
    q, n, k = p['q'], p['nlabels'], p['class_limit']
    assert q <= 5
    bank = [(a, r) for a in range(1, q) for r in range(q)
            if p['selector_policy'] != 'unique_nonzero' or r]
    for coords in itertools.permutations(range(q), n):
        for acts in itertools.combinations(bank, k):
            if p['selector_policy'] == 'unique_nonzero' and len({r for a, r in acts}) != k:
                continue
            if all(fits(s, coords, acts, q) for s in p['streams']):
                return True
    return False


def controls(z3):
    rows = []
    rng = random.Random(17102026)
    # Exhaustive bank/coordinate oracle for every selected small-field packet.
    possibilities = [list(s) for s in itertools.product(range(3), repeat=4)
                     if all(a != b for a, b in zip(s, s[1:]))]
    for k, policy in itertools.product((1, 2), ('general', 'unique_nonzero')):
        for i in range(8):
            streams = [possibilities[(i * 7 + 3) % len(possibilities)], possibilities[(i * 11 + 1) % len(possibilities)]]
            p = {'case_id': f'exhaustive_q3_{k}_{policy}_{i}', 'q': 3, 'nlabels': 3,
                 'class_limit': k, 'selector_policy': policy,
                 'reset': 'common_identity_apply_then_read0', 'streams': streams}
            expected = brute(p)
            answer = solve(p, z3, timeout_ms=5000)
            assert answer['status'] != 'UNKNOWN', answer
            assert answer['status'].startswith('SAT') == expected, (p, expected, answer)
            rows.append({'case': p['case_id'], 'oracle': expected, 'status': answer['status']})
    for q in (7, 83, 101):
        coords = list(range(q)); rng.shuffle(coords)
        # Colliding r values with different multipliers; zero selector used at first event.
        acts = [(2, 0), (3, 1), (5 % q, 1)]
        plains = [[0, 1, 2, 1, 2, 2, 1, 1] * 1, [1, 2, 1, 2, 1, 1, 2]]
        # Zero selector is never used after t0; all outputs consequently differ.
        p, key = packet(q, coords, acts, plains, case_id=f'public_zero_collision_{q}')
        ans = solve(p, z3, timeout_ms=5000, pin=key)
        assert ans['status'].startswith('SAT'), ans
        rows.append({'case': p['case_id'], 'status': ans['status'], 'known_key_replay': ans['materialized_replay_events']})
    # First action zero-selector multiplier is still constrained by the next step.
    p, key = packet(7, list(range(7)), [(2, 0), (3, 1)], [[0, 1, 1, 1, 1]], case_id='public_first_zero')
    good = solve(p, z3, timeout_ms=5000, pin=key)
    assert good['status'].startswith('SAT')
    bad = json.loads(json.dumps(key)); bad['actions'][0][0] = 4
    rejected = solve(p, z3, timeout_ms=5000, pin=bad)
    assert rejected['status'] == 'UNSAT', rejected
    rows.append({'case': 'first_zero_multiplier', 'correct': good['status'], 'wrong': rejected['status']})
    return {'status': 'PASS', 'public_controls': rows, 'count': len(rows),
            'fresh_key_recovery_credit': 0, 'actual_input_runs': 0}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--deps', type=Path, default=BASE / 'generated/deps')
    args = p.parse_args()
    if args.output.exists():
        raise ValueError('preserve old controls; choose a fresh output')
    sys.path.insert(0, str(args.deps.resolve()))
    import z3
    start = time.monotonic()
    result = controls(z3)
    result['elapsed_seconds'] = time.monotonic() - start
    result['source_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result['worker_sha256'] = hashlib.sha256((ROOT / 'scripts/affine_deck_csp.py').read_bytes()).hexdigest()
    result['z3_version'] = z3.get_version_string()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', encoding='utf-8', newline='\n') as out:
        json.dump(result, out, indent=2); out.write('\n')
    print(json.dumps({k: result[k] for k in ('status', 'count', 'elapsed_seconds')}))


if __name__ == '__main__':
    main()
