"""Independent S3-presentation reconstruction; no historical code imports."""
from itertools import permutations, product

G = [(i, j) for i in range(3) for j in range(2)]
MUL = [[G.index(((i + (-1 if j else 1) * k) % 3, j ^ l))
        for k, l in G] for i, j in G]
INV = [next(q for q in range(6) if MUL[p][q] == MUL[q][p] == 0)
       for p in range(6)]


def compose(p, q):
    return tuple(p[q[x]] for x in range(len(p)))


def power(p, k):
    q = tuple(range(len(p)))
    for _ in range(k):
        q = compose(q, p)
    return q


def actions(n):
    """All faithful presentation homomorphisms, up to output conjugation."""
    ps = list(permutations(range(n)))
    ident = tuple(range(n))
    seen = set()
    reps = []
    labelled = 0
    for r in ps:
        if power(r, 3) != ident:
            continue
        for s in ps:
            if power(s, 2) != ident or compose(compose(s, r), s) != power(r, 2):
                continue
            table = tuple(compose(power(r, i), power(s, j)) for i, j in G)
            if len(set(table)) != 6:
                continue
            labelled += 1
            if (r, s) in seen:
                continue
            orbit = set()
            for p in ps:
                pi = tuple(p.index(x) for x in range(n))
                orbit.add((compose(compose(p, r), pi), compose(compose(p, s), pi)))
            seen |= orbit
            cr, cs = min(orbit)
            ct = [list(compose(power(cr, i), power(cs, j))) for i, j in G]
            assert all(compose(ct[a], ct[b]) == tuple(ct[MUL[a][b]])
                       for a in range(6) for b in range(6))
            reps.append({'r': list(cr), 's': list(cs), 'table': ct,
                         'output_conjugacy_multiplicity': len(orbit),
                         'output_centralizer_size': len(ps) // len(orbit)})
    return sorted(reps, key=lambda x: (x['r'], x['s'])), labelled


def closure(steps):
    have = {0}
    todo = [0]
    while todo:
        g = todo.pop()
        for h in steps:
            q = MUL[g][h]
            if q not in have:
                have.add(q)
                todo.append(q)
    return have


def tables(spec):
    action, readers, updates = spec['action_table'], spec['readers'], spec['updates']
    return {'outputs': [[action[g][r] for r in readers] for g in range(6)],
            'transitions': [[MUL[g][h] for h in updates] for g in range(6)],
            'output_action': action,
            'state_action': [[MUL[a][g] for g in range(6)] for a in range(6)],
            'labels': spec['labels'], 'inputs': spec['inputs']}


def reconstruct():
    cells, legal, action_receipts = [], [], []
    for n in range(1, 6):
        reps, labelled = actions(n)
        action_receipts.append({'labels': n, 'faithful_labelled_actions': labelled,
                                'representatives': reps})
        for ai, rep in enumerate(reps):
            act = rep['table']
            for m in range(1, 4):
                counts = dict.fromkeys(['visited', 'reachable', 'covered', 'legal', 'collision'], 0)
                cid = f'Y{n}_A{ai}_X{m}'
                for readers in permutations(range(n), m):
                    cover = {act[g][r] for g in range(6) for r in readers} == set(range(n))
                    for updates in product(range(6), repeat=m):
                        counts['visited'] += 1
                        if len(closure(updates)) != 6:
                            continue
                        counts['reachable'] += 1
                        if not cover:
                            continue
                        counts['covered'] += 1
                        if any(readers[x] in {act[updates[x]][r] for r in readers}
                               for x in range(m)):
                            continue
                        counts['legal'] += 1
                        counts['collision'] += len(set(updates)) < m
                        legal.append({'cell': cid, 'labels': n, 'action': ai, 'inputs': m,
                                      'readers': list(readers), 'updates': list(updates),
                                      'action_table': act})
                cells.append({'cell': cid, **counts,
                              'output_conjugacy_multiplicity': rep['output_conjugacy_multiplicity']})
    for i, spec in enumerate(legal):
        spec['id'] = i
    return {'normal_forms': G, 'multiplication': MUL, 'inverses': INV,
            'actions': action_receipts, 'cells': cells, 'legal_count': len(legal)}, legal
