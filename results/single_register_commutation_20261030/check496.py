"""Independent Stage-2 implementation: no Stage-1 module/code imports.

Only stdlib and the separately compiled exhaustive table enumerator are used.
The theorem markdown is hashed for ordering, never parsed as a predicate.
"""
import argparse
import datetime as dt
import hashlib
import itertools as it
import json
import math
import os
from pathlib import Path
import subprocess
import time

D = Path(__file__).resolve().parent
G = D / 'generated'
START = dt.datetime.fromisoformat('2026-10-30T04:45:57+00:00')
CAP = 14400


def dump(p, q):
    p.write_text(json.dumps(q, indent=2, sort_keys=True, allow_nan=False) + '\n')


def clock(stage):
    now = dt.datetime.now(dt.timezone.utc)
    used = (now-START).total_seconds()
    q = dict(stage=stage, utc=now.isoformat(), charged_seconds=used,
             remaining_seconds=CAP-used)
    with (D/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(q)+'\n')
    print(json.dumps(q), flush=True)
    if used > CAP-120:
        raise TimeoutError(stage)
    return CAP-used


def pin(p):
    b = p.read_bytes()
    return dict(path=p.name, bytes=len(b), sha256=hashlib.sha256(b).hexdigest())


def comp(p, q):
    return tuple(p[q[i]] for i in range(len(p)))


def closure(gens, degree):
    identity = tuple(range(degree))
    seen, queue = {identity}, [identity]
    for p in queue:
        for q in gens:
            r = comp(p, q)
            if r not in seen:
                seen.add(r)
                queue.append(r)
    return sorted(seen)


def no_doubles(L, T):
    return all(L[T[s][x]][z] != L[s][x]
               for s in range(len(L)) for x in range(len(L[0]))
               for z in range(len(L[0])))


def pair_map(L, T, s, t, degree):
    # Independent stack DFS; a fixed map must satisfy every reachable pair.
    todo, seen, arrows, inverse = [(s, t)], set(), {}, {}
    while todo:
        u, v = todo.pop()
        if (u, v) in seen:
            continue
        seen.add((u, v))
        for x, (c, d) in enumerate(zip(L[u], L[v])):
            if arrows.get(c, d) != d or inverse.get(d, c) != c:
                return None
            arrows[c], inverse[d] = d, c
            todo.append((T[u][x], T[v][x]))
    if len(arrows) != degree:
        return None
    return tuple(arrows[i] for i in range(degree))


def trace(L, T, s, word):
    out = []
    for x in word:
        out.append(L[s][x])
        s = T[s][x]
    return tuple(out), s


def analyze(L, T, degree, brute=False):
    assert no_doubles(L, T)
    assert all(len(set(row)) == len(row) for row in L)
    n, A = len(L), len(L[0])
    maps = {(s, t): pair_map(L, T, s, t, degree)
            for s in range(n) for t in range(n)}
    assert all(p is not None for p in maps.values())
    actual = sorted(set(maps.values()))
    group = closure(actual, degree)
    nc = sum(comp(p, q) != comp(q, p) for p, q in it.combinations(actual, 2))
    gnc = sum(comp(p, q) != comp(q, p) for p, q in it.combinations(group, 2))
    merges = sum(T[s][x] == T[t][x] for s, t in it.combinations(range(n), 2)
                 for x in range(A))
    q = dict(states=n, outputs=degree, inputs=A, guaranteed_ordered_pairs=n*n,
             realized_maps=len(actual), generated_group_order=len(group),
             realized_noncommuting_unordered_pairs=nc,
             group_noncommuting_unordered_pairs=gnc, one_tick_state_merges=merges)
    if brute:
        word_count = pair_words = fork_words = literal_merges = 0
        for length in range(11):
            for word in it.product(range(A), repeat=length):
                paths = [trace(L, T, s, word) for s in range(n)]
                word_count += 1
                for s in range(n):
                    for t in range(n):
                        assert tuple(maps[s, t][c] for c in paths[s][0]) == paths[t][0]
                        assert s == t or paths[s][1] != paths[t][1]
                        pair_words += 1
                for s in range(n):
                    for a, b in it.combinations(range(A), 2):
                        u, v = T[s][a], T[s][b]
                        _, u1 = trace(L, T, u, word)
                        _, v1 = trace(L, T, v, word)
                        assert (u1 == v1) == (u == v)
                        literal_merges += u == v
                        fork_words += 1
        q.update(max_explicit_word_length=10, words=word_count,
                 ordered_pair_words=pair_words, single_fork_suffix_checks=fork_words,
                 already_equal_forks=literal_merges)
    return q


def permutation_fixture(elements, readers, steps):
    index = {p: i for i, p in enumerate(elements)}
    L = [[g[r] for r in readers] for g in elements]
    T = [[index[comp(g, h)] for h in steps] for g in elements]
    return L, T


def regular_fixture(elements, mult, steps):
    return ([[mult[g][h] for h in steps] for g in range(len(elements))],
            [[mult[g][h] for h in steps] for g in range(len(elements))])


def group_table(elements):
    ix = {p: i for i, p in enumerate(elements)}
    return [[ix[comp(p, q)] for q in elements] for p in elements]


def generated_indices(mult, generators):
    seen, todo = {0}, [0]
    for g in todo:
        for h in generators:
            z = mult[g][h]
            if z not in seen:
                seen.add(z)
                todo.append(z)
    return len(seen)


def group_checks():
    out = {}
    for n in range(2, 13):
        elements = [tuple((j+i) % n for j in range(n)) for i in range(n)]
        elements.sort()  # identity first for these cyclic permutations
        mult = group_table(elements)
        pairs = [(i,) for i in range(1, n)] if n == 2 else list(it.permutations(range(1, n), 2))
        pairs = [p for p in pairs if generated_indices(mult, p) == n]
        checks = []
        for p in pairs:
            L, T = regular_fixture(elements, mult, p)
            q = analyze(L, T, n, brute=False)
            assert q['generated_group_order'] == n and q['group_noncommuting_unordered_pairs'] == 0
            assert q['one_tick_state_merges'] == 0
            checks.append(q)
        L, T = regular_fixture(elements, mult, pairs[0])
        out[f'Z{n}'] = dict(all_ordered_generating_step_tuples=len(pairs),
                            total_guaranteed_ordered_pairs=sum(q['guaranteed_ordered_pairs'] for q in checks),
                            representative=analyze(L, T, n, brute=True))
    S3 = list(it.permutations(range(3)))
    D4 = closure([(1, 2, 3, 0), (0, 3, 2, 1)], 4)
    A4 = [p for p in it.permutations(range(4))
          if sum(p[i] > p[j] for i in range(4) for j in range(i+1, 4)) % 2 == 0]
    # Q8 constructed independently as the left-regular action of signed units.
    # Unit table entries are (sign, absolute basis), 0=1,1=i,2=j,3=k.
    table = [[(1, 0), (1, 1), (1, 2), (1, 3)],
             [(1, 1), (-1, 0), (1, 3), (-1, 2)],
             [(1, 2), (-1, 3), (-1, 0), (1, 1)],
             [(1, 3), (1, 2), (-1, 1), (-1, 0)]]
    units = [(sgn, k) for sgn in (1, -1) for k in range(4)]
    def qm(a, b):
        sign, basis = table[a[1]][b[1]]
        return a[0]*b[0]*sign, basis
    Q8 = sorted(tuple(units.index(qm(u, v)) for v in units) for u in units)
    for name, elements in [('S3', S3), ('D4', D4), ('Q8', Q8), ('A4', A4)]:
        mult = group_table(elements)
        pairs = [p for p in it.permutations(range(1, len(elements)), 2)
                 if generated_indices(mult, p) == len(elements)]
        for steps in pairs:
            L, T = regular_fixture(elements, mult, steps)
            q = analyze(L, T, len(elements))
            assert q['generated_group_order'] == len(elements) and q['group_noncommuting_unordered_pairs'] > 0
            assert q['one_tick_state_merges'] == 0
        L, T = regular_fixture(elements, mult, pairs[0])
        out[name] = dict(all_ordered_generating_step_tuples=len(pairs),
                         representative=analyze(L, T, len(elements), brute=True))
    # The smaller-output faithful S3 witness, with genuinely different steps.
    L, T = permutation_fixture(S3, [0, 1], [(2, 1, 0), (0, 2, 1)])
    out['S3_natural'] = analyze(L, T, 3, brute=True)
    out['S3_natural']['bank'], out['S3_natural']['transition'] = L, T
    assert trace(L, T, 0, (0, 0))[1] == trace(L, T, 0, (1, 1))[1]
    # Literal last-two-output state: encode/decode all inputs, no hidden clock.
    histories = list(it.permutations(range(3), 2))
    L = [[b, next(z for z in range(3) if z not in (b, c))] for b, c in histories]
    T = [[histories.index((c, y)) for y in row] for (b, c), row in zip(histories, L)]
    out['S3_output_memory2'] = analyze(L, T, 3, brute=True)
    for s, history in enumerate(histories):
        for word in it.product(range(2), repeat=10):
            ys, t = trace(L, T, s, word)
            assert histories[t] == ys[-2:]
    out['S3_output_memory2']['initial_key_cardinality'] = 6
    out['S3_output_memory2']['key_bits'] = math.log2(6)
    out['S3_output_memory2']['hidden_bits_given_latest_output'] = 1
    # Disconnected four-state example, NOT a global action of its closure group.
    L, T = [[0, 1], [2, 3], [1, 0], [2, 3]], [[1, 1], [0, 0], [3, 3], [2, 2]]
    out['D4_disconnected4'] = analyze(L, T, 4, brute=True)
    out['D4_disconnected4']['initial_key_cardinality'] = 4
    out['D4_disconnected4']['key_bits'] = 2
    assert out['D4_disconnected4']['generated_group_order'] == 8
    assert out['S3_natural']['generated_group_order'] == 6
    # Minimal output-driven same-y commutation counterexample.
    L, T = [[1], [0]], [[1], [0]]
    out['T2_output_driven_minimal'] = analyze(L, T, 2, brute=True)
    counter = []
    for s, y in it.product(range(2), repeat=2):
        delta_Hs_y, H_delta_s_y = y, 1-y
        assert delta_Hs_y != H_delta_s_y
        counter.append([s, y, delta_Hs_y, H_delta_s_y])
    out['T2_output_driven_minimal']['fixed_y_failures'] = counter
    # Complete plaintext-window states merge, but fail the universal no-double rule.
    windows = []
    for A, w in it.product((2, 3), range(1, 4)):
        states = list(it.product(range(A), repeat=w))
        count = 0
        for s, t in it.product(states, repeat=2):
            for word in states:
                h, k = s, t
                for x in word:
                    h, k = (h+(x,))[-w:], (k+(x,))[-w:]
                assert h == k
                count += 1
        for x in range(A):
            h = (x,)*w
            assert (h+(x,))[-w:] == h  # any output at (h,x) then doubles
        windows.append(dict(inputs=A, width=w, ordered_start_pair_words=count,
                            constant_word_has_fixed_state=True))
    out['T2_plaintext_windows'] = windows
    # A quotient need not carry a well-defined relabelled history action.
    F = lambda h: h[0] & h[1]
    h, k = (0, 0), (0, 1)
    assert F(h) == F(k) and F(tuple(1-x for x in h)) != F(tuple(1-x for x in k))
    out['output_window_quotient_boundary'] = dict(h=h, k=k, F='binary AND',
                                               sigma=[1, 0], lift_well_defined=False)
    return out


def census():
    clock('stage2_exhaustive_before')
    cells = [(n, m, a) for n in range(1, 5) for m in range(2, 6) for a in (1, 2)]
    cells += [(n, 4, 3) for n in range(1, 5)] + [(5, 3, 2), (6, 3, 2)]
    rows = []
    exe = str(G/'exhaust496')
    for n, m, a in cells:
        begin = time.monotonic()
        r = subprocess.run([exe, str(n), str(m), str(a)], check=True,
                           capture_output=True, text=True, timeout=min(1200, clock(f'cell_{n}_{m}_{a}_before')-300))
        q = json.loads(r.stdout)
        q['elapsed_seconds'] = time.monotonic()-begin
        rows.append(q)
        dump(D/'CENSUS_PROGRESS.json', rows)
        clock(f'cell_{n}_{m}_{a}_checkpoint')
    obs = []
    for n, a in [(2, 1), (3, 2), (4, 2), (5, 2), (6, 2)]:
        r = subprocess.run([exe, 'observable', str(n), str(a)], check=True,
                           capture_output=True, text=True, timeout=300)
        obs.append(json.loads(r.stdout))
        clock(f'observable_{n}_checkpoint')
    dump(D/'CENSUS.json', dict(unrestricted=rows, observable_permutation_classes=obs))
    assert all(q['merging'] == 0 for q in rows+obs)
    assert all(q['nonabelian'] == 0 for q in rows if q['states'] <= 3)
    assert any(q['states'] == 4 and q['nonabelian'] > 0 for q in rows)
    assert all(q['connected_nonabelian'] == 0 for q in rows if q['states'] < 6)
    assert any(q['states'] == 6 and q['connected_nonabelian'] > 0 for q in rows+obs)
    assert all(q['nonabelian'] == 0 for q in obs if q['states'] in (2, 3, 5))
    clock('stage2_exhaustive_checkpoint')
    return rows, obs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['run', 'fixtures', 'replay'])
    args = parser.parse_args()
    os.environ.update(TMPDIR=str(G/'tmp'), PYTHONDONTWRITEBYTECODE='1')
    try:
        os.nice(10)
        priority = dict(nice=os.getpriority(os.PRIO_PROCESS, 0), own_process_only=True)
    except PermissionError as e:
        priority = dict(request='own process nice +10', status='sandbox denied', error=str(e))
    dump(D/'PRIORITY.json', priority)
    if args.mode == 'run':
        clock('stage1_theory_checkpoint')
        dump(D/'STAGE1_SEAL.json', dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),
             files=[pin(D/n) for n in ('THEORY.md', 'exhaust496.cpp', 'check496.py')]))
        subprocess.run(['clang++', '-O3', '-std=c++17', str(D/'exhaust496.cpp'), '-o', str(G/'exhaust496')], check=True)
        rows, obs = census()
    clock('stage2_fixtures_before')
    q = group_checks()
    if args.mode == 'replay':
        assert q == json.loads((D/'FIXTURES.json').read_text())
        dump(D/'FIXTURE_REPLAY.json', dict(status='exact structural and numerical match',
             explicit_pair_words=sum(v.get('representative', v).get('ordered_pair_words', 0)
                                     for v in q.values() if isinstance(v, dict))))
    else:
        dump(D/'FIXTURES.json', q)
    clock('stage2_fixtures_checkpoint')
    if args.mode == 'run':
        dump(D/'STAGE2_STATUS.json', dict(status='AGREES_WITH_STAGE1', disagreements=0,
             no_nonliteral_survival_and_same_suffix_merge_escape=True,
             stages3_4='NOT RUN: prerequisite escape does not exist under future coverage and universal pair survival',
             verdict='ABELIAN_OBSTRUCTION_DECK_ESCAPE'))


if __name__ == '__main__':
    main()
