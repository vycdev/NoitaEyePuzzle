"""Exact known-text models. Reads only one explicit input, plus an optional fixed-key control.

Cycle3 uses a canonical ring coordinate gauge; XGAK uses its fixed-zero slot gauge.
No corpus, language score, answers, initial hints or equality detector enter unknown solves.
"""
import sys
sys.dont_write_bytecode = True
import json
import time
from pathlib import Path
import z3

N = 83


def canonical(key):
    if key['family'] == 'near_class':
        coord = [None] * N
        p = key['deck'].index(0)
        for i in range(N):
            coord[p] = i
            p = key['S'][p]
        assert p == key['deck'].index(0) and None not in coord
        phi = [coord[key['deck'].index(c)] for c in range(N)]
        triples = []
        for on, desc in zip(key['enabled'], key['perturbations']):
            q = [coord[p] for p in desc] if on else [0, 0, 0]
            if on:
                k = q.index(min(q))
                q = q[k:] + q[:k]
            triples.append(q)
        return dict(phi=phi, read=[coord[p] for p in key['read']],
                    enabled=key['enabled'], triples=triples)
    zero = key['deck'][0]
    pos = lambda c: 0 if c == zero else zero if c == 0 else c
    h = [pos(c) for c in key['deck']]
    inverse = []
    for action in key['actions']:
        q = [None] * N
        for p, v in enumerate(action):
            q[h[v]] = h[p]
        inverse.append(q)
    return dict(zero=zero, inverse=inverse)


def solve(packet, seconds, fixed=None):
    begin = time.monotonic()
    z3.set_param('parallel.enable', False)
    solver = z3.Solver()
    solver.set(random_seed=291337, threads=1)
    A = packet['A']
    known, ct = packet['known'], packet['ciphertext']
    variables = {}
    if packet['family'] == 'cycle3':
        phi = [z3.Int(f'phi{c}') for c in range(N)]
        read = [z3.Int(f'r{a}') for a in range(A)]
        on = [z3.Bool(f'on{a}') for a in range(A)]
        triples = [[z3.Int(f'e{a}_{i}') for i in range(3)] for a in range(A)]
        variables = dict(phi=phi, read=read, enabled=on, triples=triples)
        for v in phi + read + sum(triples, []):
            solver.add(v >= 0, v < N)
        solver.add(z3.Distinct(phi), phi[0] == 0, z3.Distinct(read))
        for r in read:
            for s in read:
                solver.add((r + 1) % N != s)
        for a, (x, y, z) in enumerate(triples):
            solver.add(z3.Implies(on[a], z3.And(x < y, x < z, y != z)))
            solver.add(z3.Implies(z3.Not(on[a]), z3.And(x == 0, y == 0, z == 0)))
            for r in read:
                t = z3.If(on[a], z3.If(r == x, y, z3.If(r == y, z, z3.If(r == z, x, r))), r)
                solver.add((t + 1) % N != read[a])
        for j, (letters, row) in enumerate(zip(known, ct)):
            for c in sorted(set(row)):
                last = max(t for t, v in enumerate(row) if v == c)
                p = phi[c]
                for t in range(last + 1):
                    a = letters[t]
                    if row[t] == c:
                        solver.add(p == read[a])
                    if t == last:
                        break
                    q = (p - 1) % N
                    x, y, z = triples[a]
                    nxt = z3.Int(f'p{j}_{c}_{t+1}')
                    solver.add(nxt == z3.If(on[a], z3.If(q == y, x, z3.If(q == z, y, z3.If(q == x, z, q))), q))
                    p = nxt
    else:
        zero = z3.Int('zero')
        solver.add(zero >= 0, zero < N)
        Q = [z3.Function(f'Q{a}', z3.IntSort(), z3.IntSort()) for a in range(A)]
        inverse = [[f(p) for p in range(N)] for f in Q]
        heads = [z3.Int(f'q{a}') for a in range(A)]
        for a in range(A):
            for v in inverse[a]:
                solver.add(v >= 0, v < N)
            solver.add(z3.Distinct(inverse[a]), heads[a] > 0, heads[a] < N, Q[a](heads[a]) == 0)
        solver.add(z3.Distinct(heads))
        variables = dict(zero=zero, inverse=inverse)
        for j, (letters, row) in enumerate(zip(known, ct)):
            for c in sorted(set(row)):
                p = z3.If(zero == c, 0, z3.If(c == 0, zero, c))
                last = max(t for t, v in enumerate(row) if v == c)
                for t in range(last + 1):
                    nxt = z3.Int(f'p{j}_{c}_{t+1}')
                    solver.add(nxt == Q[letters[t]](p))
                    if row[t] == c:
                        solver.add(nxt == 0)
                    p = nxt
    if fixed:
        k = canonical(fixed)
        def add_fix(v, value):
            if isinstance(v, list):
                for vv, x in zip(v, value):
                    add_fix(vv, x)
            else:
                solver.add(v == value)
        for name, v in variables.items():
            add_fix(v, k[name])
    build = time.monotonic() - begin
    solver.set(timeout=max(1, int(1000 * (seconds - build))))
    status = solver.check()
    result = dict(status=str(status), seconds=time.monotonic()-begin, build_seconds=build,
                  reason=solver.reason_unknown() if status == z3.unknown else None,
                  assertions=len(solver.assertions()), statistics=str(solver.statistics()),
                  fixed_key_control=fixed is not None)
    if status == z3.sat:
        model = solver.model()
        def value(v):
            if isinstance(v, list):
                return [value(x) for x in v]
            x = model.eval(v, model_completion=True)
            return z3.is_true(x) if z3.is_bool(x) else x.as_long()
        result['key'] = {name: value(v) for name, v in variables.items()}
    return result


if __name__ == '__main__':
    packet = json.loads(Path(sys.argv[1]).read_text())
    fixed = json.loads(Path(sys.argv[4]).read_text())['key'] if len(sys.argv) > 4 else None
    result = solve(packet, float(sys.argv[3]), fixed)
    with Path(sys.argv[2]).open('x') as f:
        json.dump(result, f, separators=(',', ':'))
        f.write('\n')
    print(json.dumps({k: v for k, v in result.items() if k not in ('key', 'statistics')}), flush=True)
