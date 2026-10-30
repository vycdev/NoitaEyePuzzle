"""Supplementary independent finite checks and small Python/C++ cross-census.

Imports only the other Stage-2 checker, never Stage-1 code. The four-state S3
coset domain is exhausted, not described as the unrestricted N4/Y6/A3 space.
"""
import itertools as it
import json
import math
from pathlib import Path
import sys
import check496 as C

D = Path(__file__).resolve().parent


def python_cell(n, m, A):
    counts = dict(machines=0, covered=0, aliases=0, guaranteed=0, nonabelian=0,
                  connected=0, connected_nonabelian=0, merging=0)
    for L in it.product(list(it.permutations(range(m), A)), repeat=n):
        options = [[t for t in range(n) if L[s][x] not in L[t]]
                   for s in range(n) for x in range(A)]
        for table in it.product(*options):
            counts['machines'] += 1
            T = [table[s*A:(s+1)*A] for s in range(n)]
            def reachable(s):
                visited, q = {s}, [s]
                for t in q:
                    for u in T[t]:
                        if u not in visited:
                            visited.add(u)
                            q.append(u)
                return visited
            reach = [reachable(s) for s in range(n)]
            if any({c for t in nodes for c in L[t]} != set(range(m)) for nodes in reach):
                continue
            counts['covered'] += 1
            maps = [C.pair_map(L, T, s, t, m) for s, t in it.product(range(n), repeat=2)]
            if any(p is None for p in maps):
                continue
            identity = tuple(range(m))
            if any(maps[s*n+t] == identity for s, t in it.combinations(range(n), 2)):
                counts['aliases'] += 1
                continue
            counts['guaranteed'] += 1
            nonabelian = any(C.comp(p, q) != C.comp(q, p) for p, q in it.combinations(set(maps), 2))
            counts['nonabelian'] += nonabelian
            counts['connected'] += len(reach[0]) == n
            counts['connected_nonabelian'] += nonabelian and len(reach[0]) == n
            counts['merging'] += any(len({T[s][x] for s in range(n)}) < n for x in range(A))
    return counts


def global_lifts(L, T, degree):
    maps = {(s, t): C.pair_map(L, T, s, t, degree)
            for s, t in it.product(range(len(L)), repeat=2)}
    group = C.closure(list(set(maps.values())), degree)
    return sum(all(any(maps[s, t] == sigma for t in range(len(L)))
                   for s in range(len(L))) for sigma in group)


def coset_checks():
    group = list(it.permutations(range(3)))
    identity = (0, 1, 2)
    tested, example = 0, None
    for h in group:
        if h == identity or C.comp(h, h) != identity:
            continue
        H = {identity, h}
        cosets = {frozenset((g, C.comp(g, h))) for g in group}
        orbits = sorted({frozenset((r, C.comp(h, r))) for r in group}, key=lambda z: sorted(z))
        for other in sorted(cosets-{frozenset(H)}, key=lambda z: sorted(z)):
            states = sorted(H | set(other))
            T = [[states.index(C.comp(p, h))]*3 for p in states]
            for reps in it.product(*(sorted(orb) for orb in orbits)):
                for R in it.permutations(reps):
                    L = [[group.index(C.comp(p, r)) for r in R] for p in states]
                    q = C.analyze(L, T, 6)
                    assert q['generated_group_order'] == 6
                    assert q['realized_maps'] == 6 and q['one_tick_state_merges'] == 0
                    assert global_lifts(L, T, 6) == 2
                    tested += 1
                    if example is None:
                        example = dict(bank=L, transition=T, result=C.analyze(L, T, 6, brute=True),
                                       group_maps_with_global_lift=2, initial_key_cardinality=4,
                                       initial_key_bits=2)
    assert tested == 288
    return dict(exhaustive_coset_cases=tested, representative=example)


def raw_class_boundaries():
    # Behavioral aliases merge, while an S3 exists solely on never-used labels.
    L, T = [[0], [1], [1]], [[1], [0], [0]]
    assert C.no_doubles(L, T)
    assert C.trace(L, T, 1, (0,))[1] == C.trace(L, T, 2, (0,))[1]
    unused_generators = [(0, 1, 3, 2, 4), (0, 1, 2, 4, 3)]
    unused_group = C.closure(unused_generators, 5)
    assert len(unused_group) == 6
    for sigma in unused_group:
        for length in range(11):
            u, _ = C.trace(L, T, 1, (0,)*length)
            v, _ = C.trace(L, T, 2, (0,)*length)
            assert tuple(sigma[c] for c in u) == v
    # Prove by complete two-state transition enumeration that a no-double
    # machine with one input cannot have a merging transition.
    two_state_merges = 0
    for out in it.product(range(5), repeat=2):
        for nxt in it.product(range(2), repeat=2):
            if all(out[nxt[s]] != out[s] for s in range(2)):
                two_state_merges += len(set(nxt)) < 2
    assert two_state_merges == 0
    # Explicit bounded-word finite coincidences must not be universalized.
    # Fixed output relabelings always agree on a realized closing triangle;
    # independent selected pair arrows away from overlap need not do so.
    p, q = (1, 0, 2), (0, 2, 1)
    assert C.comp(p, q) != C.comp(q, p)
    return dict(unused_label_S3_order=6, observable_labels=[0, 1],
                aliased_states=[1, 2], merged_after_ticks=1,
                nonliteral_observable_survival=False,
                exhaustive_two_state_one_input_no_double_merges=two_state_merges,
                initial_state_minimized_cardinality=2)


def main():
    C.clock('stage2_supplement_before')
    C.dump(D/'SUPPLEMENT_SEAL.json', dict(theory=C.pin(D/'THEORY_SUPPLEMENT.md'),
                                         checker=C.pin(D/'verify496.py')))
    census = json.loads((D/'CENSUS.json').read_text())
    comparisons = []
    for row in census['unrestricted']:
        n, m, A = (row[k] for k in ('states', 'outputs', 'inputs'))
        if n <= 3 and m <= 4 and A <= 2:
            counts = python_cell(n, m, A)
            assert all(counts[k] == row[k] for k in counts), (n, m, A, counts, row)
            comparisons.append(dict(states=n, outputs=m, inputs=A, **counts))
    q = dict(python_cpp_cross_census=comparisons,
             smallest_generated_S3=coset_checks(), raw_boundaries=raw_class_boundaries(),
             exact_key_counts=dict(global_S3=6, global_S3_bits=math.log2(6),
                                   disconnected4=4, disconnected4_bits=2,
                                   analytic_D83=166, analytic_D83_bits=math.log2(166),
                                   D83_hidden_states_given_last_label=2),
             disagreements=0)
    if len(sys.argv) > 1 and sys.argv[1] == 'replay':
        assert q == json.loads((D/'SUPPLEMENT.json').read_text())
        C.dump(D/'SUPPLEMENT_REPLAY.json', dict(status='exact match', cells=len(comparisons),
              coset_cases=q['smallest_generated_S3']['exhaustive_coset_cases']))
    else:
        C.dump(D/'SUPPLEMENT.json', q)
    C.clock('stage2_supplement_checkpoint')


if __name__ == '__main__':
    main()
