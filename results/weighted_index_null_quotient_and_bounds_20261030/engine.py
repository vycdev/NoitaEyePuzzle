"""Exact comparison, semantic certificate consumer, and deterministic numerical prose."""
import hashlib
import json
from collections import defaultdict, Counter
from fractions import Fraction as F
from math import prod
import model
import oracle
import bounds


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'))


def digest(x):
    return hashlib.sha256(canonical(x).encode()).hexdigest()


def require(test, message):
    if not test:
        raise ValueError(message)


def components(K):
    unseen = set(range(len(K)))
    out = []
    while unseen:
        stack = [min(unseen)]
        group = set(stack)
        while stack:
            for j, weight in K[stack.pop()].items():
                if weight and j not in group:
                    group.add(j)
                    stack.append(j)
        unseen -= group
        out.append(sorted(group))
    return out


def advance(v, K):
    out = [0]*len(v)
    for mass, row in zip(v, K):
        if mass:
            for j, weight in row.items():
                out[j] += mass*weight
    return out


def probability(v, denominator):
    return [F(x, denominator) for x in v]


def tv(a, b):
    keys = a.keys() | b.keys()
    return sum((abs(a.get(k, F(0))-b.get(k, F(0))) for k in keys), F(0))/2


def vector_tv(a, b):
    return sum((abs(x-y) for x, y in zip(a, b)), F(0))/2


def atomlaw(law):
    return [[None if k is None else [list(w) for w in k], str(v)]
            for k, v in sorted(law.items(), key=lambda z: repr(z[0])) if v]


def qaggregate(v, keys):
    out = defaultdict(F)
    for mass, key in zip(v, keys):
        out[key] += mass
    return dict(out)


def mixture(qmass, fills):
    out = defaultdict(F)
    for q, mass in qmass.items():
        if mass:
            for packet, prob in fills[q].items():
                out[packet] += mass*prob
    return dict(out)


def condition(law):
    z = 1-law.get(None, F(0))
    return ({k: v/z for k, v in law.items() if k is not None} if z else None), z


def build(c):
    n = c['N']
    G = model.graph(c)
    states, K, D = oracle.full(c)
    uniform_states, L, E = oracle.full(c, ideal=True)
    require(states == uniform_states, 'full membership depends on proposal law')
    require(D == G['denominator'], 'word denominator')
    require(len(states) > 0, 'empty feasible support')
    a, m = model.weights(c)
    raw = Counter(oracle.indices(c))
    require(a == [raw[i] for i in range(n)], 'weight labels disagree with literal word bins')
    for i, row in enumerate(K):
        require(sum(row.values()) == D, 'full transition mass')
        for j, weight in row.items():
            require(K[j].get(i, 0) == weight, 'full detailed balance')
    for i, row in enumerate(G['K']):
        require(sum(row.values()) == D, 'augmented transition mass')
        require(all(v >= 0 for v in row.values()), 'negative augmented mass')
        for j, weight in row.items():
            require(G['K'][j].get(i, 0) == weight, 'quotient detailed balance')
    gi = {key: j for j, key in enumerate(G['states'])}
    images = [model.push(p, G['U'], G['domain_colors']) for p in states]
    fibers = [[i for i, key in enumerate(images) if key == z] for z in G['states']]
    require(all(len(f) == G['lift'] for f in fibers), 'orbit lift count')
    require(sum(map(len, fibers)) == len(states), 'state coverage')
    # Independent reconstruction of q, inverse-image classes and bases for EVERY lift.
    for i, p in enumerate(states):
        key = images[i]
        q, colors = key
        for z in range(n):
            inverse = p.index(z)
            expected = -1 if inverse in G['U'] else sorted(set(a)).index(a[inverse])
            require(colors[z] == expected, 'inverse-location weight class')
        require(model.bases(c, q) == oracle.base(c, p), 'original-H base mismatch')
        row = defaultdict(int)
        for j, weight in K[i].items():
            row[gi[images[j]]] += weight
        require(dict(row) == G['K'][gi[key]], 'row-by-row strong lumpability')
    fc, qc = components(K), components(G['K'])
    for comp in fc:
        totals = Counter(gi[images[i]] for i in comp)
        qcomp = next(v for v in qc if next(iter(totals)) in v)
        require(set(totals) == set(qcomp), 'component image')
        require(len(set(totals.values())) == 1, 'component stationary pushforward')
        for j in comp:
            require(sum(K[i].get(j, 0) for i in comp) == D, 'component stationary mass')
    origin = states.index(tuple(range(n)))
    qorigin = gi[model.push(tuple(range(n)), G['U'], G['domain_colors'])]
    # Deliberately unaugmented q obstruction, retaining an exact witness if present.
    byq = defaultdict(list)
    for i, key in enumerate(images):
        byq[key[0]].append(i)
    qkeys = sorted(byq)
    qi = {q: i for i, q in enumerate(qkeys)}
    unaug = None
    for q, fiber in byq.items():
        previous = None
        for i in fiber:
            r = [0]*len(qkeys)
            for j, mass in K[i].items():
                r[qi[images[j][0]]] += mass
            if previous is not None and previous[1] != r:
                dest = next(j for j in range(len(r)) if previous[1][j] != r[j])
                unaug = dict(q=list(q), P=list(states[previous[0]]), P_prime=list(states[i]),
                             destination=list(qkeys[dest]), probabilities=[str(F(previous[1][dest], D)), str(F(r[dest], D))])
                break
            previous = i, r
        if unaug:
            break
    weighted_fills, ideal_fills = {}, {}
    completion_rows = []
    for q in qkeys:
        p = states[byq[q][0]]
        row = oracle.base(c, p)
        counts = [len(oracle.body_attempt(c, s, b)[1]) for s, b in zip(c['S'], row)]
        completion_rows.append(dict(q=list(q), legal_body_counts=counts, product=prod(counts)))
        for cap in c['fill_caps']:
            weighted = model.packets(c, q, cap)
            reference = oracle.packet(c, p, cap)
            ideal = model.packets(c, q, cap, ideal=True)
            refideal = oracle.packet(c, p, cap, ideal=True)
            # Remove zero atoms for equality without losing the failure symbol.
            clean = lambda x: {k: v for k, v in x.items() if v}
            require(clean(weighted) == clean(reference), 'weighted fill law')
            require(clean(ideal) == clean(refideal), 'ideal fill law')
            require(sum(reference.values()) == 1, 'cap output normalization')
            weighted_fills[q, cap] = reference
            ideal_fills[q, cap] = refideal
    free = [sum(v is None for v in row) for row in oracle.base(c, tuple(range(n)))]
    horizon_rows, laws = [], []
    v, g, u = [0]*len(states), [0]*len(G['states']), [0]*len(states)
    v[origin], g[qorigin], u[origin] = 1, 1, 1
    for h in range(max(c['finite_horizons'])+1):
        if h in c['finite_horizons']:
            mu, nu, ideal = probability(v, D**h), probability(g, D**h), probability(u, E**h)
            agg = [sum((mu[i] for i in f), F(0)) for f in fibers]
            require(agg == nu, 'exact full/augmented horizon disagreement')
            require(sum(mu) == sum(nu) == sum(ideal) == 1, 'horizon normalization')
            actual = vector_tv(mu, ideal)
            if c['law'] == 'floor':
                bound = bounds.path_bound(n, m, h)
            else:
                e = sum((abs(F(x*y, m*m)-F(1, n*n)) for x in a for y in a), F(0))/2
                bound = min(F(1), h*e)
            require(actual <= bound, 'proposal TV bound')
            fqm = qaggregate(mu, [key[0] for key in images])
            qqm = qaggregate(nu, [key[0] for key in G['states']])
            iqm = qaggregate(ideal, [key[0] for key in images])
            require(fqm == qqm, 'q aggregation')
            packets = []
            for cap in c['fill_caps']:
                wf = {q: weighted_fills[q, cap] for q in qkeys}
                uf = {q: ideal_fills[q, cap] for q in qkeys}
                fullpacket, quotientpacket = mixture(fqm, wf), mixture(qqm, wf)
                idealpacket = mixture(iqm, uf)
                require(fullpacket == quotientpacket, 'distinct completed-packet pushforward')
                require(sum(fullpacket.values()) == sum(idealpacket.values()) == 1, 'packet normalization')
                packet_tv = tv(fullpacket, idealpacket)
                alg_bound = bounds.fill_bound(c, h, cap, free)
                require(packet_tv <= alg_bound, 'all indexed calls TV bound')
                cp, z = condition(fullpacket)
                ip, iz = condition(idealpacket)
                lower = bounds.identity_success_lower(c, h, free)
                require(z >= lower and iz >= lower, 'explicit identity-path success lower bound')
                cb = bounds.conditional_bound(alg_bound, z, iz)
                ctv = tv(cp, ip) if cp is not None and ip is not None else None
                require(ctv is None or ctv <= cb, 'conditional bound')
                packets.append(dict(C=cap, weighted_success=str(z), ideal_success=str(iz), explicit_common_success_lower=str(lower),
                                    distinct_positive_packets=sum(k is not None and p > 0 for k, p in fullpacket.items()),
                                    actual_unconditioned_TV=str(packet_tv), all_calls_TV_upper=str(alg_bound),
                                    actual_conditioned_TV=None if ctv is None else str(ctv),
                                    conditioned_TV_upper=None if cb is None else str(cb),
                                    weighted_law_sha256=digest(atomlaw(fullpacket)), ideal_law_sha256=digest(atomlaw(idealpacket))))
                laws.append(dict(h=h, C=cap, weighted_packets=atomlaw(fullpacket), ideal_packets=atomlaw(idealpacket)))
            horizon_rows.append(dict(h=h, exact_full_augmented_TV='0', actual_proposal_TV=str(actual),
                                     proposal_TV_upper=str(bound), packet_comparisons=packets))
            laws.append(dict(h=h, full=[str(x) for x in mu], augmented=[str(x) for x in nu], ideal_full=[str(x) for x in ideal]))
        if h < max(c['finite_horizons']):
            v, g, u = advance(v, K), advance(g, G['K']), advance(u, L)
    positive_lift = prod(__import__('math').factorial(v) for w, v in zip(G['classes'], G['capacities']) if w)
    zero_lift = G['lift']//positive_lift
    require(len(fc) == len(qc)*zero_lift, 'zero-class component multiplicity')
    require(sorted(map(len, fc)) == sorted(len(comp)*positive_lift for comp in qc for _ in range(zero_lift)), 'component sizes')
    summary = dict(name=c['name'], N=n, law=c['law'], word_counts=a, word_modulus=m, U=G['U'], must=G['must'],
                   weight_classes=G['classes'], class_capacities=G['capacities'], feasible_P=len(states),
                   augmented_states=len(G['states']), old_q_states=len(qkeys), lifts=G['lift'],
                   reduction=str(F(len(states), len(G['states']))), full_component_sizes=sorted(map(len, fc)),
                   augmented_component_sizes=sorted(map(len, qc)), positive_lift=positive_lift, zero_class_component_factor=zero_lift,
                   stationary='uniform full P in each component; augmented pushforward uniform here because constant orbit sizes',
                   lumpability_rows=len(states), ordered_index_settings=len(states)*n*n,
                   free_positions=free, completion_rows=completion_rows,
                   zero_completion_q=sum(z['product'] == 0 for z in completion_rows),
                   completion_products=sorted(set(z['product'] for z in completion_rows)),
                   unaugmented_obstruction=unaug, horizons=horizon_rows)
    return dict(schema='weighted-null534/v1', spec=c, weight_labels=dict(counts=a, domain_colors=G['domain_colors']),
                state_membership=[list(p) for p in states], augmented_membership=[[list(q), list(colors)] for q, colors in G['states']],
                lift_counts=[len(f) for f in fibers], full_kernel=[sorted(row.items()) for row in K],
                augmented_kernel=[sorted(row.items()) for row in G['K']], denominator=D,
                horizon_list=c['finite_horizons'], rational_laws=laws, summary=summary)


def envelope(payload):
    return dict(payload=payload, sha256=digest(payload))


def consume(serialized, expected_spec):
    require(serialized['sha256'] == digest(serialized['payload']), 'certificate hash')
    p = serialized['payload']
    require(p['spec'] == expected_spec, 'frozen specification')
    # Reconstruct all rational laws and membership from the specification; saved
    # full states, kernels, colors, horizons and report are never reconstruction inputs.
    expected = json.loads(canonical(build(expected_spec)))
    for key in expected:
        require(p[key] == expected[key], 'semantic certificate mismatch: '+key)
    return expected['summary']


def report(summaries, production):
    total = sum(s['feasible_P'] for s in summaries)
    qs = sum(s['augmented_states'] for s in summaries)
    lines = ['# Exact weighted-index finite census', '',
             f'{len(summaries)} frozen cases: {total} feasible full states, {qs} augmented states; every lift checked.',
             'All kernel and horizon comparisons are exact rational equalities, with maximum discrepancy 0.', '',
             '| Case | Full P | Augmented | Lifts | Full components | Completion products |',
             '|---|---:|---:|---:|---:|---|']
    for s in summaries:
        lines.append(f"| {s['name']} | {s['feasible_P']} | {s['augmented_states']} | {s['lifts']} | {len(s['full_component_sizes'])} | {','.join(map(str,s['completion_products']))} |")
    lines += ['', '## Fixed production-size arithmetic only', '',
              f"N=83, M=2^32: remainder {production['r']}; one-index TV {production['one_index_TV']}; ordered-pair TV {production['ordered_pair_TV']}."]
    for r in production['horizons']:
        lines.append(f"At h={r['h']}, pre-fill endpoint/path TV <= {r['rational_upper']} <= {r['decimal_upper']}.")
    lines += ['', 'No production packet was read. The proposal-only bound does not include actual weighted fills.',
              'The symbolic worst-case production success lower gives only conditional TV <= 1; no informative conditional estimate or fixed-PRNG probability is claimed.',
              'No readable text was sought or appeared; all carriers use artificial integer labels.', '']
    return '\n'.join(lines)
