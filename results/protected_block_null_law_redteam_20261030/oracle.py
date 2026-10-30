"""Complete small-state laws. Exact enumeration/counts; explicitly floating propagation."""
import hashlib
import itertools as it
import json
import math
from collections import Counter, defaultdict
from fractions import Fraction as F

import numpy as np

from interpreter import bases, independent_partial, masks

HORIZONS = [0, 1, 16, 256, 2048]
ERROR = 1e-10
LIMIT = 200000
WORD = 2**32


def frac(q):
    return f'{q.numerator}/{q.denominator}'


def choices(n):
    """Exact marginal of floor(n*U/2^32) for a uniform 32-bit word."""
    return [F(((k+1)*WORD+n-1)//n - (k*WORD+n-1)//n, WORD) for k in range(n)]


def multiset_orders(counts):
    counts = Counter({k: v for k, v in counts.items() if v})
    n = sum(counts.values())
    def rec(prefix):
        if len(prefix) == n:
            yield tuple(prefix)
        else:
            for v in sorted(counts):
                if counts[v]:
                    counts[v] -= 1
                    yield from rec(prefix+[v])
                    counts[v] += 1
    yield from rec([])


def completions(s, row):
    left = Counter(s)
    free = []
    for t, a in enumerate(row):
        if a is None:
            free.append(t)
        else:
            left[a] -= 1
    pool = tuple(v for v in sorted(left) for _ in range(left[v]))
    legal, all_count = [], 0
    for v in multiset_orders(left):
        out = list(row)
        for t, a in zip(free, v):
            out[t] = a
        all_count += 1
        if all(a != b for a, b in zip(out, out[1:])):
            legal.append(tuple(out))
    # Enumerate every Fisher-Yates index path with exact floor-word weights.
    # Distinct-value permutations need not have equal probability under floor(n U / 2^32).
    weighted = {pool: F(1)}
    for j in range(len(pool)-1, 0, -1):
        nxt = defaultdict(F)
        for seq, mass in weighted.items():
            for k, w in enumerate(choices(j+1)):
                a = list(seq)
                a[j], a[k] = a[k], a[j]
                nxt[tuple(a)] += mass*w
        weighted = dict(nxt)
    assert sum(weighted.values()) == 1
    legal_weights = {}
    for v, mass in weighted.items():
        out = list(row)
        for t, a in zip(free, v):
            out[t] = a
        if tuple(out) in legal:
            legal_weights[tuple(out)] = mass
    assert len(legal_weights) == len(legal)
    assert all_count == math.factorial(len(pool)) // math.prod(math.factorial(v) for v in left.values())
    return legal, all_count, legal_weights


def full_row_oracle(s, row, N):
    """Independent Cartesian enumeration: no residual pools or multiset recursion."""
    return sorted(v for v in it.product(range(N), repeat=len(s))
                  if Counter(v) == Counter(s) and all(a != b for a, b in zip(v, v[1:]))
                  and all(a is None or a == v[t] for t, a in enumerate(row)))


def cap_success(q, cap):
    if q == 0:
        return 0.0
    if q == 1:
        return 1.0
    return -math.expm1(cap * math.log1p(-float(q)))


def components(counts):
    remaining = set(range(len(counts)))
    result = []
    while remaining:
        seen, todo = set(), [min(remaining)]
        while todo:
            i = todo.pop()
            if i in seen:
                continue
            seen.add(i)
            todo.extend(j for j, w in enumerate(counts[i]) if w and j not in seen)
        remaining -= seen
        result.append(sorted(seen))
    return result


def transition(states, must, N, biased=False, asymmetric=False):
    lookup = {p: i for i, p in enumerate(states)}
    weights = choices(N) if biased else [F(1, N)]*N
    T = [[F(0) for _ in states] for _ in states]
    for i, P in enumerate(states):
        for a in range(N):
            for b in range(N):
                C = list(P)
                C[a], C[b] = C[b], C[a]
                j = lookup.get(tuple(C), i) if a not in must and b not in must else i
                # Intentionally faulty instrument: forbid moves toward smaller state indices.
                if asymmetric and j < i:
                    j = i
                T[i][j] += weights[a]*weights[b]
    assert all(sum(row) == 1 for row in T)
    return T


def tv(a, b):
    return sum(abs(a.get(k, 0.0)-b.get(k, 0.0)) for k in a.keys() | b.keys())/2


def analyze(carrier, limit=LIMIT):
    N, op = carrier['N'], carrier['OPEN']
    packet = {'S': carrier['S'], 'H': carrier['H']}
    _, _, must = masks(packet, op)
    states = []
    for P in it.permutations(range(N)):
        valid = all(P[a] == a for a in must)
        if valid:
            assert (bases(packet, P, op) is not None) == independent_partial(packet, P, op)
        if valid and independent_partial(packet, P, op):
            states.append(P)
    identity = states.index(tuple(range(N)))
    exact = transition(states, must, N)
    floor = transition(states, must, N, biased=True)
    # Separate count derivation: each unordered available swap has two ordered proposals.
    for i, P in enumerate(states):
        counts = [0]*len(states)
        for j, Q in enumerate(states):
            diff = [a for a in range(N) if P[a] != Q[a]]
            if len(diff) == 2 and not must.intersection(diff) and P[diff[0]] == Q[diff[1]] and P[diff[1]] == Q[diff[0]]:
                counts[j] = 2
        counts[i] = N*N-sum(counts)
        assert [F(x, N*N) for x in counts] == exact[i]
    assert all(exact[i][j] == exact[j][i] and floor[i][j] == floor[j][i]
               for i in range(len(states)) for j in range(len(states)))
    comps = components(exact)
    reach = next(c for c in comps if identity in c)
    rows, allcounts, weights, Ms, qs, floorqs = [], [], [], [], [], []
    for P in states:
        B = bases(packet, P, op)
        row_out, denoms, row_w = [], [], []
        for s, row in zip(packet['S'], B):
            good, count, w = completions(s, row)
            assert sorted(good) == full_row_oracle(s, row, N)
            row_out.append(good)
            denoms.append(count)
            row_w.append(w)
        rows.append(row_out)
        allcounts.append(denoms)
        weights.append(row_w)
        Ms.append(math.prod(map(len, row_out)))
        qs.append([F(len(g), d) for g, d in zip(row_out, denoms)])
        floorqs.append([sum(w.values(), F(0)) for w in row_w])
    count_product = sum(Ms)
    known = count_product <= limit
    packet_states = defaultdict(list)
    if known:
        for i, row in enumerate(rows):
            for completed in it.product(*row):
                packet_states[completed].append(i)
        assert sum(map(len, packet_states.values())) == count_product
    reachable_packets = {k: v for k, v in packet_states.items() if any(i in reach for i in v)}
    cap = carrier.get('cap', 100000)
    success = [math.prod(cap_success(q, cap) for q in row) for row in qs]
    floor_success = [math.prod(cap_success(q, cap) for q in row) for row in floorqs]
    full_uniform = {k: 1/len(packet_states) for k in packet_states}
    reach_uniform = {k: 1/len(reachable_packets) for k in reachable_packets}
    stationary = {i: 1/len(reach) for i in reach}

    def push(dist, biased=False):
        succ = floor_success if biased else success
        mass = sum(dist[i]*succ[i] for i in range(len(states)))
        out = defaultdict(float)
        if mass and known:
            for completed, origins in packet_states.items():
                for i in origins:
                    if dist[i] and succ[i]:
                        if biased:
                            conditional = math.prod(float(weights[i][b][v]/floorqs[i][b]) for b, v in enumerate(completed))
                        else:
                            conditional = 1/Ms[i]
                        out[completed] += dist[i]*succ[i]*conditional/mass
            assert abs(sum(out.values())-1) <= ERROR
        return dict(out), mass

    numerical = {}
    max_diff = 0.0
    for label, T in [('uniform_indices', exact), ('iid_floor_words', floor)]:
        matrix = np.array([[float(q) for q in row] for row in T])
        v0 = np.zeros(len(states))
        v0[identity] = 1
        iterative = v0.copy()
        for h in range(max(HORIZONS)+1):
            if h in HORIZONS:
                other = v0 @ np.linalg.matrix_power(matrix, h)
                discrepancy = float(np.abs(iterative-other).sum())
                max_diff = max(max_diff, discrepancy)
                assert discrepancy <= ERROR and abs(float(iterative.sum())-1) <= ERROR
                assert float(iterative.min()) >= -ERROR and float(other.min()) >= -ERROR
                pushed, mass = push(iterative, label == 'iid_floor_words')
                numerical[f'{label}:{h}'] = {
                    'P_TV_reachable_uniform': tv(dict(enumerate(iterative)), stationary),
                    'P_TV_global_uniform': tv(dict(enumerate(iterative)), {i: 1/len(states) for i in range(len(states))}),
                    'success_probability': mass,
                    'packet_TV_reachable_uniform': tv(pushed, reach_uniform) if mass and known else None,
                    'packet_TV_global_uniform': tv(pushed, full_uniform) if mass and known else None,
                }
            iterative = iterative @ matrix
    # Exact stationary conditional-output law (ideal uniform indices, infinite cap).
    good_reach = [i for i in reach if Ms[i]]
    exact_stationary = {}
    if known and good_reach:
        for completed, origins in packet_states.items():
            exact_stationary[completed] = sum((F(1, len(good_reach)*Ms[i]) for i in origins if i in good_reach), F(0))
        assert sum(exact_stationary.values()) == 1
    stationary_tv = sum((abs(w - (F(1, len(reachable_packets)) if k in reachable_packets else F(0)))
                         for k, w in exact_stationary.items()), F(0))/2 if exact_stationary else None
    floor_shuffle_tvs = []
    for i in range(len(states)):
        for b in range(3):
            q = floorqs[i][b]
            n = len(rows[i][b])
            if n:
                floor_shuffle_tvs.append(sum((abs(w/q-F(1, n)) for w in weights[i][b].values()), F(0))/2)
    summary = {
        'name': carrier['name'], 'N': N, 'lengths': list(map(len, packet['S'])), 'OPEN': op,
        'must': sorted(must), 'H_windows': len(packet['H']), 'feasible_P': len(states),
        'components': list(map(len, comps)), 'identity_component': len(reach),
        'completion_count_vectors': [list(map(len, r)) for r in rows], 'M_by_P': Ms,
        'positive_M_values': sorted({m for m in Ms if m}),
        'zero_completion_P': [list(states[i]) for i, m in enumerate(Ms) if not m],
        'identity_reachable_zero_completion_P': [list(states[i]) for i in reach if not Ms[i]],
        'annotated_count': count_product, 'product_limit': limit,
        'packet_enumeration': 'EXACT' if known else 'UNKNOWN_PRODUCT_CAP',
        'distinct_packets': len(packet_states) if known else None,
        'reachable_distinct_packets': len(reachable_packets) if known else None,
        'packet_annotation_multiplicities': sorted(set(map(len, packet_states.values()))) if known else None,
        'reachable_stationary_ideal_infinite_cap_packet_TV': frac(stationary_tv) if stationary_tv is not None else None,
        'max_floor_shuffle_conditional_TV_exact': frac(max(floor_shuffle_tvs, default=F(0))),
        'detailed_balance_uniform_P': True, 'numerical_error_allowance': ERROR,
        'propagation_roundoff_bound': 'For n<=6 here, h<=2048: h*(gamma_6+6u)<3e-12 for a probability vector; binary-power agreement is independent. Packet normalization at success>=.5 and <=216 packet atoms keeps the declared 1e-10 allowance conservative.',
        'positive_body_cap_failure_upper_bound': 'exp(-100000/720) < 4.81e-61; all positive ideal q >=1/720 on length<=6 carriers; zero-q bodies fail certainly. iid floor q is recorded exactly.',
        'independent_propagation_max_L1_difference': max_diff, 'horizons': numerical,
        'cap': cap, 'cap_success_law': 'product_i [1-(1-q_i)^cap]; q_i exact below',
        'q_by_P_body': [[frac(q) for q in row] for row in qs],
        'iid_floor_q_by_P_body': [[frac(q) for q in row] for row in floorqs],
    }
    graph = {'states': states, 'components': comps, 'identity_index': identity,
             'ordered_uniform_proposal_counts': [[int(q*N*N) for q in row] for row in exact],
             'uniform_denominator': N*N, 'iid_floor_transition': [[frac(q) for q in row] for row in floor]}
    packet_law = [{'packet': k, 'origins': v, 'ideal_reachable_stationary_infinite_cap_mass': frac(exact_stationary.get(k, F(0)))}
                  for k, v in sorted(packet_states.items())] if known else []
    return summary, graph, packet_law


def sensitivity(carrier):
    s, g, packets = analyze(carrier)
    states = [tuple(p) for p in g['states']]
    must = set(s['must'])
    bad = transition(states, must, carrier['N'], asymmetric=True)
    asymmetric = any(bad[i][j] != bad[j][i] for i in range(len(states)) for j in range(len(states)))
    assert asymmetric
    witness = next((i, j) for i in range(len(states)) for j in range(len(states)) if bad[i][j] != bad[j][i])
    # Multiplicity-weighted P sampling would yield a uniform annotated law, unlike uniform P.
    ideal = {json.dumps(p['packet']): F(p['ideal_reachable_stationary_infinite_cap_mass']) for p in packets}
    annotated = sum(s['M_by_P'])
    changed = {json.dumps(p['packet']): F(len(p['origins']), annotated) for p in packets}
    distance = sum((abs(ideal[k]-changed[k]) for k in ideal), F(0))/2
    assert distance > 0
    return {'asymmetric_proposal_detected': asymmetric,
            'asymmetric_detailed_balance_witness': {'indices': witness,
                'forward': frac(bad[witness[0]][witness[1]]), 'reverse': frac(bad[witness[1]][witness[0]])},
            'asymmetric_transition': [[frac(q) for q in row] for row in bad],
            'completion_weight_change_TV_exact': frac(distance),
            'fixture': carrier['name'], 'instrument_only': True}
