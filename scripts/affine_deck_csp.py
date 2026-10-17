"""Exact finite-domain full-deck affine model; no puzzle inputs are implicit.

Development worker. A SAT key is a candidate, not a readable solution.
The generic recovery gate must pass before this worker sees Eye inputs.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
import time


def validate(packet):
    q, n, k = packet['q'], packet['nlabels'], packet['class_limit']
    if not isinstance(q, int) or q < 3 or q > 257 or any(q % p == 0 for p in range(2, int(q ** .5) + 1)):
        raise ValueError('q must be an odd prime at most 257')
    if not (2 <= n <= q and 1 <= k <= q * (q - 1)):
        raise ValueError('invalid label or action count')
    if packet['selector_policy'] not in ('general', 'unique_nonzero'):
        raise ValueError('unknown selector policy')
    if packet['selector_policy'] == 'unique_nonzero' and k >= q:
        raise ValueError('too many distinct nonzero selectors')
    if packet['reset'] != 'common_identity_apply_then_read0':
        raise ValueError('unimplemented reset/read framing')
    streams = packet['streams']
    if not streams or any(not s or any(type(c) is not int or c not in range(n) for c in s) for s in streams):
        raise ValueError('invalid stream labels')
    if any(a == b for s in streams for a, b in zip(s, s[1:])):
        raise ValueError('this observation framing requires no adjacent repeats')
    if len(streams[0]) < 2:
        raise ValueError('first stream needs a nonzero difference for scaling gauge')
    return q, n, k


def replay(streams, coordinates, actions, q, latent):
    """Independent materialized deck movement, including distinguishable empty slots."""
    initial = [None] * q
    for label, x in enumerate(coordinates):
        if initial[x] is not None:
            raise AssertionError('coordinate collision')
        initial[x] = label
    events = 0
    for stream, plain in zip(streams, latent, strict=True):
        deck = initial[:]
        for expected, j in zip(stream, plain, strict=True):
            a, r = actions[j]
            b = -a * r % q
            updated = [None] * q
            for old, card in enumerate(deck):
                updated[(a * old + b) % q] = card
            deck = updated
            if deck[0] != expected:
                raise AssertionError('candidate failed full deck replay')
            events += 1
    return events


def solve(packet, z3, timeout_ms=10000, random_seed=1701, pin=None):
    q, n, k = validate(packet)
    started = time.monotonic()
    width, index_width = q.bit_length(), k.bit_length()
    sort, index_sort = z3.BitVecSort(width), z3.BitVecSort(index_width)
    bv = lambda x: z3.BitVecVal(x, width)

    def mul(x, y):
        wide = z3.ZeroExt(width, x) * z3.ZeroExt(width, y)
        return z3.Extract(width - 1, 0, z3.URem(wide, z3.BitVecVal(q, 2 * width)))

    def sub(x, y):
        wide = z3.ZeroExt(width, x) + z3.BitVecVal(q, 2 * width) - z3.ZeroExt(width, y)
        return z3.Extract(width - 1, 0, z3.URem(wide, z3.BitVecVal(q, 2 * width)))

    solver = z3.SolverFor('QF_AUFBV')
    solver.set(timeout=timeout_ms, random_seed=random_seed)
    xs = [z3.BitVec(f'x_{c}', width) for c in range(n)]
    solver.add(*[z3.ULT(x, bv(q)) for x in xs], z3.Distinct(xs))
    aa = z3.Array('action_a', index_sort, sort)
    rr = z3.Array('action_r', index_sort, sort)
    ss = z3.Array('action_ar', index_sort, sort)
    avec, rvec, svec = [], [], []
    for j in range(k):
        jv = z3.BitVecVal(j, index_width)
        a, r, s = z3.Select(aa, jv), z3.Select(rr, jv), z3.Select(ss, jv)
        solver.add(z3.UGT(a, bv(0)), z3.ULT(a, bv(q)), z3.ULT(r, bv(q)), s == mul(a, r))
        if packet['selector_policy'] == 'unique_nonzero':
            solver.add(r != bv(0))
        avec.append(a)
        rvec.append(r)
        svec.append(s)
    # At most k distinct affine actions: unused slots can be padded by other maps.
    solver.add(z3.Distinct([z3.Concat(a, r) for a, r in zip(avec, rvec)]))
    if packet['selector_policy'] == 'unique_nonzero':
        solver.add(z3.Distinct(rvec))

    latent = []
    previous_max = None
    for m, stream in enumerate(packet['streams']):
        ps = [z3.BitVec(f'p_{m}_{t}', index_width) for t in range(len(stream))]
        latent.append(ps)
        for p in ps:
            solver.add(z3.ULT(p, z3.BitVecVal(k, index_width)))
            if previous_max is None:
                solver.add(p == z3.BitVecVal(0, index_width))
                previous_max = p
            else:
                solver.add(z3.ULE(p, previous_max + z3.BitVecVal(1, index_width)))
                previous_max = z3.If(z3.UGT(p, previous_max), p, previous_max)
        ys = [xs[c] for c in stream]
        ds = [ys[0]] + [sub(y, x) for x, y in zip(ys, ys[1:])]
        solver.add(ys[0] == z3.Select(rr, ps[0]))
        if len(stream) >= 2:
            solver.add(mul(ds[1], z3.Select(aa, ps[0])) == z3.Select(rr, ps[1]))
        for t in range(2, len(stream)):
            solver.add(mul(ds[t], z3.Select(ss, ps[t - 1])) == mul(ds[t - 1], z3.Select(rr, ps[t])))
    # Physical reset is zero. Only scale coordinates; never translate them.
    first = packet['streams'][0]
    solver.add(sub(xs[first[1]], xs[first[0]]) == bv(1))
    if pin:
        if 'coordinates' in pin:
            solver.add(*[x == bv(v) for x, v in zip(xs, pin['coordinates'], strict=True)])
        if 'actions' in pin:
            for j, (a, r) in enumerate(pin['actions']):
                solver.add(avec[j] == bv(a), rvec[j] == bv(r))
        if 'latent' in pin:
            for ps, values in zip(latent, pin['latent'], strict=True):
                solver.add(*[p == z3.BitVecVal(v, index_width) for p, v in zip(ps, values, strict=True)])

    build_ms = round(1000 * (time.monotonic() - started), 3)
    answer = solver.check()
    solve_ms = round(1000 * (time.monotonic() - started) - build_ms, 3)
    result = {'schema': 'affine-deck-csp-result-v1', 'case_id': packet.get('case_id'),
              'q': q, 'nlabels': n, 'class_limit': k, 'selector_policy': packet['selector_policy'],
              'reset': packet['reset'], 'training_events': sum(map(len, packet['streams'])),
              'build_ms': build_ms, 'solve_ms': solve_ms, 'timeout_ms': timeout_ms,
              'z3_version': z3.get_version_string(), 'random_seed': random_seed,
              'gauge': 'Scale first stream first observed difference to1; action IDs by first occurrence.',
              'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'assertions': len(solver.assertions())}
    result['statistics'] = {key: value for key, value in solver.statistics()}
    if answer == z3.unsat:
        result.update(status='UNSAT', scope='Exact finite encoded family/framing, not every cipher.')
    elif answer == z3.unknown:
        result.update(status='UNKNOWN', reason=solver.reason_unknown())
    else:
        model = solver.model()
        coordinates = [model.eval(x, model_completion=True).as_long() for x in xs]
        actions = [(model.eval(a, model_completion=True).as_long(), model.eval(r, model_completion=True).as_long())
                   for a, r in zip(avec, rvec)]
        plain = [[model.eval(p, model_completion=True).as_long() for p in ps] for ps in latent]
        events = replay(packet['streams'], coordinates, actions, q, plain)
        seen_labels = {c for stream in packet['streams'] for c in stream}
        seen_actions = {p for stream in plain for p in stream}
        complete_support = len(seen_labels) == n and len(seen_actions) == k
        result.update(status='SAT_FIRST_KEY' if complete_support else 'SAT_PARTIAL_KEY',
                      label_coordinates=[x if c in seen_labels else None for c, x in enumerate(coordinates)],
                      actions=[{'a': a, 'r': r, 'b': -a * r % q} if j in seen_actions else None
                               for j, (a, r) in enumerate(actions)],
                      anonymous_plaintext=plain, materialized_replay_events=events,
                      observed_labels=len(seen_labels), observed_actions=len(seen_actions),
                      full_parameter_support=complete_support,
                      uniqueness='Not proved; first satisfying key sealed without semantic selection.')
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--packet', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--deps', type=Path, required=True)
    parser.add_argument('--timeout-ms', type=int, default=10000)
    parser.add_argument('--seed', type=int, default=1701)
    args = parser.parse_args()
    if args.output.exists() or args.timeout_ms <= 0:
        raise ValueError('fresh output path and positive timeout required')
    sys.path.insert(0, str(args.deps.resolve()))
    import z3
    raw = args.packet.read_bytes()
    packet = json.loads(raw)
    result = solve(packet, z3, args.timeout_ms, args.seed)
    result['packet_sha256'] = hashlib.sha256(raw).hexdigest()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', encoding='utf-8', newline='\n') as out:
        json.dump(result, out, indent=2)
        out.write('\n')
    print(json.dumps({k: result[k] for k in ('case_id', 'status', 'build_ms', 'solve_ms')}))


if __name__ == '__main__':
    main()
