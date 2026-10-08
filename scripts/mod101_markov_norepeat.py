"""Test whether an injective mod101 state potential can guarantee no repeats.

All transition maps are eliminated. A witness consists of two observed edges
with the same output and matching destination/source state.
"""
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
PROTOCOL = ROOT / 'results/affine_difference_inventory_v1/MARKOV_PROTOCOL.json'
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4']
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]
FIELD = 101


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def edge_clash(edges):
    """Edges (source,destination,color). Return first composable equal-color pair."""
    outgoing = {}
    for j, (source, _, color) in enumerate(edges):
        outgoing.setdefault((source, color), j)
    for i, (_, destination, color) in enumerate(edges):
        j = outgoing.get((destination, color))
        if j is not None:
            return [i, j, color, destination]
    return None


def body_check(cipher, bias, field):
    previous = 0
    edges = []
    for color in cipher:
        current = (previous + color - bias) % field
        edges.append((previous, current, color))
        previous = current
    witness = edge_clash(edges)
    if witness is not None:
        i, j, color, state = witness
        assert edges[i][1] == state == edges[j][0]
        assert edges[i][2] == edges[j][2] == color
    return witness


def controls():
    field = 3
    possible_edges = [(u, v, (v-u) % field)
                      for u in range(field) for v in range(field)]
    positive = negative = 0
    for mask in range(1 << len(possible_edges)):
        edges = [edge for i, edge in enumerate(possible_edges) if mask & (1 << i)]
        # Literal enumeration of all legal two-edge paths is an independent oracle.
        repeat_path = any(v == x and c == d for u, v, c in edges for x, y, d in edges)
        assert (edge_clash(edges) is not None) == repeat_path
        negative += repeat_path
        positive += not repeat_path
    assert body_check([1, 2, 3, 1], 0, 5) == [0, 3, 1, 1]
    for color in range(5):
        assert body_check([color], color, 5) == [0, 0, color, 0]
    rng = random.Random(2026100805)
    plants = events = edges_checked = 0
    for case in range(8):
        adjacency = [[] for _ in range(FIELD)]
        # For each nonzero displacement, choose a cycle-independent source set.
        # This forbids two consecutive edges with that same displacement.
        for delta in range(1, FIELD):
            candidates = list(range(FIELD))
            rng.shuffle(candidates)
            sources = set()
            for source in candidates:
                if (source-delta) % FIELD not in sources and (source+delta) % FIELD not in sources:
                    sources.add(source)
            for source in sources:
                adjacency[source].append((source+delta) % FIELD)
        assert all(adjacency)
        graph_edges = [(s, t, (t-s) % FIELD) for s, targets in enumerate(adjacency) for t in targets]
        assert edge_clash(graph_edges) is None
        edges_checked += len(graph_edges)
        bias = rng.randrange(FIELD)
        for body in range(3):
            scale, state = rng.randrange(1, FIELD), rng.randrange(FIELD)
            cipher = []
            for _ in range(120):
                target = rng.choice(adjacency[state])
                cipher.append((scale * (target-state) + bias) % FIELD)
                state = target
            assert all(a != b for a, b in zip(cipher, cipher[1:]))
            assert body_check(cipher, bias, FIELD) is None
            plants += 1
            events += len(cipher)
    return {'all_directed_graphs_on_F3': 512,
            'literal_two_step_oracle': {'repeat_free': positive, 'has_repeat': negative},
            'nonadjacent_observation_negative': [0, 3, 1, 1],
            'self_loop_controls': 5,
            'nonlinear_positive_graphs': 8, 'positive_graph_edges': edges_checked,
            'positive_walks': plants, 'positive_walk_events': events,
            'scope': 'Visible finite-state property controls; arbitrary state-dependent edges, independent scales/seeds. No key-recovery calibration.'}


def run():
    protocol = json.loads(PROTOCOL.read_text(encoding='utf-8'))
    assert protocol['source_sha256'] == sha(Path(__file__))
    checked = controls()
    assert sha(INPUT) == INPUT_SHA
    rows = json.loads(INPUT.read_text(encoding='utf-8'))['body_rows']
    assert len(rows) == 8 and all(len(row) == 2 for row in rows)
    assert [row[0] for row in rows] == NAMES
    assert [len(row[1]) for row in rows] == LENGTHS
    assert all(type(c) is int and 0 <= c < 83 for _, body in rows for c in body)
    results = []
    for name, body in rows:
        witnesses = [body_check(body, b, FIELD) for b in range(FIELD)]
        results.append({'body': name, 'witnesses_by_bias': witnesses,
                        'biases_not_rejected': [b for b, w in enumerate(witnesses) if w is None]})
    common = sorted(set.intersection(*(set(r['biases_not_rejected']) for r in results)))
    rejecting = [r['body'] for r in results if not r['biases_not_rejected']]
    cover = []
    for b in range(FIELD):
        body_index = next((i for i, r in enumerate(results) if r['witnesses_by_bias'][b] is not None), None)
        cover.append(body_index)
    return {'status': 'COMPLETE_SCALAR_MARKOV_STATE_NOREPEAT_TEST',
            'source_sha256': sha(Path(__file__)), 'protocol_sha256': sha(PROTOCOL),
            'input_path': INPUT.relative_to(ROOT).as_posix(), 'input_sha256': INPUT_SHA,
            'controls': checked, 'bodies': results,
            'witness_format': '[incoming event index, outgoing event index, repeated output label, shared normalized state]; null means no observed-edge clash for that bias.',
            'common_bias_not_rejected': common,
            'common_bias_model': 'REJECTED' if not common else 'NOT_REJECTED',
            'first_rejecting_body_index_per_bias': cover,
            'bodies_rejecting_every_bias': rejecting,
            'independent_bias_model': 'REJECTED' if rejecting else 'NOT_REJECTED',
            'model': 'A complete Markov state with an injective potential inF101 emits q*(potential(next)-potential(current))+b, q!=0. Arbitrary transitions and state-dependent legal actions; every legal path must avoid adjacent repeated outputs.',
            'scope': 'Within-body witnesses only: arbitrary initial states, scales and transition maps per body allowed. Shared-b rejection requires one output bias across bodies; separate-b rejection requires one body to rejectall101. All first-eight bodies complete with markers omitted.',
            'limits': 'The universal no-repeat guarantee is an encoder premise, not inferred from this sample. Extra hidden history, time/input grammar not included in state, noninjective potential, nonlinear output remapping or bias changes evade the model. Not a general mod101 or finite-state cipher exclusion, not a heldout/key-recovery run.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--controls-only', action='store_true')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if not args.controls_only and args.output is None:
        parser.error('--output required for actual input')
    if args.output is not None and args.output.exists():
        parser.error('refusing to overwrite evidence')
    result = controls() if args.controls_only else run()
    if args.output is not None:
        with args.output.open('x', encoding='utf-8', newline='\n') as stream:
            json.dump(result, stream, separators=(',', ':'))
            stream.write('\n')
    print(json.dumps(result if args.controls_only else {k: result[k] for k in
        ['status', 'common_bias_model', 'common_bias_not_rejected',
         'independent_bias_model', 'bodies_rejecting_every_bias']}, indent=2))
