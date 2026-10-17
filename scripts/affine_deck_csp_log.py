"""Same broad full-deck affine CSP, using exact finite-field logarithms.

This replaces variable modular products by a fixed exponential lookup and
addition modulo q-1. Composite q-1 is never treated as a field.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
import time

from affine_deck_csp import replay, validate


def primitive_root(q):
    for g in range(2, q):
        if len({pow(g, t, q) for t in range(q - 1)}) == q - 1:
            return g
    raise ValueError('no prime-field primitive root')


def solve(packet, z3, timeout_ms=10000, random_seed=1701, pin=None):
    q, n, k = validate(packet)
    start = time.monotonic()
    m = q - 1
    fw, ew, iw = q.bit_length(), m.bit_length(), k.bit_length()
    fs, es, ix = z3.BitVecSort(fw), z3.BitVecSort(ew), z3.BitVecSort(iw)
    fv = lambda x: z3.BitVecVal(x, fw)
    ev = lambda x: z3.BitVecVal(x, ew)
    g = primitive_root(q)
    powers = [pow(g, t, q) for t in range(m)]
    log = {x: i for i, x in enumerate(powers)}
    logarithm = z3.K(fs, ev(0))
    for i, x in enumerate(powers):
        logarithm = z3.Store(logarithm, fv(x), ev(i))

    def add_mod(x, y, modulus, width):
        total = z3.ZeroExt(1, x) + z3.ZeroExt(1, y)
        boundary = z3.BitVecVal(modulus, width + 1)
        reduced = z3.If(z3.UGE(total, boundary), total - boundary, total)
        return z3.Extract(width - 1, 0, reduced)

    add_exp = lambda x, y: add_mod(x, y, m, ew)
    def subtract_field(x, y):
        xx, yy = z3.ZeroExt(1, x), z3.ZeroExt(1, y)
        value = z3.If(z3.UGE(x, y), xx - yy, xx + z3.BitVecVal(q, fw + 1) - yy)
        return z3.Extract(fw - 1, 0, value)
    solver = z3.SolverFor('QF_AUFBV')
    solver.set(timeout=timeout_ms, random_seed=random_seed)
    xs = [z3.BitVec(f'x_{c}', fw) for c in range(n)]
    solver.add(*[z3.ULT(x, fv(q)) for x in xs], z3.Distinct(xs))
    aa, rr, tt = (z3.Array(name, ix, es) for name in ('a_exp', 'r_exp', 'ar_exp'))
    zz = z3.Array('zero_selector', ix, z3.BoolSort())
    avec, rvec, zvec = [], [], []
    for j in range(k):
        idx = z3.BitVecVal(j, iw)
        a, r, t, zero = (z3.Select(table, idx) for table in (aa, rr, tt, zz))
        solver.add(z3.ULT(a, ev(m)), z3.ULT(r, ev(m)), t == add_exp(a, r))
        solver.add(z3.Implies(zero, r == ev(0)))
        if packet['selector_policy'] == 'unique_nonzero':
            solver.add(z3.Not(zero))
        avec.append(a); rvec.append(r); zvec.append(zero)
    solver.add(z3.Distinct([z3.Concat(a, r, z3.If(zero, z3.BitVecVal(1, 1), z3.BitVecVal(0, 1)))
                           for a, r, zero in zip(avec, rvec, zvec)]))
    if packet['selector_policy'] == 'unique_nonzero':
        solver.add(z3.Distinct(rvec))

    latent, differences = [], []
    maximum = None
    for number, stream in enumerate(packet['streams']):
        ps = [z3.BitVec(f'p_{number}_{t}', iw) for t in range(len(stream))]
        ls = [None] + [z3.Select(logarithm, subtract_field(xs[stream[t]], xs[stream[t - 1]]))
                       for t in range(1, len(stream))]
        latent.append(ps); differences.append(ls)
        for p in ps:
            solver.add(z3.ULT(p, z3.BitVecVal(k, iw)))
            if maximum is None:
                solver.add(p == z3.BitVecVal(0, iw)); maximum = p
            else:
                solver.add(z3.ULE(p, maximum + z3.BitVecVal(1, iw)))
                maximum = z3.If(z3.UGT(p, maximum), p, maximum)
        first_r = z3.Select(rr, ps[0])
        first_coordinate = xs[stream[0]]
        solver.add(z3.Select(zz, ps[0]) == (first_coordinate == fv(0)))
        solver.add(z3.Implies(first_coordinate != fv(0), first_r == z3.Select(logarithm, first_coordinate)))
        for t in range(1, len(stream)):
            solver.add(z3.Not(z3.Select(zz, ps[t])))
            if t == 1:
                solver.add(add_exp(ls[t], z3.Select(aa, ps[0])) == z3.Select(rr, ps[1]))
            else:
                solver.add(add_exp(ls[t], z3.Select(tt, ps[t - 1]))
                           == add_exp(ls[t - 1], z3.Select(rr, ps[t])))
    # log_g(first nonzero observed difference)=0 exactly fixes scaling only.
    solver.add(differences[0][1] == ev(0))
    if pin:
        if 'coordinates' in pin:
            solver.add(*[x == fv(v) for x, v in zip(xs, pin['coordinates'], strict=True)])
        if 'actions' in pin:
            for j, (a, r) in enumerate(pin['actions']):
                solver.add(avec[j] == ev(log[a]), zvec[j] == z3.BoolVal(r == 0),
                           rvec[j] == ev(log[r] if r else 0))
        if 'latent' in pin:
            for ps, values in zip(latent, pin['latent'], strict=True):
                solver.add(*[p == z3.BitVecVal(v, iw) for p, v in zip(ps, values, strict=True)])

    build_ms = round(1000 * (time.monotonic() - start), 3)
    answer = solver.check()
    solve_ms = round(1000 * (time.monotonic() - start) - build_ms, 3)
    result = {'schema': 'affine-deck-csp-result-v1', 'case_id': packet.get('case_id'),
              'q': q, 'nlabels': n, 'class_limit': k, 'selector_policy': packet['selector_policy'],
              'reset': packet['reset'], 'training_events': sum(map(len, packet['streams'])),
              'build_ms': build_ms, 'solve_ms': solve_ms, 'timeout_ms': timeout_ms,
              'z3_version': z3.get_version_string(), 'random_seed': random_seed,
              'gauge': 'Scale first stream first observed difference to1; action IDs by first occurrence.',
              'encoding': 'Exact fixed log lookup of field differences; no field assumption for q-1.',
              'primitive_root': g, 'assertions': len(solver.assertions()),
              'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'base_sha256': hashlib.sha256((Path(__file__).parent / 'affine_deck_csp.py').read_bytes()).hexdigest()}
    result['statistics'] = {key: value for key, value in solver.statistics()}
    if answer == z3.unsat:
        result.update(status='UNSAT', scope='Exact finite encoded family/framing, not every cipher.')
    elif answer == z3.unknown:
        result.update(status='UNKNOWN', reason=solver.reason_unknown())
    else:
        model = solver.model()
        coords = [model.eval(x, model_completion=True).as_long() for x in xs]
        actions = [(powers[model.eval(a, model_completion=True).as_long()],
                    0 if z3.is_true(model.eval(zero, model_completion=True))
                    else powers[model.eval(r, model_completion=True).as_long()])
                   for a, r, zero in zip(avec, rvec, zvec)]
        plain = [[model.eval(p, model_completion=True).as_long() for p in ps] for ps in latent]
        events = replay(packet['streams'], coords, actions, q, plain)
        seen_labels = {c for stream in packet['streams'] for c in stream}
        seen_actions = {p for stream in plain for p in stream}
        complete = len(seen_labels) == n and len(seen_actions) == k
        result.update(status='SAT_FIRST_KEY' if complete else 'SAT_PARTIAL_KEY',
                      label_coordinates=[x if c in seen_labels else None for c, x in enumerate(coords)],
                      actions=[{'a': a, 'r': r, 'b': -a * r % q} if j in seen_actions else None
                               for j, (a, r) in enumerate(actions)],
                      anonymous_plaintext=plain, materialized_replay_events=events,
                      observed_labels=len(seen_labels), observed_actions=len(seen_actions),
                      full_parameter_support=complete,
                      uniqueness='Not proved; first satisfying key sealed without semantic selection.')
    return result


if __name__ == '__main__':
    # Reuse only the owned generic packet/CLI layer, never a historical workflow.
    import affine_deck_csp as cli
    cli.solve = solve
    cli.main()
