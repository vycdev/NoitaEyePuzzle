"""Local proof for the tighter bound and singleton third-class witnesses."""

from collections import Counter, defaultdict, deque
from itertools import product
import json
from pathlib import Path
import time

from screen import RESULT, build_constraints, load_bodies, shallow_words, solve, trie
from tightness import shortest_odd_cycle
from verify import comparisons, csv_bodies, graph_from_prefixes, literal_machine, signed_components

OUTPUT = Path(RESULT).with_name('boundaries.json')


def shortest_parity_path(links, start, end):
    seen = {start: (None, None, 0)}
    follow = deque([start])
    while follow and end not in seen:
        u = follow.popleft()
        for v, edge, xor in links[u]:
            if v not in seen:
                seen[v] = (u, edge, seen[u][2] ^ xor)
                follow.append(v)
    if end not in seen:
        return None, None
    u, path = end, []
    while u != start:
        u, edge, _ = seen[u]
        path.append(edge)
    return seen[end][2], path[::-1]


def local_core(graph, deadline):
    _, residues, _ = graph
    bad, matching = comparisons(graph)
    split = {residues[u] for u, _ in bad}
    reps = {}
    links = defaultdict(list)
    facts = []

    def add(u, v, parity, kind, depends=(), rule=()):
        idx = len(facts)
        facts.append({'pair': [u, v], 'xor': parity, 'kind': kind,
                      'depends': list(depends), 'rule': list(rule)})
        links[u].append((v, idx, parity))
        links[v].append((u, idx, parity))

    for u, v in sorted(bad):
        add(u, v, 1, 'no_repeat')
    for u, residue in enumerate(residues):
        if residue not in split:
            v = reps.setdefault(residue, u)
            if u != v:
                add(v, u, 0, 'old_bound')
    while time.monotonic() < deadline:
        progress = False
        for rule in sorted(matching):
            u, v, x, y = rule
            parent, parent_path = shortest_parity_path(links, u, v)
            child, child_path = shortest_parity_path(links, x, y)
            if parent == 0 and child == 1:
                keep = set(parent_path + child_path)
                for i in range(len(facts) - 1, -1, -1):
                    if i in keep:
                        keep.update(facts[i]['depends'])
                packed = {i: facts[i] for i in sorted(keep)}
                return {'rule': list(rule), 'parent_path': parent_path, 'child_path': child_path, 'facts': packed}
            if parent == 0 and child is None:
                add(x, y, 0, 'forward', parent_path, rule)
                progress = True
            elif parent is None and child == 1:
                add(u, v, 1, 'contrapositive', child_path, rule)
                progress = True
        if not progress:
            return None
    return None


def position_index(words):
    details = {(): ('reset', 0)}
    for i, word in enumerate(words):
        for depth in range(1, len(word) + 1):
            details.setdefault(tuple(word[:depth]), (i, depth))
    return details


def verify_core(words, graph, proof):
    prefixes, residues, arcs = graph
    departed = defaultdict(dict)
    for u, c, v in arcs:
        departed[u][c] = v
    words_by_index = list(prefixes)
    positions = position_index(words)
    known = {}

    def confirm_path(u, v, path, parity):
        acc = 0
        for i in path:
            a, b, xor = known[i]
            assert u in (a, b)
            u = b if u == a else a
            acc ^= xor
        assert u == v and acc == parity

    def confirm_rule(u, v, x, y):
        assert residues[u] == residues[v]
        assert any(dst == x and departed[v].get(glyph) == y for glyph, dst in departed[u].items())

    conflict_residues = set()
    for u, p in enumerate(words_by_index):
        if p:
            conflict_residues.update(residues[v] for v in departed if residues[v] == residues[u] and p[-1] in departed[v])
    facts = {int(i): fact for i, fact in proof['facts'].items()}
    for i, fact in sorted(facts.items()):
        u, v = fact['pair']
        assert residues[u] == residues[v]
        parity = fact['xor']
        kind = fact['kind']
        if kind == 'no_repeat':
            assert parity == 1
            left, right = words_by_index[u], words_by_index[v]
            assert (left and left[-1] in departed[v]) or (right and right[-1] in departed[u])
        elif kind == 'old_bound':
            assert parity == 0 and residues[u] not in conflict_residues
        else:
            a, b, x, y = fact['rule']
            confirm_rule(a, b, x, y)
            if kind == 'forward':
                assert parity == 0 and (u, v) == (x, y)
                confirm_path(a, b, fact['depends'], 0)
            else:
                assert kind == 'contrapositive' and parity == 1 and (u, v) == (a, b)
                confirm_path(x, y, fact['depends'], 1)
        known[i] = (u, v, parity)
    u, v, x, y = proof['rule']
    confirm_rule(u, v, x, y)
    confirm_path(u, v, proof['parent_path'], 0)
    confirm_path(x, y, proof['child_path'], 1)
    implicated = set(proof['rule']) | {u for fact in facts.values() for u in fact['pair']}
    return {u: {'position': positions[words_by_index[u]], 'sum': sum(words_by_index[u]),
                'residue': residues[u], 'incoming': words_by_index[u][-1] if words_by_index[u] else None,
                'outgoing': sorted(departed[u])} for u in sorted(implicated)}


def third_class_constraints(residues, bad, matching, singleton):
    split = {residues[u] for u, _ in bad}
    reps = {}
    mapping = [u if r in split else reps.setdefault(r, u) for u, r in enumerate(residues)]
    different = [tuple(mapping[z] for z in pair) for pair in bad if singleton not in pair]
    rules = []
    for u, v, x, y in matching:
        if singleton in (u, v):
            continue
        if singleton in (x, y):
            different.append((mapping[u], mapping[v]))
        else:
            rules.append(tuple(mapping[z] for z in (u, v, x, y)))
    return mapping, different, rules


def legal_three_class(graph, bits, singleton, target):
    prefixes, residues, _ = graph
    assert len(bits) == len(prefixes)
    assert bits.count(2) == 1 and bits[singleton] == 2
    assert len(set(zip(residues, bits))) == target
    legal, table = literal_machine(graph, bits)
    assert legal
    for word in prefixes:
        state = (0, bits[0])
        for glyph in word:
            state = table[state, glyph]
        p = prefixes[word]
        assert state == (residues[p], bits[p])
    return len(table)


def controls(deadline):
    counts = Counter()
    for words in shallow_words():
        size = len(words)
        for bias in range(3):
            if time.monotonic() >= deadline:
                raise TimeoutError('tiny control cap')
            graph = graph_from_prefixes(words, bias, 3)
            _, residues, _ = graph
            bad, matching = comparisons(graph)
            if signed_components(size, [(u, v, 1) for u, v in bad]) is not None:
                continue
            path = shortest_odd_cycle(bad)
            if len(path) != 4:
                continue
            counts['triangle_cases'] += 1
            target = len(set(residues)) + len({residues[u] for u, _ in bad}) + 1
            for u in path[:-1]:
                mapping, transformed, rules = third_class_constraints(residues, sorted(bad), sorted(matching), u)
                got = solve(size, transformed, rules, deadline)
                expected = 0
                for bits in product(range(2), repeat=size):
                    classes = [2 if x == u else bits[r] for x, r in enumerate(mapping)]
                    legal = literal_machine(graph, classes)[0]
                    encoded = all(bits[x] != bits[y] for x, y in transformed)
                    encoded &= all(bits[x] != bits[y] or bits[a] == bits[b] for x, y, a, b in rules)
                    assert legal == encoded
                    expected += legal
                    counts['assignments'] += 1
                assert (got['status'] == 'SAT') == bool(expected)
                if expected:
                    witness = [2 if x == u else int(got['bits'][r]) for x, r in enumerate(mapping)]
                    legal_three_class(graph, witness, u, target)
                counts[got['status']] += 1
    return dict(counts)


def main():
    started = time.monotonic()
    deadline = started + 180
    checked = controls(deadline)
    tight = json.loads(OUTPUT.with_name('tightness.json').read_text())
    words = load_bodies()
    assert words == csv_bodies()
    nodes = trie(words)
    hard = []
    for row in tight['bound_rows']:
        if row.get('certificate', {}).get('status') != 'UNSAT':
            continue
        bias = row['bias']
        graph = graph_from_prefixes(words, bias, 101)
        proof = local_core(graph, deadline)
        if proof is not None:
            proof['positions'] = verify_core(words, graph, proof)
        hard.append({'bias': bias, 'proof': proof})
    three = []
    for row in tight['pair_exclusions']:
        bias = row['bias']
        residues, bad, matching, count = build_constraints(nodes, bias, 101)
        graph = graph_from_prefixes(words, bias, 101)
        target = len(set(residues)) + count + 1
        results = []
        for singleton in row['cycle'][:-1]:
            mapping, reduced, rules = third_class_constraints(residues, bad, matching, singleton)
            outcome = solve(len(nodes), reduced, rules, deadline)
            if outcome['status'] == 'SAT':
                witness = [2 if u == singleton else int(outcome['bits'][v]) for u, v in enumerate(mapping)]
                arcs = legal_three_class(graph, witness, singleton, target)
                outcome.update(states=target, transitions=arcs, bits=''.join(map(str, witness)))
            results.append(dict(outcome, singleton=singleton))
        three.append({'bias': bias, 'triangle_lower_bound': target, 'results': results})
    receipt = {'seconds': time.monotonic() - started, 'controls': checked, 'bound_cores': hard, 'class3': three}
    with OUTPUT.open('x') as out:
        out.write(json.dumps(receipt, separators=(',', ':')) + '\n')
    print({'controls': checked, 'core_sizes': [(c['bias'], len(c['proof']['facts']) if c['proof'] else None) for c in hard],
           'class3': [(row['bias'], [x['status'] for x in row['results']], row['triangle_lower_bound']) for row in three]})


if __name__ == '__main__':
    main()
