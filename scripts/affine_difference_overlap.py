"""All-window-length overlap certificates for affine F101 state differences."""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / 'results/coordinate_order_eye_v1/REPRESENTATION.json'
INPUT_SHA = '45128c58c7477f781d61b632fe66d7f71876fa3b5321947d2fb0ae03694b9dd3'
PROTOCOL = ROOT / 'results/affine_difference_inventory_v1/OVERLAP_PROTOCOL.json'
LABELS = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4']
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]
PRIME = 101


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def integrated(cipher, bias):
    out = []
    total = 0
    for c in cipher:
        total = (total + c - bias) % PRIME
        out.append(total)
    return out


def graph_check(streams):
    labels = sorted({c for stream in streams for c in stream})
    # Even is left/suffix; odd is right/prefix. Include isolated side copies.
    node = {(c, side): 2*i + side for i, c in enumerate(labels) for side in (0, 1)}
    parent = list(range(2 * len(labels)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for stream in streams:
        for u, v in zip(stream, stream[1:]):
            a, b = find(node[u, 0]), find(node[v, 1])
            parent[max(a, b)] = min(a, b)
    components = {key: find(index) for key, index in node.items()}
    seen = {}
    collision = None
    for c in labels:
        signature = (components[c, 0], components[c, 1])
        if signature in seen:
            collision = [seen[signature], c]
            break
        seen[signature] = c
    if collision is None:
        pairs = {c: (components[c, 1], components[c, 0]) for c in labels}
        assert len(set(pairs.values())) == len(labels)
        assert all(pairs[u][1] == pairs[v][0]
                   for stream in streams for u, v in zip(stream, stream[1:]))
    return {'states': len(labels), 'components': len(set(components.values())),
            'collision': collision}


def equality_partitions(size):
    """All abstract character equality patterns; no graph algorithm used."""
    if size == 0:
        yield ()
        return

    def extend(prefix, maximum):
        if len(prefix) == size:
            yield tuple(prefix)
        else:
            for value in range(maximum + 2):
                yield from extend(prefix + [value], max(maximum, value))

    yield from extend([0], 0)


def brute_bigram_possible(stream):
    labels = sorted(set(stream))
    index = {c: i for i, c in enumerate(labels)}
    for pattern in equality_partitions(2 * len(labels)):
        tuples = {c: pattern[2*i:2*i+2] for c, i in index.items()}
        if len(set(tuples.values())) != len(labels):
            continue
        if all(tuples[u][1] == tuples[v][0] for u, v in zip(stream, stream[1:])):
            return True
    return False


def controls():
    words = 0
    positives = negatives = 0
    for size in range(1, 6):
        for word in itertools.product(range(3), repeat=size):
            survives = graph_check([word])['collision'] is None
            assert survives == brute_bigram_possible(word)
            words += 1
            positives += survives
            negatives += not survives
    # All directed nonloop edges of a triangle; several separately bounded paths.
    triangle = [[0, 1], [1, 0], [0, 2], [2, 0], [1, 2], [2, 1]]
    assert graph_check(triangle)['collision'] is not None
    assert graph_check([[0], [1]])['collision'] is None
    assert graph_check([[0, 0, 0]])['collision'] is None
    assert graph_check([[0, 1]])['collision'] is None
    rng = random.Random(2026100804)
    plants = state_events = 0
    for width in range(2, 9):
        for case in range(8):
            text = [rng.randrange(2 + case) for _ in range(60 + width - 1)]
            tuples = [tuple(text[i:i+width]) for i in range(60)]
            codebook = dict(zip(sorted(set(tuples)), rng.sample(range(PRIME), len(set(tuples)))))
            values = [codebook[t] for t in tuples]
            initial, scale, bias = rng.randrange(PRIME), rng.randrange(1, PRIME), rng.randrange(PRIME)
            previous, cipher = initial, []
            for value in values:
                cipher.append((scale * (value - previous) + bias) % PRIME)
                previous = value
            observed = integrated(cipher, bias)
            assert observed == [(scale * (v - initial)) % PRIME for v in values]
            assert graph_check([observed])['collision'] is None
            assert graph_check([[(17 * v + 19) % PRIME for v in observed]])['collision'] is None
            plants += 1
            state_events += len(observed)
    return {'exhaustive_three_state_words_through_length5': words,
            'independent_equality_partition_oracle': {'possible': positives, 'impossible': negatives},
            'sliding_window_plants': plants, 'window_lengths': list(range(2, 9)),
            'plant_state_events': state_events, 'affine_state_relabeling_checked': True,
            'loops_isolated_sides_body_boundaries_triangle_checked': True,
            'scope': 'Visible-state property controls, not unknown-key recovery or all-L enumeration.'}


def run():
    protocol = json.loads(PROTOCOL.read_text(encoding='utf-8'))
    assert protocol['source_sha256'] == sha(Path(__file__))
    checked = controls()
    assert sha(INPUT) == INPUT_SHA
    packet = json.loads(INPUT.read_text(encoding='utf-8'))
    rows = packet['body_rows']
    assert len(rows) == 8 and all(len(row) == 2 for row in rows)
    assert [row[0] for row in rows] == LABELS
    assert [len(row[1]) for row in rows] == LENGTHS
    assert all(type(c) is int and 0 <= c < 83 for _, stream in rows for c in stream)
    by_body = []
    for label, body in rows:
        checks = [graph_check([integrated(body, b)]) for b in range(PRIME)]
        by_body.append({'message': label, 'offset_checks_0_through100': checks,
                        'surviving_offsets': [b for b, c in enumerate(checks) if c['collision'] is None]})
    shared_bias = sorted(set.intersection(*(set(row['surviving_offsets']) for row in by_body)))
    pooled = [graph_check([integrated(body, b) for _, body in rows]) for b in range(PRIME)]
    rejecting_bodies = [row['message'] for row in by_body if not row['surviving_offsets']]
    pooled_offsets = [b for b, c in enumerate(pooled) if c['collision'] is None]
    return {
        'status': 'COMPLETED_ALL_LENGTH_NECESSARY_TESTS',
        'model_statuses': {
            'independent_body_parameters': 'REJECTED' if rejecting_bodies else 'NOT_REJECTED',
            'common_offset_independent_embeddings': 'REJECTED' if not shared_bias else 'NOT_REJECTED',
            'common_scale_offset_reset_mapping': 'REJECTED' if not pooled_offsets else 'NOT_REJECTED'},
        'source_sha256': sha(Path(__file__)), 'protocol_sha256': sha(PROTOCOL),
        'input_path': INPUT.relative_to(ROOT).as_posix(), 'input_sha256': INPUT_SHA,
        'controls': checked, 'by_body': by_body,
        'bodies_rejecting_all_offsets': rejecting_bodies,
        'shared_offset_survivors_with_independent_embeddings': shared_bias,
        'common_scale_offset_reset_pooled_checks_0_through100': pooled,
        'common_scale_offset_reset_pooled_survivors': pooled_offsets,
        'survivor_meaning': 'Only offsets not rejected by this necessary graph test. They do not establish a shared decoder, coherent plaintext, or a longer-window embedding.',
        'quantifiers': 'Every fixed sliding-window length L>=2, every underlying alphabet, arbitrary injective tuple-to-F101 mappings, all nonzero scales, all offsets and seeds. Bodywise rejection allows independent parameters per body; pooling requires common scale, offset, reset and mapping.',
        'framing': 'Complete first-eight marker-omitted bodies; one output per one-position window advance; initial pre-output state unrestricted. No transitions across body boundaries.',
        'limits': 'Reused data, no ninth analysis. Nonoverlapping or variable-length tokens, noninjective state codes, nonlinear output relabeling, additional hidden state and within-body resets are outside this theorem. Not a plaintext/key recovery or a general mod101 exclusion.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--controls-only', action='store_true')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if not args.controls_only and args.output is None:
        parser.error('--output required for actual input')
    if args.output is not None and args.output.exists():
        parser.error('refusing to overwrite existing evidence')
    result = controls() if args.controls_only else run()
    if args.output is not None:
        with args.output.open('x', encoding='utf-8', newline='\n') as stream:
            json.dump(result, stream, indent=2)
            stream.write('\n')
    if args.controls_only:
        print(json.dumps(result, indent=2))
    else:
        print(json.dumps({k: result[k] for k in ['status', 'model_statuses', 'bodies_rejecting_all_offsets',
            'shared_offset_survivors_with_independent_embeddings',
            'common_scale_offset_reset_pooled_survivors']}, indent=2))
