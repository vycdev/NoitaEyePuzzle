"""Step444 independent finite-state oracle, written afresh; no step428 oracle import.

Exact rational graph, shuffle and stationary arithmetic. Horizon propagation is
floating point with an explicit conservative bound. Direct whole-body enumeration
in direct_enumerator.py supplies the second count and push-forward derivation.
"""
import itertools as it
import math
from collections import Counter, defaultdict
from fractions import Fraction as F

import numpy as np

from direct_enumerator import enumerate_carrier, direct_stationary

HORIZONS = [0, 1, 16, 256, 2048]
ERROR = 1e-10
WORD = 2**32
LIMIT = 200000


def rational(q):
    return f'{q.numerator}/{q.denominator}'


def floor_weights(n):
    # k <= n*word/2^32 < k+1: ceil((k+1)*2^32/n)-ceil(k*2^32/n).
    edges = [(k*WORD+n-1)//n for k in range(n+1)]
    counts = [edges[k+1]-edges[k] for k in range(n)]
    assert sum(counts) == WORD and max(counts)-min(counts) <= 1
    # Independent endpoint inequalities certify the integer preimage count.
    for k, count in enumerate(counts):
        lo, hi = edges[k], edges[k+1]-1
        assert lo*n//WORD == hi*n//WORD == k
        assert lo == 0 or (lo-1)*n//WORD == k-1
        assert hi == WORD-1 or (hi+1)*n//WORD == k+1
        assert count == hi-lo+1
    return [F(x, WORD) for x in counts]


def known(c, P):
    covered = [set() for _ in c['S']]
    for h in c['H']:
        covered[h['i']].update(range(h['start'], h['start']+h['length']))
        covered[h['j']].update(range(h['other_start'], h['other_start']+h['length']))
    must = {s[t] for i, s in enumerate(c['S']) for t in covered[i] if t <= c['OPEN'][i]}
    if any(P[x] != x for x in must):
        return None, must
    result = []
    for i, s in enumerate(c['S']):
        row = tuple(v if t <= c['OPEN'][i] else P[v] if t in covered[i] else None
                    for t, v in enumerate(s))
        used = Counter(v for v in row if v is not None)
        hist = Counter(s)
        if any(n > hist[v] for v, n in used.items()):
            return None, must
        if any(a is not None and a == b for a, b in zip(row, row[1:])):
            return None, must
        result.append(row)
    return result, must


def fill_words(source, partial):
    """Primary completion enumerator: prefix recursion with remaining counts."""
    counts = Counter(source)
    completed = []
    def visit(prefix):
        t = len(prefix)
        if t == len(source):
            completed.append(tuple(prefix))
            return
        allowed = sorted(counts) if partial[t] is None else [partial[t]]
        for value in allowed:
            if counts[value] > 0 and (not prefix or value != prefix[-1]):
                counts[value] -= 1
                visit(prefix+[value])
                counts[value] += 1
    visit([])
    return completed


def shuffle_law(source, partial, floor):
    """Enumerate Fisher-Yates choice paths on distinct INDEXED residual items.

    Equal labels are aggregated only at the end. This is independent of completion
    prefix recursion, and ideal path masses verify uniform multiset orders.
    """
    left = Counter(source)-Counter(v for v in partial if v is not None)
    values = tuple(v for v in sorted(left) for _ in range(left[v]))
    bounds = list(range(len(values), 1, -1))
    probabilities = {n: floor_weights(n) if floor else [F(1, n)]*n for n in bounds}
    outputs = defaultdict(F)
    all_outputs = defaultdict(F)
    paths = it.product(*(range(n) for n in bounds))
    for path in paths:
        order = list(range(len(values)))
        weight = F(1)
        for n, k in zip(bounds, path):
            order[n-1], order[k] = order[k], order[n-1]
            weight *= probabilities[n][k]
        shuffled = tuple(values[index] for index in order)
        all_outputs[shuffled] += weight
        stream = iter(shuffled)
        word = tuple(next(stream) if x is None else x for x in partial)
        if all(a != b for a, b in zip(word, word[1:])):
            outputs[word] += weight
    d = math.factorial(len(values))//math.prod(math.factorial(n) for n in left.values())
    assert len(all_outputs) == d and sum(all_outputs.values()) == 1
    if not floor:
        assert set(all_outputs.values()) == {F(1, d)}
    return dict(outputs), d


def graph(states, must, N, floor=False, mutant=False):
    index = {P: i for i, P in enumerate(states)}
    weights = floor_weights(N) if floor else [F(1, N)]*N
    T = [[F(0) for _ in states] for _ in states]
    counts = [[0 for _ in states] for _ in states]
    for i, P in enumerate(states):
        for a, b in it.product(range(N), repeat=2):
            j = i
            if a != b and a not in must and b not in must:
                Q = tuple(P[b] if t == a else P[a] if t == b else P[t] for t in range(N))
                j = index.get(Q, i)
            if mutant and j < i:
                j = i
            T[i][j] += weights[a]*weights[b]
            counts[i][j] += 1
    assert all(sum(row) == 1 for row in T)
    return T, counts


def components(T):
    unseen = set(range(len(T)))
    groups = []
    while unseen:
        start = min(unseen)
        reached, todo = {start}, [start]
        while todo:
            i = todo.pop()
            for j, q in enumerate(T[i]):
                if q and j not in reached:
                    reached.add(j)
                    todo.append(j)
        groups.append(sorted(reached))
        unseen -= reached
    return groups


def exact_retry_check(weights, cap=3):
    """Direct first-success recursion vs geometric formula, exactly rational."""
    q = sum(weights.values(), F(0))
    failure, output = F(1), defaultdict(F)
    for attempt in range(cap):
        for word, probability in weights.items():
            output[word] += failure*probability
        failure *= 1-q
    assert sum(output.values()) == 1-(1-q)**cap
    if q:
        assert all(mass/(1-failure) == weights[w]/q for w, mass in output.items())
    else:
        assert not output and failure == 1
    return dict(output), 1-failure


def tv(a, b):
    return sum(abs(a.get(k, 0)-b.get(k, 0)) for k in a.keys() | b.keys())/2


def analyze(c, limit=LIMIT):
    direct = enumerate_carrier(c)
    states = []
    partials = []
    must = None
    for P in it.permutations(range(c['N'])):
        partial, restrictions = known(c, P)
        must = restrictions
        assert (partial is not None) == (P in direct), 'independent feasible-P sets'
        if partial is not None:
            states.append(P)
            partials.append(partial)
    identity = states.index(tuple(range(c['N'])))
    T, ordered = graph(states, must, c['N'])
    W, _ = graph(states, must, c['N'], floor=True)
    # Second transition derivation from state differences, not ordered proposals.
    for i, P in enumerate(states):
        nonloops = {}
        for j, Q in enumerate(states):
            difference = [k for k in range(c['N']) if P[k] != Q[k]]
            if len(difference) == 2:
                a, b = difference
                if not {a, b} & must and Q[a] == P[b] and Q[b] == P[a]:
                    nonloops[j] = 2
        expected = [nonloops.get(j, 0) for j in range(len(states))]
        expected[i] = c['N']**2-sum(expected)
        assert expected == ordered[i]
    assert all(T[i][j] == T[j][i] and W[i][j] == W[j][i]
               for i in range(len(states)) for j in range(len(states)))
    comps = components(T)
    assert comps == components(W)
    reachable = next(g for g in comps if identity in g)
    bodies, denom, ideal, floor, qideal, qfloor = [], [], [], [], [], []
    retry_receipts = []
    max_floor_tv = F(0)
    for i, P in enumerate(states):
        completed, ds, wi, wf, qi, qf = [], [], [], [], [], []
        retries = []
        for b, (source, partial) in enumerate(zip(c['S'], partials[i])):
            good = fill_words(source, partial)
            assert sorted(good) == sorted(direct[P][b]), 'second direct completion count'
            iw, d = shuffle_law(source, partial, False)
            fw, fd = shuffle_law(source, partial, True)
            assert sorted(iw) == sorted(fw) == sorted(good) and fd == d
            assert all(v == F(1, d) for v in iw.values())
            for weights in (iw, fw):
                _, a = exact_retry_check(weights)
                retries.append(rational(a))
            completed.append(good)
            ds.append(d)
            wi.append(iw)
            wf.append(fw)
            qi.append(sum(iw.values(), F(0)))
            qf.append(sum(fw.values(), F(0)))
            if fw:
                max_floor_tv = max(max_floor_tv, tv({w: v/qf[-1] for w, v in fw.items()},
                                                     {w: F(1, len(good)) for w in good}))
        bodies.append(completed)
        denom.append(ds)
        ideal.append(wi)
        floor.append(wf)
        qideal.append(qi)
        qfloor.append(qf)
        retry_receipts.append(retries)
    M = [math.prod(map(len, row)) for row in bodies]
    annotated = sum(M)
    known_packets = annotated <= limit
    origins = defaultdict(list)
    if known_packets:
        for i, rows in enumerate(bodies):
            for packet in it.product(*rows):
                origins[packet].append(i)
        second_origins, second_law = direct_stationary(direct, [states[i] for i in reachable])
        assert {k: [states[i] for i in v] for k, v in origins.items()} == second_origins
        assert sum(map(len, origins.values())) == annotated
    reach_packets = {p for p, os in origins.items() if set(os) & set(reachable)}
    good_reach = [i for i in reachable if M[i]]
    stationary = {}
    if known_packets and good_reach:
        for packet, os in origins.items():
            stationary[packet] = sum((F(1, len(good_reach)*M[i]) for i in os if i in good_reach), F(0))
        assert sum(stationary.values()) == 1
        assert {k: v for k, v in stationary.items() if v} == second_law, 'second direct packet law'
    target = {p: F(1, len(reach_packets)) for p in reach_packets}
    stationary_tv = tv(stationary, target) if stationary else None
    cap = c.get('cap', 100000)
    assert cap == 100000, 'production toy menu cap unchanged'
    all_q = [q for model in (qideal, qfloor) for row in model for q in row if q]
    assert min(all_q) >= F(1, 1024)
    # For positive q, A_i differs from 1 by at most exp(-C/1024).
    # We deliberately round A_i to 1, with this explicit truncation bound; zero-q
    # remains exactly zero. Finite-cap formula is separately checked at C=3.
    cap_error = len(c['S'])*math.exp(-cap/1024)
    n, u = len(states), 2**-53
    per_step = (n+3)*u/(1-(n+3)*u)
    propagation_bound = math.expm1(max(HORIZONS)*per_step)
    rounding_bound = 32*max(annotated, 1)*u/0.49
    tv_bound = 2*propagation_bound/0.49+rounding_bound+4*cap_error/0.49
    assert tv_bound < ERROR
    finite = {}
    laws = []
    max_difference = 0.0
    success_indicator = np.array([float(m > 0) for m in M])
    for label, transition, body_law, body_q in [('iid_ideal_indices', T, ideal, qideal),
                                               ('iid_floor_words', W, floor, qfloor)]:
        matrix = np.array([[float(x) for x in row] for row in transition])
        initial = np.zeros(n)
        initial[identity] = 1
        distribution = initial.copy()
        for h in range(max(HORIZONS)+1):
            if h in HORIZONS:
                powered = initial @ np.linalg.matrix_power(matrix, h)
                diff = float(np.abs(distribution-powered).sum())
                max_difference = max(max_difference, diff)
                assert diff < ERROR and abs(float(distribution.sum())-1) < ERROR
                assert float(distribution.min()) >= 0
                Z = float(distribution @ success_indicator)
                assert Z >= 0.499, 'margin certifies true Z > .49 using the explicit L1 bound; frozen carriers only'
                successful = distribution*success_indicator/Z
                packet_law = defaultdict(float)
                ann_law = {}
                if known_packets:
                    for packet, os in origins.items():
                        for i in os:
                            if label == 'iid_ideal_indices':
                                conditional = F(1, M[i])
                            else:
                                conditional = math.prod(body_law[i][b][w]/body_q[i][b]
                                                        for b, w in enumerate(packet))
                            mass = float(successful[i])*float(conditional)
                            packet_law[packet] += mass
                            ann_law[(i, packet)] = mass
                    assert abs(sum(packet_law.values())-1) < ERROR
                    ann_target = {(i, p): 1/sum(M[j] for j in reachable)
                                  for p, os in origins.items() for i in os if i in reachable}
                key = f'{label}:{h}'
                finite[key] = {
                    'P_law': list(map(float, distribution)), 'success_conditioned_P_law': list(map(float, successful)),
                    'success_probability': Z, 'success_probability_error_bound': propagation_bound+cap_error,
                    'P_TV_reachable_uniform': tv(dict(enumerate(map(float, distribution))), {i: 1/len(reachable) for i in reachable}),
                    'P_TV_global_uniform': tv(dict(enumerate(map(float, distribution))), {i: 1/n for i in range(n)}),
                    'packet_TV_reachable_uniform': tv(dict(packet_law), {p: 1/len(reach_packets) for p in reach_packets}) if known_packets else None,
                    'packet_TV_global_uniform': tv(dict(packet_law), {p: 1/len(origins) for p in origins}) if known_packets else None,
                    'annotated_TV_reachable_uniform': tv(ann_law, ann_target) if known_packets else None,
                    'TV_error_bound': tv_bound}
                laws.append({'model': label, 'h': h, 'P_law': list(map(float, distribution)),
                             'successful_P_law': list(map(float, successful)),
                             'packet_law': [{'packet': p, 'mass': mass} for p, mass in sorted(packet_law.items())]})
            distribution = distribution @ matrix
    graph_receipt = {'states': states, 'components': comps, 'identity_index': identity,
                     'must': sorted(must), 'ordered_proposal_counts': ordered, 'denominator': c['N']**2,
                     'exact_ideal_transition': [[rational(q) for q in row] for row in T],
                     'exact_iid_floor_transition': [[rational(q) for q in row] for row in W],
                     'per_state_bodies': [{'P': P, 'bodies': [
                         {'legal_words': bodies[i][b], 'all_distinct_residual_orders': denom[i][b],
                          'ideal_q': rational(qideal[i][b]), 'floor_q': rational(qfloor[i][b]),
                          'floor_legal_masses': [{'word': w, 'mass': rational(v)} for w, v in sorted(floor[i][b].items())]}
                         for b in range(len(c['S']))]} for i, P in enumerate(states)],
                     'exact_C3_retry_success': retry_receipts,
                     'independent_checks': ['whole-body Cartesian feasible/count enumeration',
                                            'state-difference transition counts', 'direct annotated packet aggregation',
                                            'exact first-success recurrence at C=3']}
    summary = {'name': c['name'], 'N': c['N'], 'lengths': list(map(len, c['S'])),
               'feasible_P': n, 'components': list(map(len, comps)), 'identity_component': len(reachable),
               'positive_M_values': sorted(set(M)-{0}), 'M_by_P': M,
               'completion_count_vectors': [list(map(len, b)) for b in bodies],
               'zero_completion_P': [states[i] for i, m in enumerate(M) if not m],
               'annotated_count': annotated, 'distinct_packets': len(origins) if known_packets else None,
               'reachable_distinct_packets': len(reach_packets) if known_packets else None,
               'annotation_multiplicities': sorted(set(map(len, origins.values()))) if known_packets else None,
               'packet_enumeration': 'EXACT' if known_packets else 'UNKNOWN_PRODUCT_CAP', 'product_limit': limit,
               'stationary_ideal_infinite_cap_packet_TV_exact': rational(stationary_tv) if stationary_tv is not None else None,
               'max_floor_conditional_body_TV_exact': rational(max_floor_tv),
               'detailed_balance_uniform_P': True, 'horizons': finite,
               'error_budget': {'TV_allowance': ERROR, 'propagation_L1_bound': propagation_bound,
                                'packet_rounding_allowance': rounding_bound, 'positive_cap_failure_bound': cap_error,
                                'combined_TV_bound': tv_bound, 'u': u, 'minimum_positive_q_bound': '1/1024',
                                'normalization_lower_bound': 0.49, 'maximum_h': max(HORIZONS),
                                'formula': 'eps=expm1(h*(n+3)*u/(1-(n+3)*u)); TV <= 2*eps/.49+32*annotated*u/.49+4*B*exp(-C/1024)/.49'},
               'independent_propagation_max_L1_difference': max_difference,
               'finite_cap_formula': 'A_C(P)=product_i(1-(1-q_i(P))^C); exact zeros, positive factors rounded to 1 within stated bound',
               'success_conditioning': 'mu_h(P)*A_C(P)/Z; ideal annotation mass divides by M(P); distinct packets sum over compatible P',
               'scope': 'finite artificial carriers only, never N83 connectivity or mixing'}
    packet_receipt = {'stationary_exact': [{'packet': p, 'origins': os, 'mass': rational(stationary.get(p, F(0)))}
                                          for p, os in sorted(origins.items())], 'finite_horizon_laws': laws}
    return summary, graph_receipt, packet_receipt


def sensitivity(c):
    summary, g, packets = analyze(c)
    states = [tuple(p) for p in g['states']]
    bad, _ = graph(states, set(g['must']), c['N'], mutant=True)
    witness = next((i, j) for i in range(len(states)) for j in range(len(states)) if bad[i][j] != bad[j][i])
    i, j = witness
    total = summary['annotated_count']
    old, changed = {}, {}
    for row in packets['stationary_exact']:
        k = tuple(tuple(x) for x in row['packet'])
        old[k] = F(row['mass'])
        changed[k] = F(len(row['origins']), total)
    distance = tv(old, changed)
    assert distance == F(5, 9) and bad[i][j] == F(2, 9) and bad[j][i] == 0
    return {'asymmetric_proposal_detected': True,
            'witness': {'state_indices': [i, j], 'forward': rational(bad[i][j]), 'reverse': rational(bad[j][i])},
            'completion_weight_change_TV_exact': rational(distance), 'instrument_only': True}
