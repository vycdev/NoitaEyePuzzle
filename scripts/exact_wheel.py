"""Exact unknown-step wheel constraints; standalone synthetic-gate worker."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import random
import sys


def write_new(path, value):
    with Path(path).open('x', encoding='utf-8') as handle:
        json.dump(value, handle, indent=2, sort_keys=True)
        handle.write('\n')


def solve(m, edges, k, first_seconds=60, unique_seconds=30):
    from ortools.sat.python import cp_model
    model = cp_model.CpModel()
    x = [model.new_int_var(0, m-1, f'x_{i}') for i in range(m)]
    model.add_all_different(x)
    model.add(x[0] == 0)
    model.add(x[1] == 1)
    support = [model.new_bool_var(f'q_{i}') for i in range(m)]
    model.add(support[0] == 0)
    model.add(sum(support) <= k)
    for j, (u, v) in enumerate(sorted(set(edges))):
        d = model.new_int_var(0, m-1, f'd_{j}')
        # Nonnegative dividend avoids signed-remainder ambiguity.
        dividend = model.new_int_var(1, 2*m-1, f'dividend_{j}')
        model.add(dividend == x[v] - x[u] + m)
        model.add_modulo_equality(d, dividend, m)
        model.add_element(d, support, 1)
    error = model.validate()
    if error:
        raise ValueError(error)

    def run(seconds):
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = seconds
        solver.parameters.num_search_workers = 1
        solver.parameters.random_seed = 20261009
        status = solver.solve(model)
        return solver, status

    solver, status = run(first_seconds)
    result = {'status': solver.status_name(status), 'key': None,
              'first_wall_seconds': solver.wall_time,
              'branches': solver.num_branches, 'conflicts': solver.num_conflicts,
              'uniqueness_status': 'NOT_RUN', 'unique': False}
    if status not in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        return result
    key = [solver.value(a) for a in x]
    used = sorted({(key[v]-key[u]) % m for u, v in edges})
    if sorted(key) != list(range(m)) or 0 in used or len(used) > k:
        raise AssertionError('Physical coordinate verification failed')
    result.update(key=key, used_steps=used)
    model.add_forbidden_assignments(x, [key])
    second, other_status = run(unique_seconds)
    result.update(uniqueness_status=second.status_name(other_status),
                  unique=other_status == cp_model.INFEASIBLE,
                  second_wall_seconds=second.wall_time)
    if other_status in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        result['second_key'] = [second.value(a) for a in x]
    return result


def oracle(m, edges, k):
    answers = []
    for tail in itertools.permutations(range(2, m)):
        x = (0, 1) + tail
        used = {(x[v]-x[u]) % m for u, v in edges}
        if 0 not in used and len(used) <= k:
            answers.append(list(x))
    return answers


def controls():
    cases = []
    pairs = [(u, v) for u in range(3) for v in range(3) if u != v]
    for mask in range(64):
        for k in range(3):
            cases.append((3, [e for i, e in enumerate(pairs) if mask >> i & 1], k))
    rng = random.Random(830927)
    pairs5 = [(u, v) for u in range(5) for v in range(5) if u != v]
    for _ in range(40):
        cases.append((5, rng.sample(pairs5, rng.randrange(21)), rng.randrange(5)))
    cases.append((5, [(0, 0)], 4))
    for m, edges, k in cases:
        exact = oracle(m, edges, k)
        got = solve(m, edges, k, 2, 2)
        if not exact:
            assert got['status'] == 'INFEASIBLE', (m, edges, k, got)
        else:
            assert got['key'] in exact, (m, edges, k, got)
            assert got['unique'] == (len(exact) == 1), (m, edges, k, got)
            if len(exact) > 1:
                assert got['second_key'] in exact and got['second_key'] != got['key']
    return {'status': 'PASS', 'cases': len(cases),
            'method': 'Complete normalized-permutation oracle, including second-key status',
            'eye_inputs_read': 0}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['controls', 'solve'])
    parser.add_argument('--deps', required=True)
    parser.add_argument('--input')
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    sys.path.insert(0, args.deps)
    if args.mode == 'controls':
        result = controls()
    else:
        if Path(args.output).exists():
            raise SystemExit('Output exists; refusing repeated run')
        data = Path(args.input).read_bytes()
        packet = json.loads(data)
        if packet['schema'] != 'synthetic-exact-wheel-v1':
            raise SystemExit('Only the frozen synthetic packet schema is accepted')
        edges = {(u, v) for body in packet['bodies'] for u, v in zip(body, body[1:])}
        result = solve(packet['m'], edges, packet['k'])
        result.update(case=packet['case'], input_sha256=hashlib.sha256(data).hexdigest(),
                      events=sum(map(len, packet['bodies'])), distinct_edges=len(edges))
    write_new(args.output, result)
    print(json.dumps({k: v for k, v in result.items() if k not in ('key', 'second_key', 'used_steps')}))


if __name__ == '__main__':
    main()
