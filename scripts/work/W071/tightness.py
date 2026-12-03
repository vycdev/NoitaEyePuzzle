"""Check where the published lower bound is attained and add deeper controls."""

from collections import Counter, defaultdict, deque
from itertools import product
import json
from pathlib import Path
import random
import time

from screen import RESULT, build_constraints, load_bodies, solve, trie
from verify import check_certificate, check_tree, comparisons, graph_from_prefixes, literal_machine, signed_components

OUTPUT = Path(RESULT).with_name('tightness.json')


def shortest_odd_cycle(conflicts):
    links = defaultdict(list)
    for u, v in sorted(conflicts):
        links[u].append(v)
        links[v].append(u)
    best = None
    for root in sorted(links):
        start, goal = (root, 0), (root, 1)
        queue = deque([start])
        back = {start: None}
        while queue and goal not in back:
            u, parity = queue.popleft()
            for v in links[u]:
                point = v, parity ^ 1
                if point not in back:
                    back[point] = (u, parity)
                    queue.append(point)
        if goal not in back:
            continue
        path = []
        p = goal
        while p is not None:
            path.append(p[0])
            p = back[p]
        if best is None or len(path) < len(best):
            best = path
    assert best is not None and best[0] == best[-1]
    assert len(best) % 2 == 0 and len(set(best[:-1])) == len(best) - 1
    assert all((min(u, v), max(u, v)) in conflicts for u, v in zip(best, best[1:]))
    return best


def describe_path(bodies, prefixes, residues, arcs, path):
    by_id = list(prefixes)
    depart = defaultdict(list)
    for u, glyph, _ in arcs:
        depart[u].append(glyph)
    positions = []
    for u in path[:-1]:
        prefix = by_id[u]
        body_index = next(i for i, body in enumerate(bodies) if tuple(body[:len(prefix)]) == prefix)
        positions.append({'node': u, 'body': body_index, 'prefix_length': len(prefix),
                          'incoming': prefix[-1] if prefix else None, 'outgoing': depart[u]})
    return {'cycle': path, 'residue': residues[path[0]], 'positions': positions}


def force_old_bound(nodes, bias, deadline):
    residues, conflicts, implications, split = build_constraints(nodes, bias, 101)
    bad = {residues[u] for u, _ in conflicts}
    reps = {}
    parent = [u if r in bad else reps.setdefault(r, u) for u, r in enumerate(residues)]
    contracted_rules = [tuple(parent[u] for u in row) for row in implications]
    cert = solve(len(nodes), conflicts, contracted_rules, deadline)
    if cert['status'] == 'SAT':
        cert['bits'] = ''.join(cert['bits'][v] for v in parent)
        assert len(set(zip(residues, cert['bits']))) == len(set(residues)) + split
    return cert


def verify_old_bound(words, bias, row):
    graph = graph_from_prefixes(words, bias, 101)
    prefixes, residues, _ = graph
    conflicts, implications = comparisons(graph)
    conflict_residues = {residues[u] for u, _ in conflicts}
    groups = defaultdict(list)
    for u, residue in enumerate(residues):
        if residue not in conflict_residues:
            groups[residue].append(u)
    ties = [(group[0], u) for group in groups.values() for u in group[1:]]
    if row['status'] == 'SAT':
        assert all(row['bits'][u] == row['bits'][v] for u, v in ties)
        check_certificate(words, bias, 101, row)
        return {'ties': len(ties)}
    assert row['status'] == 'UNSAT'
    return {'ties': len(ties), 'closure_leaves': check_tree(len(prefixes), conflicts, implications, row['tree'], ties)}


def synthetic_controls():
    rng = random.Random(710703)
    counts = Counter()
    selected = defaultdict(list)
    for i in range(2048):
        bias = rng.randrange(5)
        words = []
        for _ in range(3):
            word = [rng.randrange(5)]
            for _ in range(3):
                label = rng.randrange(4)
                word.append(label + (label >= word[-1]))
            words.append(word)
        nodes = trie(words)
        residues, conflicts, implications, _ = build_constraints(nodes, bias, 5)
        cert = solve(len(nodes), conflicts, implications)
        pair_only = solve(len(nodes), conflicts, [])
        assert (pair_only['status'], cert['status']) != ('UNSAT', 'SAT')
        if pair_only['status'] == 'UNSAT':
            counts['pair_unsat'] += 1
            continue
        graph = graph_from_prefixes(words, bias, 5)
        col = tuple(map(int, pair_only['bits']))
        if cert['status'] == 'UNSAT':
            category = 'successors_exclude'
        elif not literal_machine(graph, col)[0]:
            category = 'successors_rule_out_pair_witness'
        else:
            counts['first_pair_witness_legal'] += 1
            continue
        counts[category] += 1
        if len(selected[category]) >= 8:
            continue
        check_certificate(words, bias, 5, cert)
        cts = Counter()
        for bits in product(range(2), repeat=len(nodes)):
            pair_legal = all(bits[u] != bits[v] for u, v in conflicts)
            complete = pair_legal and all(bits[u] != bits[v] or bits[x] == bits[y] for u, v, x, y in implications)
            legal = literal_machine(graph, bits)[0]
            assert complete == legal
            cts['assignments'] += 1
            cts['pair_legal'] += pair_legal
            cts['machine_legal'] += legal
        assert (cert['status'] == 'SAT') == bool(cts['machine_legal'])
        selected[category].append({'case': i, 'bias': bias, 'words': words, 'counts': dict(cts), 'certificate': cert})
    return {'counts': dict(counts), 'enumerated': dict(selected)}


def main():
    started = time.monotonic()
    controls = synthetic_controls()
    primary = json.loads(RESULT.read_text())
    bodies = load_bodies()
    nodes = trie(bodies)
    bound_rows, exclusions = [], []
    deadline = time.monotonic() + 1200
    for row in primary['biases']:
        bias = row['bias']
        if row['status'] == 'UNKNOWN':
            continue
        if row['status'] == 'UNSAT':
            graph = graph_from_prefixes(bodies, bias, 101)
            prefixes, residues, arcs = graph
            conflicts, _ = comparisons(graph)
            path = shortest_odd_cycle(conflicts)
            exclusions.append(dict(describe_path(bodies, prefixes, residues, arcs, path), bias=bias))
            continue
        lo = row['occupied_residues'] + row['split_residues']
        hi = row['states']
        if lo == hi:
            bound_rows.append({'bias': bias, 'min_bounds': [lo, hi], 'proof': 'primary_witness_and_pair_bound'})
            continue
        cert = force_old_bound(nodes, bias, deadline)
        if cert['status'] == 'UNKNOWN':
            bound_rows.append({'bias': bias, 'min_bounds': [lo, hi], 'proof': 'followup_cap'})
            continue
        checked = verify_old_bound(bodies, bias, cert)
        if cert['status'] == 'SAT':
            hi = lo
        else:
            lo += 1
        bound_rows.append({'bias': bias, 'min_bounds': [lo, hi], 'certificate': cert, 'replay': checked})
    result = {'seconds': time.monotonic() - started, 'bound_rows': bound_rows,
              'controls': controls, 'pair_exclusions': exclusions}
    with OUTPUT.open('x') as out:
        out.write(json.dumps(result, separators=(',', ':')) + '\n')
    print('Minimum intervals:', Counter(tuple(row['min_bounds']) for row in bound_rows))
    print('Follow-up checks:', [(r['bias'], r['certificate']['status'], r['replay']) for r in bound_rows if 'certificate' in r])
    print('Pair odd cycles:', exclusions)
    print('Synthetic controls:', controls['counts'])


if __name__ == '__main__':
    main()
