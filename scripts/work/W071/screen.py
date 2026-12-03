"""Exact two-class checksum screen. Run from the repository with python3 -B."""

import argparse
from collections import Counter, defaultdict
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts'))
from mod101_state_splits import trie

NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4')
RESULT = ROOT / 'results/work/W071/screen.json'
HISTORICAL_INPUT_SOURCE = 'f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
HISTORICAL_REPRESENTATION = '45128c58c7477f781d61b632fe66d7f71876fa3b5321947d2fb0ae03694b9dd3'


def load_bodies():
    messages = json.loads((ROOT / 'data/derived/messages.json').read_text())['messages']
    rows = [messages[name]['values'] for name in NAMES]
    assert all(row[1] == 66 and all(type(c) is int and 0 <= c < 83 for c in row) for row in rows)
    bodies = [row[1:] for row in rows]
    packet = {'body_rows': list(zip(NAMES, bodies)), 'input_sha256': HISTORICAL_INPUT_SOURCE}
    historical_pin = hashlib.sha256((json.dumps(packet, indent=2) + '\n').encode()).hexdigest()
    assert historical_pin == HISTORICAL_REPRESENTATION
    return bodies


def build_constraints(nodes, bias, modulus):
    by_residue = defaultdict(list)
    residues = [0] * len(nodes)
    for i, node in enumerate(nodes):
        if i:
            residues[i] = (residues[node['parent']] + node['incoming'] - bias) % modulus
        by_residue[residues[i]].append(i)
    conflicts = []
    implications = []
    split_residues = 0
    for group in by_residue.values():
        previous_conflict_count = len(conflicts)
        for u, v in combinations(group, 2):
            left, right = nodes[u], nodes[v]
            if left['incoming'] in right['children'] or right['incoming'] in left['children']:
                conflicts.append((u, v))
            for glyph in sorted(left['children'].keys() & right['children'].keys()):
                x, y = left['children'][glyph], right['children'][glyph]
                assert residues[x] == residues[y]
                implications.append((u, v, x, y))
        split_residues += len(conflicts) != previous_conflict_count
    return residues, conflicts, implications, split_residues


class Parity:
    def __init__(self, count):
        self.parent = list(range(count))
        self.weight = [1] * count
        self.flip = [0] * count

    def copy(self):
        other = Parity(0)
        other.parent = self.parent.copy()
        other.weight = self.weight.copy()
        other.flip = self.flip.copy()
        return other

    def find(self, u):
        value = 0
        while self.parent[u] != u:
            value ^= self.flip[u]
            u = self.parent[u]
        return u, value

    def difference(self, u, v):
        ru, a = self.find(u)
        rv, b = self.find(v)
        return a ^ b if ru == rv else None

    def unite(self, u, v, difference):
        ru, a = self.find(u)
        rv, b = self.find(v)
        if ru == rv:
            return a ^ b == difference
        if self.weight[ru] < self.weight[rv]:
            ru, rv = rv, ru
        self.parent[rv] = ru
        self.flip[rv] = a ^ b ^ difference
        self.weight[ru] += self.weight[rv]
        return True


def solve(count, conflicts, implications, deadline=float('inf')):
    parity = Parity(count)
    for u, v in conflicts:
        if not parity.unite(u, v, 1):
            return {'status': 'UNSAT', 'tree': None, 'branches': 0}

    branches = 0

    def search(state):
        while True:
            if time.monotonic() >= deadline:
                raise TimeoutError
            pending = None
            changed = False
            for u, v, x, y in implications:
                source = state.difference(u, v)
                target = state.difference(x, y)
                if source == 1 or target == 0:
                    continue
                if source == 0 and target == 1:
                    return None, None
                if source == 0:
                    state.unite(x, y, 0)
                    changed = True
                elif target == 1:
                    state.unite(u, v, 1)
                    changed = True
                elif pending is None:
                    pending = (u, v)
            if not changed:
                break
        if pending is None:
            bits = ''.join(str(state.find(u)[1]) for u in range(count))
            return bits, None
        nonlocal branches
        branches += 1
        u, v = pending
        proofs = []
        for difference in (0, 1):
            child = state.copy()
            assert child.unite(u, v, difference)
            bits, proof = search(child)
            if bits is not None:
                return bits, None
            proofs.append(proof)
        return None, [u, v, *proofs]

    try:
        bits, proof = search(parity)
    except TimeoutError:
        return {'status': 'UNKNOWN', 'branches': branches}
    if bits is None:
        return {'status': 'UNSAT', 'tree': proof, 'branches': branches}
    return {'status': 'SAT', 'bits': bits, 'branches': branches}


def transition_table(nodes, residues, bits):
    table = {}
    for u, node in enumerate(nodes):
        for glyph, v in node['children'].items():
            key = (residues[u], int(bits[u]), glyph)
            target = (residues[v], int(bits[v]))
            assert table.setdefault(key, target) == target
    return [list(key + value) for key, value in sorted(table.items())]


def shallow_words():
    """Every prefix-closed repeat-free F3 trie through depth two."""
    options = [(None,)] + list(product((False, True), repeat=2))
    for choice in product(options, repeat=3):
        words = [()]
        for glyph, flags in enumerate(choice):
            if flags == (None,):
                continue
            words.append((glyph,))
            other_labels = [c for c in range(3) if c != glyph]
            words.extend((glyph, c) for c, on in zip(other_labels, flags) if on)
        yield words


def controls():
    # The independent oracle uses literal prefix tuples and complete edge tables.
    from verify import check_certificate, graph_from_prefixes, literal_machine

    counts = Counter()
    for words in shallow_words():
        nodes = trie(words)
        counts['tiny_tries'] += 1
        for bias in range(3):
            _, conflicts, implications, _ = build_constraints(nodes, bias, 3)
            cert = solve(len(nodes), conflicts, implications)
            graph = graph_from_prefixes(words, bias, 3)
            accepted = rejected_by_no_repeat = 0
            for bits in product(range(2), repeat=len(nodes)):
                counts['binary_assignments'] += 1
                passes = literal_machine(graph, bits)[0]
                pair_rule = all(bits[u] != bits[v] for u, v in conflicts)
                successor_rule = all(bits[u] != bits[v] or bits[x] == bits[y] for u, v, x, y in implications)
                assert passes == (pair_rule and successor_rule)
                accepted += passes
                rejected_by_no_repeat += not pair_rule
                counts['rejects_from_successors_alone'] += pair_rule and not successor_rule
            counts['assignments_failing_pair_rule'] += rejected_by_no_repeat
            counts['accepted_assignments'] += accepted
            assert (cert['status'] == 'SAT') == (accepted > 0)
            check_certificate(words, bias, 3, cert)
            counts[f'tiny_{cert["status"].lower()}'] += 1

    cycle = (0, 1, 2, 4, 2, 1)
    phi = (0, 0, 1, 3, 2, 4)
    assert all((phi[(i + 1) % len(phi)] - p) % 5 == c for i, (p, c) in enumerate(zip(phi, cycle)))
    assert all(a != b for a, b in zip(cycle, cycle[1:] + cycle[:1]))
    words = [cycle * 5]
    nodes = trie(words)
    residues, conflicts, implications, _ = build_constraints(nodes, 0, 5)
    cert = solve(len(nodes), conflicts, implications)
    assert cert['status'] == 'SAT'
    check_certificate(words, 0, 5, cert)
    table = transition_table(nodes, residues, cert['bits'])
    assert len({tuple(row[:2]) for row in table}) == 6
    counts['F5_noninjective_cycle'] = len(words[0])

    phi = (0, 0, 1)
    candidates = [(u, v) for u, v in product(range(3), repeat=2) if u != v]
    for bias, mask in product(range(3), range(1 << len(candidates))):
        counts['F3_candidate_graphs'] += 1
        edges = [(u, (phi[v] - phi[u] + bias) % 3, v)
                 for i, (u, v) in enumerate(candidates) if mask & (1 << i)]
        if len({(u, c) for u, c, _ in edges}) < len(edges):
            continue
        if any(v == u2 and c == c2 for _, c, v in edges for u2, c2, _ in edges):
            continue
        counts['F3_legal_graphs'] += 1
        for reset in range(3):
            words = [()]
            frontier = [(reset, ())]
            for _ in range(4):
                frontier = [(v, word + (c,)) for state, word in frontier for u, c, v in edges if state == u]
                words.extend(word for _, word in frontier)
            nodes = trie(words)
            _, conflicts, implications, _ = build_constraints(nodes, bias, 3)
            cert = solve(len(nodes), conflicts, implications)
            assert cert['status'] == 'SAT'
            check_certificate(words, bias, 3, cert)
            counts['F3_legal_graph_resets'] += 1
            counts['F3_paths_including_empty'] += len(words)
    return dict(counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--controls-only', action='store_true')
    args = parser.parse_args()
    began_controls = time.monotonic()
    checked = controls()
    control_seconds = time.monotonic() - began_controls
    print(json.dumps(checked, sort_keys=True), flush=True)
    if args.controls_only:
        return
    bodies = load_bodies()
    nodes = trie(bodies)
    began_solve = time.monotonic()
    deadline = began_solve + 1200
    rows = []
    first_table = None
    for bias in range(101):
        started = time.monotonic()
        if started >= deadline:
            rows.append({'bias': bias, 'status': 'UNKNOWN', 'reason': 'total_cap_before_bias'})
            continue
        residues, conflicts, implications, split = build_constraints(nodes, bias, 101)
        row = solve(len(nodes), conflicts, implications, deadline)
        row.update(bias=bias, conflict_pairs=len(conflicts), implications=len(implications),
                   occupied_residues=len(set(residues)), split_residues=split,
                   seconds=round(time.monotonic() - started, 7))
        if row['status'] == 'SAT':
            row['states'] = len(set(zip(residues, row['bits'])))
            if first_table is None:
                first_table = {'bias': bias, 'reset': [0, int(row['bits'][0])],
                               'transitions': transition_table(nodes, residues, row['bits'])}
        rows.append(row)
    receipt = {'bodies': list(zip(NAMES, map(len, bodies))),
               'body_sha256': hashlib.sha256(json.dumps(bodies, separators=(',', ':')).encode()).hexdigest(),
               'historical_representation_sha256': HISTORICAL_REPRESENTATION,
               'trie_nodes': len(nodes), 'controls': checked, 'control_seconds': control_seconds,
               'solve_seconds': time.monotonic() - began_solve, 'solve_cap_seconds': 1200,
               'biases': rows, 'first_table': first_table}
    with RESULT.open('x') as out:
        out.write(json.dumps(receipt, separators=(',', ':')) + '\n')
    print(json.dumps(dict(Counter(row['status'] for row in rows))), flush=True)


if __name__ == '__main__':
    main()
