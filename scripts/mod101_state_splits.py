"""Certified state lower bounds with noninjective checksum potentials.

Reads only its frozen protocol/source and the exactly pinned eight-body packet.
This is a necessary-property test, not an unknown-key recovery search.
"""

from collections import Counter
from hashlib import sha256
import argparse
import json
from pathlib import Path
import time


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/mod101_state_splits_v1'


def trie(bodies):
    nodes = [{'parent': None, 'incoming': None, 'children': {}}]
    for body in bodies:
        assert all(x != y for x, y in zip(body, body[1:]))
        current = 0
        for color in body:
            if color not in nodes[current]['children']:
                child = len(nodes)
                nodes[current]['children'][color] = child
                nodes.append({'parent': current, 'incoming': color, 'children': {}})
            current = nodes[current]['children'][color]
    return nodes


def certificate(nodes, bias, prime):
    residues = [0] * len(nodes)
    groups = {}
    for i, node in enumerate(nodes):
        if i:
            residues[i] = (residues[node['parent']] + node['incoming'] - bias) % prime
        groups.setdefault(residues[i], []).append(i)
        assert node['incoming'] not in node['children']
    representatives = [[r, ids[0]] for r, ids in sorted(groups.items())]
    conflicts = []
    for r, ids in sorted(groups.items()):
        witness = None
        for offset, u in enumerate(ids):
            for v in ids[offset + 1:]:
                for destination, source in ((u, v), (v, u)):
                    color = nodes[destination]['incoming']
                    if color is not None and color in nodes[source]['children']:
                        witness = [r, destination, source, color,
                                   nodes[source]['children'][color]]
                        break
                if witness:
                    break
            if witness:
                break
        if witness:
            conflicts.append(witness)
    return {'bias': bias, 'occupied_residues': len(groups),
            'split_residues': len(conflicts),
            'lower_bound': len(groups) + len(conflicts),
            'representatives': representatives, 'conflicts': conflicts}


def controls():
    # Literal transition-graph oracle with a deliberately noninjective potential.
    phi, prime = (0, 0, 1), 3
    candidate_edges = [(u, v) for u in range(3) for v in range(3) if u != v]
    admitted = roots = paths = 0
    lower_hist = Counter()
    digest = sha256()
    for bias in range(prime):
        for mask in range(1 << len(candidate_edges)):
            edges = [(u, v, (phi[v] - phi[u] + bias) % prime)
                     for k, (u, v) in enumerate(candidate_edges) if mask & (1 << k)]
            if any(u == x and c == d and v != y
                   for u, v, c in edges for x, y, d in edges):
                continue
            if any(v == x and c == d for u, v, c in edges for x, y, d in edges):
                continue
            admitted += 1
            for reset in range(3):
                words = [[]]
                frontier = [(reset, [])]
                for _ in range(4):
                    following = []
                    for state, prefix in frontier:
                        for u, v, color in edges:
                            if u == state:
                                word = prefix + [color]
                                words.append(word)
                                following.append((v, word))
                    frontier = following
                bound = certificate(trie(words), bias, prime)['lower_bound']
                assert bound <= 3
                roots += 1
                paths += len(words)
                lower_hist[bound] += 1
                digest.update((json.dumps([bias, mask, reset, bound],
                                          separators=(',', ':')) + '\n').encode())
    six_cycle = [0, 1, 2, 4, 2, 1]
    six = certificate(trie([six_cycle * 2]), 0, 5)
    assert (six['occupied_residues'], six['split_residues'], six['lower_bound']) == (5, 1, 6)
    three_cycle = [1, 2, 0]
    words = [(three_cycle * 9)[:length] for length in (1, 2, 3, 7, 17, 25)]
    three = certificate(trie(words), 1, 101)
    assert (three['occupied_residues'], three['split_residues'], three['lower_bound']) == (2, 1, 3)
    return {'F3_candidate_graph_bias_cases': 192,
            'F3_admitted_deterministic_repeat_free_graphs': admitted,
            'F3_reset_cases': roots, 'F3_observed_paths_including_empty': paths,
            'F3_lower_bound_histogram': dict(sorted(lower_hist.items())),
            'F3_case_digest_sha256': digest.hexdigest(),
            'F5_six_state_cycle': {k: six[k] for k in ('occupied_residues', 'split_residues', 'lower_bound')},
            'F101_noninjective_three_state_cycle': {k: three[k] for k in ('occupied_residues', 'split_residues', 'lower_bound')},
            'scope': 'Visible synthetic graph-property checks, not blind key recovery or joint Eye encoders.'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--controls-only', action='store_true')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    protocol_bytes = (OUT / 'PROTOCOL.json').read_bytes()
    protocol = json.loads(protocol_bytes)
    for path, expected in protocol['frozen_hashes'].items():
        if sha256((ROOT / path).read_bytes()).hexdigest() != expected:
            raise RuntimeError('Frozen source/proof mismatch: ' + path)
    started = time.monotonic()
    checked = controls()
    if args.controls_only:
        print(json.dumps(checked))
        return
    if args.output is None:
        raise RuntimeError('An explicit fresh --output path is required')
    if args.output.exists():
        raise RuntimeError('Refusing to overwrite an existing result')
    packet = protocol['input']
    raw = (ROOT / packet['path']).read_bytes()
    if sha256(raw).hexdigest() != packet['sha256']:
        raise RuntimeError('Input hash mismatch')
    rows = json.loads(raw)['body_rows']
    assert len(rows) == 8 and all(len(row) == 2 for row in rows)
    assert [row[0] for row in rows] == packet['names']
    assert [len(row[1]) for row in rows] == packet['lengths']
    assert all(type(c) is int and 0 <= c < 83 for _, body in rows for c in body)
    nodes = trie([body for _, body in rows])
    certificates = []
    for bias in range(101):
        if time.monotonic() - started > protocol['budget_seconds']:
            raise RuntimeError('UNKNOWN: frozen time cap exceeded')
        certificates.append(certificate(nodes, bias, 101))
    minimum = min(c['lower_bound'] for c in certificates)
    result = {'status': 'CAP101_REJECTED' if minimum > 101 else 'INCONCLUSIVE_CAP101',
              'source_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
              'protocol_sha256': sha256(protocol_bytes).hexdigest(),
              'input_sha256': sha256(raw).hexdigest(),
              'controls': checked, 'trie_nodes': len(nodes), 'trie_edges': len(nodes) - 1,
              'minimum_lower_bound': minimum,
              'minimizing_biases': [c['bias'] for c in certificates if c['lower_bound'] == minimum],
              'biases_not_excluded_at_cap101': [c['bias'] for c in certificates if c['lower_bound'] <= 101],
              'certificates': certificates,
              'limits': 'Necessary state lower bound only; common post-marker reset, output-driven determinism, common affine potential-difference law and universal no-repeat. No exact minimum, decoder, plaintext, key or ninth-message claim.'}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, separators=(',', ':')) + '\n',
                           encoding='utf-8', newline='\n')
    print(json.dumps({k: result[k] for k in ('status', 'trie_nodes', 'minimum_lower_bound',
                                           'minimizing_biases', 'biases_not_excluded_at_cap101')}))


if __name__ == '__main__':
    main()
