"""Independent complete-model, physical projection and semantic auxiliary checker."""
from physical_audit import replay


def assignment_check(model, variables, clauses):
    assert isinstance(model, list) and len(model) == variables
    assert all(type(v) is int and v != 0 and abs(v) <= variables for v in model)
    assert {abs(v) for v in model} == set(range(1, variables + 1))
    truth = set(model)
    assert all(any(v in truth for v in clause) for clause in clauses), 'CNF certificate fault'
    return {'valid': True, 'variables': variables, 'clauses': len(clauses)}


def semantic_auxiliary(packet, output):
    n = packet['n']; k = output['key']; aux = output['auxiliary']
    _, physical, _, _ = replay(packet, k)
    assert len(aux['maps']) == len(packet['reads'])
    for a, t in enumerate(k['actions']):
        assert len(aux['maps'][a]) == n
        for x in range(n):
            expected = [q for q in range(n) if t[q] == (x - 1) % n]
            assert aux['maps'][a][x] == expected
    rows = {}
    for row in aux['trajectories']:
        assert set(row) == {'body', 'face', 'tick', 'sites'}
        ident = (row['body'], row['face'], row['tick'])
        assert ident not in rows; rows[ident] = row['sites']
    expected = {}
    for b, cs in enumerate(packet['cipher']):
        for c in set(cs):
            last = max(i for i, v in enumerate(cs) if v == c)
            for tick in range(1, last + 1):
                expected[b, c, tick] = [physical[b][tick][c]]
    assert rows == expected
    selectors = []; hits = []
    if output['arm'] == 'variant':
        for t in k['actions']:
            changed = [q for q in range(n) if q != t[q]]
            u = min(changed) if changed else n
            selectors.append([[u], [t[u]], [t[t[u]]]] if changed else [[n], [n], [n]])
        for b, c, tick in sorted(expected):
            a = packet['words'][b][tick - 1]
            x = physical[b][tick - 1][c]
            bits = [role for role in range(3) if selectors[a][role][0] < n and
                    (selectors[a][role][0] + 1) % n == x]
            hits.append({'body': b, 'face': c, 'tick': tick, 'true_roles': bits})
    assert aux['selectors'] == selectors and aux['hits'] == hits
    return {'valid': True, 'map_rows': n * len(k['actions']),
            'trajectory_rows': len(rows), 'selector_rows': len(selectors) * 3,
            'hit_variables': len(hits) * 3}


def complete_check(packet, output, built):
    checked = assignment_check(output['full_model'], built['pool'].top, built['clauses'])
    yes = {v for v in output['full_model'] if v > 0}
    n = packet['n']; pool = built['pool']
    # Derive all semantic positive literals independently of the encoder extractor.
    positions = []
    for c in range(n):
        xs = [x for x in range(n) if built['initial'][c][x] in yes]
        assert len(xs) == 1; positions.append(xs[0])
    deck = [positions.index(x) for x in range(n)]
    actions = []
    for a, legal in enumerate(built['ls']):
        chosen = [j for j in range(len(legal)) if pool.id(('a', a, j)) in yes]
        assert len(chosen) == 1; actions.append(legal[chosen[0]])
    assert output['key'] == {'deck': deck, 'actions': actions}
    maps = [[[] for _ in range(n)] for _ in actions]; trajectories = {}; selectors = []; hits = {}
    if output['arm'] == 'variant':
        selectors = [[[] for _ in range(3)] for _ in actions]
    for literal in range(1, pool.top + 1):
        name = pool.obj(literal)
        if not isinstance(name, tuple):
            continue
        tag = name[0]
        if tag == 'm' and literal in yes:
            maps[name[1]][name[2]].append(name[3])
        elif tag == 's' and literal in yes:
            selectors[name[1]][name[2]].append(name[3])
        elif tag in ('p', 'h'):
            dest = trajectories if tag == 'p' else hits
            ident = name[1:4]; dest.setdefault(ident, [])
            if literal in yes:
                dest[ident].append(name[4])
    canonical = {'maps': maps, 'selectors': selectors,
                 'trajectories': [{'body': b, 'face': c, 'tick': t, 'sites': sorted(xs)}
                                  for (b, c, t), xs in sorted(trajectories.items())],
                 'hits': [{'body': b, 'face': c, 'tick': t, 'true_roles': sorted(xs)}
                          for (b, c, t), xs in sorted(hits.items())]}
    assert canonical == output['auxiliary'], 'model/extraction disagreement'
    semantic_auxiliary(packet, output)
    return checked
