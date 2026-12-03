"""Independently replay W071 certificates from CSV and explicit prefixes."""

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
from itertools import combinations
import json
from pathlib import Path
import time

ROOT = Path(__file__).resolve().parents[3]
OUTPUT = ROOT / 'results/work/W071'
BODY_NAMES = tuple(f'{side}{i}' for i in range(1, 5) for side in ('east', 'west'))


def csv_bodies():
    ordered = {name: [] for name in BODY_NAMES}
    with (ROOT / 'data/derived/trigrams.csv').open(newline='') as handle:
        for row in csv.DictReader(handle):
            body = ordered.get(row['message'])
            if body is None:
                continue
            glyph = int(row['digits_base5'], 5)
            assert int(row['index']) == len(body) and glyph == int(row['value'])
            body.append(glyph)
    assert all(len(row) > 1 and row[1] == 66 for row in ordered.values())
    return [row[1:] for row in ordered.values()]


def graph_from_prefixes(words, bias, modulus):
    prefixes = {(): 0}
    for word in words:
        for n in range(1, len(word) + 1):
            prefix = tuple(word[:n])
            prefixes.setdefault(prefix, len(prefixes))
    residues = [(sum(prefix) - bias * len(prefix)) % modulus for prefix in prefixes]
    arcs = [(prefixes[prefix[:-1]], prefix[-1], idx) for prefix, idx in prefixes.items() if prefix]
    return prefixes, residues, arcs


def literal_machine(graph, bits):
    _, residues, arcs = graph
    classes = list(zip(residues, bits))
    delta = {}
    incoming, outgoing = defaultdict(set), defaultdict(set)
    for u, glyph, v in arcs:
        edge = (classes[u], glyph)
        if delta.setdefault(edge, classes[v]) != classes[v]:
            return False, None
        incoming[classes[v]].add(glyph)
        outgoing[classes[u]].add(glyph)
    if any(used & outgoing[state] for state, used in incoming.items()):
        return False, None
    return True, delta


def comparisons(graph):
    _, residues, arcs = graph
    arrivals, departures = defaultdict(list), defaultdict(list)
    for src, glyph, dst in arcs:
        arrivals[residues[dst], glyph].append(dst)
        departures[residues[src], glyph].append((src, dst))
    conflicts = set()
    implications = set()
    for key, edge_list in departures.items():
        for src, _ in edge_list:
            for arrived in arrivals.get(key, ()):
                assert arrived != src, 'An input path contains an adjacent double'
                conflicts.add((min(arrived, src), max(arrived, src)))
        for (src, dst), (other_src, other_dst) in combinations(sorted(edge_list), 2):
            implications.add((src, other_src, dst, other_dst))
    return conflicts, implications


def signed_components(size, edges):
    links = [[] for _ in range(size)]
    for u, v, parity in edges:
        links[u].append((v, parity))
        links[v].append((u, parity))
    component = [-1] * size
    colors = [0] * size
    for root in range(size):
        if component[root] >= 0:
            continue
        component[root] = root
        pending = [root]
        while pending:
            u = pending.pop()
            for v, parity in links[u]:
                value = colors[u] ^ parity
                if component[v] < 0:
                    component[v], colors[v] = root, value
                    pending.append(v)
                elif colors[v] != value:
                    return None
    return component, colors


def check_tree(size, conflicts, implications, proof, equalities=()):
    """Check every leaf with graph coloring and full simultaneous implication closure."""
    def visit(tree, guesses):
        known = {(u, v, 1) for u, v in conflicts}.union(guesses)
        known.update((u, v, 0) for u, v in equalities)
        while True:
            graph = signed_components(size, known)
            if graph is None:
                # Different propagation order may close a branch above recorded leaves.
                return 1
            components, colors = graph
            added = set()
            for u, v, x, y in implications:
                if components[u] == components[v] and colors[u] == colors[v]:
                    added.add((x, y, 0))
                if components[x] == components[y] and colors[x] != colors[y]:
                    added.add((u, v, 1))
            if added <= known:
                break
            known.update(added)
        assert tree is not None, 'Unproved contradiction leaf'
        u, v, equal, different = tree
        assert 0 <= u < v < size
        return visit(equal, [*guesses, (u, v, 0)]) + visit(different, [*guesses, (u, v, 1)])

    return visit(proof, [])


def check_certificate(words, bias, modulus, row):
    graph = graph_from_prefixes(words, bias, modulus)
    prefixes, residues, arcs = graph
    conflicts, implications = comparisons(graph)
    if 'conflict_pairs' in row:
        assert row['conflict_pairs'] == len(conflicts)
        assert row['implications'] == len(implications)
        assert row['occupied_residues'] == len(set(residues))
        assert row['split_residues'] == len({residues[u] for u, _ in conflicts})
    if row['status'] == 'UNSAT':
        return {'closure_leaves': check_tree(len(prefixes), conflicts, implications, row['tree'])}
    assert row['status'] == 'SAT'
    assert set(row['bits']) <= {'0', '1'} and len(row['bits']) == len(prefixes)
    bits = tuple(map(int, row['bits']))
    legal, delta = literal_machine(graph, bits)
    assert legal
    states = set(zip(residues, bits))
    assert len(states) <= 2 * len(set(residues))
    assert 'states' not in row or row['states'] == len(states)
    for (state, glyph), next_state in delta.items():
        assert (next_state[0] - state[0] + bias) % modulus == glyph
        assert (next_state, glyph) not in delta
    steps = 0
    for word in words:
        state = (0, bits[0])
        prefix = ()
        for glyph in word:
            state = delta[state, glyph]
            prefix += (glyph,)
            p = prefixes[prefix]
            assert state == (residues[p], bits[p])
            steps += 1
    return {'steps': steps, 'table': sorted([*state, c, *dst] for (state, c), dst in delta.items()),
            'reset': [0, bits[0]]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-only', action='store_true', help='replay without writing a receipt')
    args = parser.parse_args()
    started = time.monotonic()
    packet = json.loads((OUTPUT / 'screen.json').read_text())
    words = csv_bodies()
    assert packet['body_sha256'] == hashlib.sha256(json.dumps(words, separators=(',', ':')).encode()).hexdigest()
    historical_source = ROOT / 'results/coordinate_order_eye_v1/STARTED.json'
    public_pin = json.loads(historical_source.read_text())['input_sha256_from_brief']
    historical_protocol = ROOT / 'results/mod101_state_splits_v1/PROTOCOL.json'
    expected = json.loads(historical_protocol.read_text())['input']['sha256']
    reconstructed = {'body_rows': list(zip(BODY_NAMES, words)), 'input_sha256': public_pin}
    assert hashlib.sha256((json.dumps(reconstructed, indent=2) + '\n').encode()).hexdigest() == expected
    assert packet['historical_representation_sha256'] == expected
    assert packet['bodies'] == [[name, len(word)] for name, word in zip(BODY_NAMES, words)]
    assert packet['trie_nodes'] == len(graph_from_prefixes(words, 0, 101)[0])
    assert [row['bias'] for row in packet['biases']] == list(range(101))
    checks = Counter()
    first_checked = None
    for row in packet['biases']:
        if row['status'] == 'UNKNOWN':
            checks['unknown'] += 1
            continue
        evidence = check_certificate(words, row['bias'], 101, row)
        if row['status'] == 'UNSAT':
            checks['closure_leaves'] += evidence['closure_leaves']
            checks['unsat'] += 1
        else:
            checks['sat'] += 1
            checks['path_steps'] += evidence['steps']
            if first_checked is None:
                first_checked = row['bias']
                assert packet['first_table'] == {'bias': first_checked, 'reset': evidence['reset'],
                                                 'transitions': evidence['table']}
    result = {'checks': dict(checks), 'first_bias': first_checked, 'seconds': time.monotonic() - started}
    if not args.check_only:
        with (OUTPUT / 'replay.json').open('x') as out:
            out.write(json.dumps(result, separators=(',', ':')) + '\n')
    print(result)


if __name__ == '__main__':
    main()
