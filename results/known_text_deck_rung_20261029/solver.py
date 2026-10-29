"""Step123: exact finite-action QF_AUFBV solver. Reads one explicit packet only.

D0=id is a coordinate gauge; no planted component is supplied. The reader map,
common shuffle, and every transposition are unknown. One Z3 thread.
"""
import argparse
import json
import os
from pathlib import Path
import time

for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
          'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[k] = '1'
import z3 as z
z.set_param('parallel.enable', False)
z.set_param('smt.threads', 1)


def solve(p, cap, fixed=None):
    start = time.monotonic()
    n, a, m = p['N'], p['A'], p['m']
    width = (n-1).bit_length()
    B = z.BitVecSort(width)
    val = lambda x: z.BitVecVal(x, width)
    s = z.Solver()
    s.set(random_seed=123000000)
    def variable(name):
        x = z.BitVec(name, width)
        s.add(z.ULT(x, val(n)))
        return x
    def permutation(name):
        arr = z.Array(name, B, B)
        xs = [z.Select(arr, val(i)) for i in range(n)]
        s.add(*[z.ULT(x, val(n)) for x in xs], z.Distinct(xs))
        return arr, xs
    readers = [variable(f'r{i}') for i in range(a)]
    s.add(z.Distinct(readers))
    shared, sites = permutation('S')
    if p['cell'].startswith('uniform'):
        # One n-cycle without supplying its coordinates.
        orbit = [val(0)] + [variable(f'orb{i}') for i in range(1, n)]
        s.add(z.Distinct(orbit))
        for i in range(n):
            s.add(z.Select(shared, orbit[i]) == orbit[(i+1) % n])
        for r in readers:
            s.add(*[z.Select(shared, r) != q for q in readers])
    # TC c is strictly between zero and one: every endpoint pair and every S
    # has positive proposal support. Any reader bank extends to a 41-site F.
    actions, inverses, endpoints = [], [], []
    for letter in range(a):
        old = shared
        pairs = []
        for j in range(m):
            x, y = variable(f'x{letter}_{j}'), variable(f'y{letter}_{j}')
            s.add(z.ULT(x, y))
            new = z.Array(f't{letter}_{j}', B, B)
            s.add(new == z.Store(z.Store(old, x, z.Select(old, y)),
                                 y, z.Select(old, x)))
            old = new
            pairs.append((x, y))
        inv = z.Array(f'v{letter}', B, B)
        for i in range(n):
            s.add(z.Select(inv, z.Select(old, val(i))) == val(i))
        for r in readers:
            s.add(z.Select(old, r) != readers[letter])
        actions.append(old); inverses.append(inv); endpoints.append(pairs)

    # A trie avoids duplicating the shared opening. Track each observed card
    # only to its last observation. Between observations the inverse action is
    # deterministic; no unknown suffix is discarded.
    nodes = [dict(parent=None, letter=None, children={}, observations={})]
    leaves = []
    contradiction = None
    for body in p['known']:
        node = 0; path = [0]
        for t, letter in enumerate(body['pt']):
            c = body['ct'][t]
            prev = nodes[node]['observations'].get(letter)
            if prev is not None and prev != c:
                contradiction = 'same plaintext prefix and letter has two outputs'
                s.add(False)
            nodes[node]['observations'][letter] = c
            children = nodes[node]['children']
            if letter not in children:
                children[letter] = len(nodes)
                nodes.append(dict(parent=node, letter=letter, children={}, observations={}))
            node = children[letter]; path.append(node)
        leaves.append(path)
    qcache = {}
    def position(node, card):
        stack = []
        while node and (node, card) not in qcache:
            stack.append(node); node = nodes[node]['parent']
        value = qcache.get((node, card), val(card))
        for nd in reversed(stack):
            q = variable(f'q{nd}_{card}')
            s.add(q == z.Select(inverses[nodes[nd]['letter']], value))
            qcache[nd, card] = q; value = q
        return value
    for nd, row in enumerate(nodes):
        for letter, card in row['observations'].items():
            s.add(position(nd, card) == readers[letter])
    if fixed:
        for x, v in zip(readers, fixed['r']): s.add(x == val(v))
        for i, v in enumerate(fixed['S']): s.add(sites[i] == val(v))
        for row, values in zip(actions, fixed['U']):
            for i, v in enumerate(values): s.add(z.Select(row, val(i)) == val(v))
    build = time.monotonic()-start
    s.set(timeout=max(1, int(1000*(cap-build))))
    status = s.check()
    out = dict(status=str(status), seconds=time.monotonic()-start,
               build_seconds=build, trie_nodes=len(nodes), path_variables=len(qcache),
               assertions=len(s.assertions()), contradiction=contradiction,
               statistics=str(s.statistics()))
    if status == z.sat:
        model = s.model()
        get = lambda x: model.eval(x, model_completion=True).as_long()
        out['key'] = dict(D=list(range(n)), r=[get(x) for x in readers],
                          S=[get(x) for x in sites],
                          U=[[get(z.Select(row, val(i))) for i in range(n)] for row in actions],
                          swaps=[[[get(x), get(y)] for x, y in row] for row in endpoints])
    elif status == z.unknown:
        out['reason'] = s.reason_unknown()
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('packet'); ap.add_argument('output'); ap.add_argument('--cap', type=float, required=True)
    ap.add_argument('--fixed')
    args = ap.parse_args()
    packet = json.loads(Path(args.packet).read_text())
    fixed = json.loads(Path(args.fixed).read_text()) if args.fixed else None
    result = solve(packet, args.cap, fixed)
    Path(args.output).write_text(json.dumps(result, separators=(',', ':'))+'\n')
