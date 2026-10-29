"""Step 84: standalone, single-thread CP-SAT sparse-action benchmark solver.

Only the explicit input packet is read. The initial-deck gauge is D0=id.
"""
from __future__ import annotations
import argparse
import json
import os
import time
from pathlib import Path

for name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[name] = '1'
from ortools.sat.python import cp_model


def model(packet, mode, fixed=None, exclude=None):
    n, a, m = packet['N'], packet['A'], packet['m']
    cp = cp_model.CpModel()
    def var(name):
        return cp.new_int_var(0, n-1, name)
    readers = [var(f'r{i}') for i in range(a)]
    cp.add_all_different(readers)
    u = [[var(f'u{i}_{j}') for j in range(n)] for i in range(a)]
    v = [[var(f'v{i}_{j}') for j in range(n)] for i in range(a)]
    for x, y in zip(u, v):
        cp.add_inverse(x, y)
    shared = None
    endpoints = []
    sparse = mode == 'sparse' and packet['law'] != 'full'
    if sparse:
        # In D0=id coordinates S is an unknown N-cycle, not supplied information.
        shared = [var(f's{i}') for i in range(n)]
        arcs = []
        for i in range(n):
            row = []
            for j in range(n):
                if i == j:
                    continue
                b = cp.new_bool_var(f'sedge{i}_{j}')
                arcs.append((i, j, b))
                row.append(j*b)
            cp.add(shared[i] == sum(row))
        cp.add_circuit(arcs)
        # The base reader bank is independent on S, as in the m8 source prior.
        for r in readers:
            sr = var('sr')
            cp.add_element(r, shared, sr)
            for rr in readers:
                cp.add(sr != rr)
        for letter in range(a):
            old = shared
            swaps = []
            for k in range(m):
                x, y = var(f'x{letter}_{k}'), var(f'y{letter}_{k}')
                cp.add(x < y)  # an unordered transposition, without loss
                sx, sy = var('sx'), var('sy')
                cp.add_element(x, old, sx)
                cp.add_element(y, old, sy)
                new = u[letter] if k == m-1 else [var('mid') for _ in range(n)]
                for i in range(n):
                    bx, by = cp.new_bool_var('atx'), cp.new_bool_var('aty')
                    cp.add(x == i).only_enforce_if(bx)
                    cp.add(x != i).only_enforce_if(bx.Not())
                    cp.add(y == i).only_enforce_if(by)
                    cp.add(y != i).only_enforce_if(by.Not())
                    cp.add(new[i] == sy).only_enforce_if(bx)
                    cp.add(new[i] == sx).only_enforce_if(by)
                    cp.add(new[i] == old[i]).only_enforce_if([bx.Not(), by.Not()])
                old = new
                swaps.append((x, y))
            if m == 0:
                for i in range(n):
                    cp.add(u[letter][i] == shared[i])
            # A redundant sparse-defect bound connects all repeated occurrences.
            defects = []
            for i in range(n):
                b = cp.new_bool_var('defect')
                cp.add(u[letter][i] != shared[i]).only_enforce_if(b)
                cp.add(u[letter][i] == shared[i]).only_enforce_if(b.Not())
                defects.append(b)
            cp.add(sum(defects) <= 2*m)
            endpoints.append(swaps)
    # Universal no-adjacent-output-equality rule, shared by both encodings.
    for letter in range(a):
        for r in readers:
            ur = var('ur')
            cp.add_element(r, u[letter], ur)
            cp.add(ur != readers[letter])
    path_count = 0
    # Move each observed card forward through inverse actions, only as far as
    # its last observation in a body. All q0[card]=card in this gauge.
    for body in packet['known']:
        pt, ct = body['pt'], body['ct']
        last = {c: t for t, c in enumerate(ct)}
        for card, end in last.items():
            pos = card
            for t in range(end+1):
                if ct[t] == card:
                    cp.add(pos == readers[pt[t]])
                if t < end:
                    nxt = var('q')
                    cp.add_element(pos, v[pt[t]], nxt)
                    pos = nxt
                    path_count += 1
    if fixed:
        for x, z in zip(readers, fixed['r']):
            cp.add(x == z)
        for row, vals in zip(u, fixed['U']):
            for x, z in zip(row, vals):
                cp.add(x == z)
        if shared is not None and 'S' in fixed:
            for x, z in zip(shared, fixed['S']):
                cp.add(x == z)
    if exclude:
        different = []
        sites = exclude.get('_reachable', list(range(n)))
        variables = readers + [u[a][i] for a in range(len(u)) for i in sites]
        values = exclude['r'] + [exclude['U'][a][i] for a in range(len(u)) for i in sites]
        for x, z in zip(variables, values):
            b = cp.new_bool_var('different')
            cp.add(x != z).only_enforce_if(b)
            cp.add(x == z).only_enforce_if(b.Not())
            different.append(b)
        cp.add_bool_or(different)
    return cp, readers, u, shared, endpoints, path_count


def solve(packet, mode, cap, fixed=None, exclude=None):
    start = time.monotonic()
    cp, readers, u, shared, endpoints, count = model(packet, mode, fixed, exclude)
    build = time.monotonic()-start
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 840029
    solver.parameters.max_time_in_seconds = max(.001, cap-build)
    status = solver.solve(cp)
    out = {'status': solver.status_name(status), 'seconds': time.monotonic()-start,
           'build_seconds': build, 'branches': solver.num_branches,
           'conflicts': solver.num_conflicts, 'path_variables': count,
           'model_variables': len(cp.proto.variables),
           'model_constraints': len(cp.proto.constraints)}
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        key = {'D': list(range(packet['N'])),
               'r': [solver.value(x) for x in readers],
               'U': [[solver.value(x) for x in row] for row in u]}
        if shared is not None:
            key['S'] = [solver.value(x) for x in shared]
            key['swaps'] = [[[solver.value(x), solver.value(y)] for x, y in row]
                            for row in endpoints]
        out['key'] = key
    return out


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('packet'); p.add_argument('output')
    p.add_argument('--mode', choices=['generic', 'sparse'], required=True)
    p.add_argument('--cap', type=float, required=True)
    p.add_argument('--fixed'); p.add_argument('--exclude')
    args = p.parse_args()
    packet = json.loads(Path(args.packet).read_text())
    fixed = json.loads(Path(args.fixed).read_text()) if args.fixed else None
    exclude = json.loads(Path(args.exclude).read_text()) if args.exclude else None
    result = solve(packet, args.mode, args.cap, fixed, exclude)
    Path(args.output).write_text(json.dumps(result, separators=(',', ':'))+'\n')
