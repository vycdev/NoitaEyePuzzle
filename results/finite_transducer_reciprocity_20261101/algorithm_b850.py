"""Inverse-transducer equivalence/refinement B, no import of A."""


def decide(model, meter):
    n = model['Q']; k = model['A']; d = model['delta']; p = model['pi']
    inv = [[row.index(a) for a in range(k)] for row in p]
    # D(q,r): minimal separating transformed-word length for T_q versus I_r.
    dist = {}
    for q in range(n):
        for r in range(n):
            for a in range(k):
                meter.add('visits'); meter.add('labels', 2)
                if p[q][a] != inv[r][a]:
                    dist[q, r] = 1
    while True:
        previous = dist.copy()
        meter.add('visits', 2*n*n)  # partition copy and complete equality test
        for q in range(n):
            for r in range(n):
                for a in range(k):
                    meter.add('visits'); meter.add('transitions', 2); meter.add('labels', 4)
                    nxt = (d[q][a], d[r][inv[r][a]])
                    if nxt in previous:
                        dist[q, r] = min(dist.get((q, r), n*n+1), previous[nxt]+1)
        if previous == dist:
            break
    q = r = model['reset']; source = None
    if (q, r) in dist:
        source = []; left = dist[q, r]
        while left:
            # Recover source lexicographic order, not transformed-word order.
            for a in sorted(range(k), key=lambda b: inv[r][b]):
                meter.add('visits'); meter.add('labels', 2)
                x = inv[r][a]; nxt = (d[q][a], d[r][x])
                if (left == 1 and p[q][a] != x) or (left > 1 and dist.get(nxt) == left-1):
                    source.append(x); q, r = nxt; left -= 1
                    break
            else:
                raise AssertionError('refinement separator')
    # Independent canonical composition certificate, AFTER equivalence verdict.
    start = (model['reset'], model['reset'])
    history = {start: []}; frontier = [start]; cursor = 0; certificate = []
    while cursor < len(frontier):
        u, v = frontier[cursor]; cursor += 1
        for letter in range(k):
            middle = p[u][letter]; final = p[v][middle]
            dest = (d[u][letter], d[v][middle])
            certificate.append([u, v, letter, middle, final, *dest])
            meter.add('visits'); meter.add('transitions', 2); meter.add('labels', 6)
            if dest not in history:
                history[dest] = history[u, v] + [letter]
                frontier.append(dest)
    return dict(verdict='YES' if source is None else 'NO', witness=source,
                pairs=[list(s) for s in sorted(history)], edges=sorted(certificate),
                parents=[[u, v, history[u, v]] for u, v in sorted(history)],
                unreachable=[[u, v] for u in range(n) for v in range(n) if (u, v) not in history])


def run_letters(table, source, meter, forced=None):
    meter.path(len(source))
    state = table['reset']; coordinates = [0]; states = [state]; target = []
    for pos in range(len(source)):
        letter = source[pos]
        target += [table['pi'][state][letter]]
        coordinates += [(coordinates[-1] + target[-1] + 1) % table['N']]
        update = letter if forced is None else forced[pos]
        state = table['delta'][state][update]
        states += [state]
    return {'src': list(source), 'out': target, 'states': states, 'coords': coordinates}


def recover(table, physical, meter, wrong):
    length = len(physical)-1; meter.path(length)
    inverse_tables = [{value: a for a, value in enumerate(row)} for row in table['pi']]
    state = table['reset']; states = [state]; encoded = []; decoded = []
    for i in range(length):
        b = (physical[i+1] - physical[i] - 1) % table['N']
        a = inverse_tables[state][b]
        encoded += [b]; decoded += [a]
        state = table['delta'][state][b if wrong else a]
        states += [state]
    return {'src': encoded, 'out': decoded, 'states': states, 'coords': physical.copy()}


def trace(table, source, meter, mutation):
    first = run_letters(table, source, meter)
    second = run_letters(table, first['out'], meter, source if mutation == 'second' else None)
    back = recover(table, first['coords'], meter, mutation == 'inverse')
    replay = run_letters(table, back['out'], meter)
    return {'model': table['id'], 'word': list(source), 'first': first, 'second': second,
            'inverse': back, 'replay': replay, 'reciprocal': second['out'] == list(source),
            'invertible': back['out'] == list(source), 'replay_ok': replay['coords'] == first['coords']}
