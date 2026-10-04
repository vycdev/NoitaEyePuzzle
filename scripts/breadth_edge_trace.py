"""Synthetic prototype: labels name fixed directed edges with tail != head.

Parallel edges and independent body entry states are allowed. No self-loop is
an additional premise, NOT implied by absent adjacent ciphertext repeats.
This file opens no puzzle data. A compatible quotient is not a plaintext.
"""
import argparse
from collections import deque
import hashlib
from itertools import product
import json
from pathlib import Path


def validate(bodies, labels):
    if type(labels) is not int or not 1 <= labels <= 83:
        raise ValueError('label count 1..83 required')
    if type(bodies) is not tuple or not bodies or any(type(b) is not tuple or not b for b in bodies):
        raise ValueError('immutable nonempty bodies required')
    if any(type(c) is not int or not 0 <= c < labels for b in bodies for c in b):
        raise ValueError('every label must be an integer in the fixed alphabet')


def edge_trace(bodies, labels):
    """Exact family decision; union-find does not guess or minimize vertices."""
    validate(bodies, labels)
    parent, rank = list(range(2 * labels)), [0] * (2 * labels)
    graph = [[] for _ in parent]

    def root(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for ordinal, body in enumerate(bodies):
        for index, (c, d) in enumerate(zip(body, body[1:])):
            # Variable 2c is tail(c); variable 2c+1 is head(c).
            u, v, receipt = 2 * c + 1, 2 * d, (ordinal, index, c, d)
            graph[u].append((v, receipt)); graph[v].append((u, receipt))
            a, b = root(u), root(v)
            if a != b:
                if rank[a] < rank[b]:
                    a, b = b, a
                parent[b] = a
                if rank[a] == rank[b]:
                    rank[a] += 1
    bad = next((c for c in range(labels) if root(2 * c) == root(2 * c + 1)), None)
    if bad is not None:
        start, end = 2 * bad, 2 * bad + 1
        previous, queue = {start: None}, deque([start])
        while end not in previous:
            u = queue.popleft()
            for v, receipt in graph[u]:
                if v not in previous:
                    previous[v] = (u, receipt)
                    queue.append(v)
        steps, at = [], end
        while at != start:
            before, (ordinal, index, c, d) = previous[at]
            steps.append({'from_endpoint': before, 'to_endpoint': at,
                          'body': ordinal, 'left_index': index, 'left': c, 'right': d})
            at = before
        return {'status': 'EXCLUDED_LOOP_FREE_EDGE_MODEL', 'edges': None,
                'forced_loop_label': bad, 'equality_chain': list(reversed(steps))}
    classes = {}
    endpoint = []
    for x in range(2 * labels):
        representative = root(x)
        if representative not in classes:
            classes[representative] = len(classes)
        endpoint.append(classes[representative])
    return {'status': 'COMPATIBLE_LOOP_FREE_EDGE_MODEL',
            'edges': [[endpoint[2 * c], endpoint[2 * c + 1]] for c in range(labels)],
            'forced_loop_label': None, 'equality_chain': None}


def check_record(bodies, labels, record):
    """Literal witness check without union-find or an inferred state count."""
    if record['status'] == 'COMPATIBLE_LOOP_FREE_EDGE_MODEL':
        edges = record['edges']
        assert len(edges) == labels and all(a != b for a, b in edges)
        assert all(edges[c][1] == edges[d][0] for body in bodies for c, d in zip(body, body[1:]))
        assert record['forced_loop_label'] is None and record['equality_chain'] is None
    else:
        assert record['status'] == 'EXCLUDED_LOOP_FREE_EDGE_MODEL' and record['edges'] is None
        c = record['forced_loop_label']
        at = 2 * c
        for step in record['equality_chain']:
            body, index = step['body'], step['left_index']
            left, right = bodies[body][index:index + 2]
            assert (left, right) == (step['left'], step['right'])
            assert step['from_endpoint'] == at
            assert {step['from_endpoint'], step['to_endpoint']} == {2 * left + 1, 2 * right}
            at = step['to_endpoint']
        assert at == 2 * c + 1


def partitions(width):
    """Independent literal oracle enumerates every endpoint equality partition."""
    def extend(prefix, largest):
        if len(prefix) == width:
            yield prefix
        else:
            for value in range(largest + 2):
                yield from extend(prefix + (value,), max(largest, value))
    yield from extend((0,), 0)


def literal_oracle(bodies, labels):
    accepted, candidates = False, 0
    for endpoint in partitions(2 * labels):
        candidates += 1
        loop_free = all(endpoint[2 * c] != endpoint[2 * c + 1] for c in range(labels))
        adjacent = all(endpoint[2 * c + 1] == endpoint[2 * d]
                       for body in bodies for c, d in zip(body, body[1:]))
        accepted |= loop_free and adjacent
    return accepted, candidates


def controls():
    named = (
        ('triangle_path', ((0, 1, 2, 0, 1),), 3, True),
        ('parallel_edges_allowed', ((0, 1, 0, 2, 0),), 3, True),
        ('independent_body_boundaries', ((0,), (0,)), 1, True),
        ('immediate_repeat_forces_loop', ((0, 0),), 1, False),
        ('no_repeats_but_forced_loop', ((0, 1, 0, 2, 1),), 3, False),
    )
    receipts = []
    for name, bodies, labels, expected in named:
        record = edge_trace(bodies, labels)
        check_record(bodies, labels, record)
        assert (record['edges'] is not None) == expected
        receipts.append({'name': name, 'bodies': bodies, 'labels': labels, 'record': record})
    cases, candidates, accepted = 0, 0, 0
    families = []
    for length in range(1, 6):
        families.extend((3, (word,)) for word in product(range(3), repeat=length))
    words = [word for length in range(1, 4) for word in product(range(2), repeat=length)]
    families.extend((2, (a, b)) for a in words for b in words)
    families.extend((1, ((0,) * length,)) for length in range(1, 4))
    for labels, bodies in families:
        record = edge_trace(bodies, labels)
        check_record(bodies, labels, record)
        answer, visited = literal_oracle(bodies, labels)
        assert answer == (record['edges'] is not None)
        # Reversal and symbol renaming preserve this exact family decision.
        reversed_record = edge_trace(tuple(tuple(reversed(b)) for b in bodies), labels)
        renamed = edge_trace(tuple(tuple(labels - 1 - c for c in b) for b in bodies), labels)
        assert (reversed_record['edges'] is not None) == answer == (renamed['edges'] is not None)
        cases += 1; candidates += visited; accepted += answer
    return {'schema': 'breadth-edge-trace-v1-controls', 'status': 'PASS_SYNTHETIC_ONLY',
            'premise': 'Each label is a fixed directed edge with distinct tail/head; parallel edges allowed.',
            'no_self_loop_is_an_additional_assumption': True,
            'quotient_uses_distinct_vertices_for_distinct_forced_classes_not_minimum_vertices': True,
            'named_controls': receipts, 'exhaustive_cases': cases,
            'literal_endpoint_partition_candidates': candidates,
            'accepted_cases': accepted, 'excluded_cases': cases - accepted,
            'reversal_and_relabeling_checks': 2 * cases,
            'actual_input_used': False, 'private_or_ninth_used': False,
            'plaintext_or_semantics_recovered': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = controls()
    source = Path(__file__).read_bytes()
    result['source'] = {'path': __file__, 'sha256': hashlib.sha256(source).hexdigest(), 'size_bytes': len(source)}
    blob = (json.dumps(result, indent=2) + '\n').encode('utf-8')
    with args.output.open('xb') as stream:
        stream.write(blob)
    print(json.dumps({'status': result['status'], 'cases': result['exhaustive_cases'],
                      'endpoint_partitions': result['literal_endpoint_partition_candidates'],
                      'result_sha256': hashlib.sha256(blob).hexdigest(), 'result_bytes': len(blob)}, sort_keys=True))


if __name__ == '__main__':
    main()
