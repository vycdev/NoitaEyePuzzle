"""Separate semantic consumer. No constructor, encoder, inverse or decision imports.

The caller passes an object only AFTER the whole Markdown has been parsed.
Closed-form prefix sums check every intended wire/state, and a partial consumer
checks every supplied wire before comparisons. Shared schema and one author.
"""
import math


def consume(obj, charge):
    meta = obj['metadata']
    scope, naming = meta['scope'], meta['naming']
    errors = {k: 0 for k in ('domain', 'capacity', 'cost', 'state', 'wire', 'inverse', 'checks', 'copy', 'decision')}
    examples = []

    def compare(kind, actual, expected, ident):
        if actual != expected:
            errors[kind] += 1
            if len(examples) < 12:
                examples.append([kind, ident])

    def rule(n, f, a, p, native=False):
        base = [q for q in range(n) if q not in f]
        transform = lambda q: n-1-q if naming == 'reverse' else q
        order = list(map(transform, base))
        m = len(base)
        status = 'NO_RESET' if not base else 'FEASIBLE' if a < m else 'IMPOSSIBLE'
        ident = '{}:{}:{}:{}'.format(n, sum(2**q for q in f), a, p)
        charge(labels=3*n, incidences=n)
        return dict(id=ident, N=n, F=sorted(map(transform, f)), order=order, A=a,
                    p=transform(p) if p is not None else None, M=m, status=status,
                    native=native, available=max(0, m-1), nonempty=(status == 'FEASIBLE'),
                    epsilon='UNIQUE_EMPTY' if m else 'NO_CONFIGURED_RESET',
                    branch_certificate=[a, max(0, m-1)], zero_available=(m <= 1))

    specs = []
    if scope == 'full':
        for n in (3, 4, 5):
            for mask in range(2**n):
                f = [j for j in range(n) if mask & (2**j)]
                for a in range(1, n):
                    for p in [j for j in range(n) if j not in f] or [None]:
                        specs.append(rule(n, f, a, p))
        for a in (27, 30):
            for count in (0, 82-a, 83-a):
                specs.append(rule(83, list(range(count)), a, count, True))
    elif scope == 'micro':
        for n, f, a, p in [(3, [0], 1, 1), (3, [], 2, 0), (3, [0], 2, 1),
                            (3, [0, 1, 2], 1, None), (3, [0, 1], 1, 2)]:
            specs.append(rule(n, f, a, p))
    else:
        assert scope == 'empty'
    specs.sort(key=lambda r: r['id']) if scope == 'full' else None
    intended = {r['id']: r for r in specs}
    capacity = {r['id']: r for r in obj['capacity']}
    compare('domain', sorted(r['id'] for r in obj['capacity']), sorted(intended), 'capacity_ids')
    compare('domain', sorted(r['id'] for r in obj['cost']), sorted(intended), 'cost_ids')
    costmap = {r['id']: r for r in obj['cost']}
    for ident, c in intended.items():
        compare('capacity', capacity.get(ident), c, ident)
        m, n = c['M'], c['N']
        cost = dict(id=ident, public_mask_selection=1,
                    hypothetical_secret_masks=math.comb(n, n-m),
                    hypothetical_linear_orders=math.factorial(m),
                    hypothetical_global_names=math.factorial(n),
                    hypothetical_source_names=math.factorial(c['A']),
                    reset_choices=m, state_coordinates=m,
                    state_storage_bits=math.ceil(math.log2(m)) if m else 0,
                    fixed_order='SUPPLIED_PUBLIC_TRANSPORTED', reset='SUPPLIED_PUBLIC',
                    framing='EXTERNAL_BODY_LENGTH_AND_RESET', output_per_input=1,
                    schedule='FIXED_WHOLE_BODY', secret_schedule_free=False,
                    universal_full_N_coverage=False, unknown_error_correction=False)
        compare('cost', costmap.get(ident), cost, ident)
        charge(labels=m+n, parser_consumer=2)

    # Recursive source enumeration, separate from product and radix constructors.
    def source_tree(a, length, prefix=()):
        if not length:
            yield list(prefix)
        else:
            for letter in range(a):
                yield from source_tree(a, length-1, prefix+(letter,))

    domain = []
    for c in specs:
        if c['status'] != 'FEASIBLE':
            continue
        maxlen = 2 if c['native'] or scope == 'micro' else 3
        for length in range(maxlen+1):
            for source in source_tree(c['A'], length):
                if meta['capped'] and len(domain) >= meta['trace_cap']:
                    continue
                ident = c['id'] + '/' + (','.join(map(str, source)) if source else 'epsilon')
                domain.append((ident, c, source))
    ids = sorted(row[0] for row in domain)
    for section in ('state', 'wire', 'inverse'):
        compare('domain', [r['id'] for r in obj[section]], ids, section+'_ids')
    states = {r['id']: r for r in obj['state']}
    wires = {r['id']: r for r in obj['wire']}
    inverses = {r['id']: r for r in obj['inverse']}
    law_mismatches = unchanged = forbidden_traces = double_traces = 0
    expected_mask = expected_skip = semantic_bad = 0
    partial_rejects = exact_inverses = 0
    nominal_labels = 0
    rank_tables = {}
    for ident, c, source in domain:
        order, m, a = c['order'], c['M'], c['A']
        if c['id'] not in rank_tables:
            rank_tables[c['id']] = {q: j for j, q in enumerate(order)}
            charge(labels=3*m, incidences=m)
        rank = rank_tables[c['id']]
        start = rank[c['p']]
        # Intended state from the closed-form cumulative source increments.
        coordinates, total = [start], start
        for letter in source:
            total += letter+1
            coordinates.append(total % m)
        wanted = [order[j] for j in coordinates[1:]]
        expected_mask += bool(c['F'] and order[0] in wanted)
        expected_skip += bool(source)
        nominal_labels += len(source)
        charge(labels=5*len(source), transitions=len(source), parser_consumer=3)
        if ident not in states or ident not in wires or ident not in inverses:
            continue  # all later domain rows are still consumed
        compare('state', states[ident], dict(id=ident, config=c['id'], source=source, coordinates=coordinates), ident)
        wr, inv = wires[ident], inverses[ident]
        body = wr['body']
        changed = body != wanted
        law_mismatches += changed
        unchanged += not changed
        compare('wire', body, wanted, ident)
        old, decoded, flags = start, [], []
        for y in body:
            # Independent partial inverse by clockwise displacement.
            if y in rank:
                displacement = rank[y]-old
                if displacement <= 0:
                    displacement += m
                letter = displacement-1 if displacement <= a else None
                old = rank[y]
            else:
                letter = None
            decoded.append(letter)
            flags.append(letter is not None)
        accepted = all(flags)
        replay = None
        if accepted:
            replay, cursor = [], start
            for letter in decoded:
                cursor += letter+1
                replay.append(order[cursor % m])
        expected_inverse = dict(id=ident, source=decoded, step_valid=flags,
                                accepted=accepted, reencryption=replay)
        compare('inverse', inv, expected_inverse, ident)
        allowed = [y in rank for y in body]
        previous, distinct = c['p'], []
        for y in body:
            distinct.append(y != previous)
            previous = y
        checks = dict(allowed=allowed, different=distinct, forbidden_count=allowed.count(False),
                      double_count=distinct.count(False), source_exact=decoded == source,
                      reencrypt_exact=replay == body, no_change=True, empty=not source)
        compare('checks', wr['checks'], checks, ident)
        forbidden_traces += not all(allowed)
        double_traces += not all(distinct)
        partial_rejects += not accepted
        exact_inverses += decoded == source
        semantic_bad += checks['forbidden_count']+checks['double_count']+int(not checks['source_exact'])+int(not checks['reencrypt_exact'])
        charge(labels=12*len(body), transitions=2*len(body))

    # Independent copy formulas, partitions from pair equivalence rather than
    # the primary first-occurrence partition helper.
    def part(xs):
        groups, labels = {}, []
        for pos, value in enumerate(xs):
            earliest = next((j for j in range(pos+1) if xs[j] == value), pos)
            if earliest not in groups:
                groups[earliest] = len(groups)
            labels.append(groups[earliest])
        return labels

    expected_copy = []
    if scope != 'empty' and not meta['capped']:
        for n, f, a in [(3, [], 2), (4, [1], 2), (5, [0], 3),
                         (83, list(range(55)), 27), (83, list(range(52)), 30)]:
            order = [x for x in range(n) if x not in f]
            if naming == 'reverse':
                order = [n-1-x for x in order]
                f = sorted(n-1-x for x in f)
            m = len(order)
            for bi, b in enumerate(([], [0], [0, 0, 0], [0, 1, 0, 1], list(range(min(a, 3))), [1, 0, 1, 1])):
                for ei, (i, k) in enumerate(((0, 0), (0, m-1), (m-1, 1))):
                    sums, running = [], 0
                    for letter in b:
                        running += letter+1
                        sums.append(running)
                    x, y = ([order[(s+i) % m] for s in sums], [order[(s+k) % m] for s in sums])
                    ext = x+[order[(running+i+1) % m]]
                    tau = list(range(n))
                    for index in range(m):
                        tau[order[index]] = order[(index+k-i) % m]
                    pairs = [[u, v, x[u] == x[v], y[u] == y[v]] for u in range(len(b)) for v in range(u+1, len(b))]
                    expected_copy.append(dict(id=f'copy:{n}:{bi}:{ei}', N=n, F=f, order=order, A=a,
                                              source=b, entering=[i, k % m], left=x, right=y, extension=ext,
                                              permutation=tau, pairs=pairs, partitions=[part(x), part(y)],
                                              covariance=True, partition_equal=True, opening_equal=True))
                    charge(labels=4*n+18*len(b), incidences=n, pairs=len(pairs), parser_consumer=1)
                    if scope == 'micro' and len(expected_copy) == 6:
                        break
                if scope == 'micro' and len(expected_copy) == 6:
                    break
            if scope == 'micro' and len(expected_copy) == 6:
                break
    expected_copy.sort(key=lambda r: r['id'])
    compare('domain', [r['id'] for r in obj['copy']], [r['id'] for r in expected_copy], 'copy_ids')
    copy_map = {r['id']: r for r in obj['copy']}
    for wanted in expected_copy:
        compare('copy', copy_map.get(wanted['id']), wanted, wanted['id'])
    # Recompute observer decision from the supplied fields too: a changed report
    # must not borrow the constructor's original headline or summary.
    supplied_bad = 0
    for r in obj['wire']:
        o = r['checks']
        supplied_bad += o['forbidden_count']+o['double_count']+int(not o['source_exact'])+int(not o['reencrypt_exact'])
    for r in obj['copy']:
        supplied_bad += int(not r['covariance'])+int(not r['partition_equal'])+int(not r['opening_equal'])
    verdict = ('INCOMPLETE' if meta['capped'] else 'EMPTY' if scope == 'empty' else
               'REJECTED_PHYSICAL' if supplied_bad else 'SHARP_FIXED_MASK_CAPACITY' if scope == 'full' else 'CHECKED_MICRO')
    dcounts = dict(configurations=len(obj['capacity']), traces=len(obj['wire']),
                   epsilon=sum(r['checks']['empty'] for r in obj['wire']),
                   impossible=sum(r['status'] == 'IMPOSSIBLE' for r in obj['capacity']),
                   no_reset=sum(r['status'] == 'NO_RESET' for r in obj['capacity']),
                   copies=len(obj['copy']), semantic_failures=supplied_bad)
    expected_decision = dict(verdict=verdict, counts=dcounts, proof='PROOF.md', fixed_mask_only=True,
                             family_credit=False, recovery_credit=False)
    compare('decision', obj['decision'], expected_decision, 'full_decision')
    nonphysical = sum(errors[k] for k in ('domain', 'capacity', 'cost', 'inverse', 'checks', 'decision'))
    return dict(accepted=sum(errors.values()) == 0 and supplied_bad == 0,
                semantic_complete=True, counts=dcounts, errors=errors, examples=examples,
                nonphysical_errors=nonphysical, law_mismatches=law_mismatches, unchanged=unchanged,
                expected_effects=dict(mask=expected_mask, skip=expected_skip),
                forbidden_traces=forbidden_traces, double_traces=double_traces,
                partial_inverse_rejects=partial_rejects, exact_inverses=exact_inverses,
                checked_nominal_labels=nominal_labels)
