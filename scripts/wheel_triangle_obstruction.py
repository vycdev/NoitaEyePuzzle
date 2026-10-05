"""Sound local obstruction for a fixed-step hidden wheel; no plaintext assumptions."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path
import random
import re

ROOT = Path(__file__).resolve().parents[1]
MODULUS = 83
STEPS = frozenset({0, *range(33, 59)})
SEEDS = tuple(range(202610050, 202610066))
LENGTHS = (115, 115, 114, 114, 114, 114, 114, 114)
INPUT = ROOT / 'scratch/luna_first_eight_input_v1.json'
BRIEF = ROOT / 'scratch/luna_breadth_brief_v3.md'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def write_new(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(value, handle, indent=2)
        handle.write('\n')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def detect(edges):
    """Return one exact graph certificate per violating mutual anchor pair."""
    edges = set(edges)
    vertices = {v for edge in edges for v in edge}
    out = {v: set() for v in vertices}
    inc = {v: set() for v in vertices}
    for u, v in edges:
        out[u].add(v)
        inc[v].add(u)
    certificates = []
    mutual_count = 0
    for u, v in sorted(edges):
        if u >= v or (v, u) not in edges:
            continue
        mutual_count += 1
        forward = sorted((out[v] & inc[u]) - {u, v})
        reverse = sorted((out[u] & inc[v]) - {u, v})
        used = {(u, v), (v, u)}
        if len(forward) >= 2:
            kind = 'two_forward_witnesses'
            witnesses = forward[:2]
            used.update((a, b) for w in witnesses for a, b in ((v, w), (w, u)))
        elif len(reverse) >= 2:
            kind = 'two_reverse_witnesses'
            witnesses = reverse[:2]
            used.update((a, b) for w in witnesses for a, b in ((u, w), (w, v)))
        elif forward and reverse:
            kind = 'both_orientations'
            witnesses = [forward[0], reverse[0]]
            used.update(((v, witnesses[0]), (witnesses[0], u),
                         (u, witnesses[1]), (witnesses[1], v)))
        else:
            continue
        certificates.append({'kind': kind, 'anchors': [u, v],
                             'witnesses': witnesses, 'edges': sorted(used),
                             'forward_count': len(forward), 'reverse_count': len(reverse)})
    return {'mutual_anchor_pairs': mutual_count, 'certificates': certificates,
            'outcome': 'EXCLUDED_FIXED_Q' if certificates else 'NECESSARY_TEST_SURVIVES'}


def exact_embedding(n, edges):
    # Used only for tiny synthetic controls. Fixing one coordinate is translation.
    for tail in itertools.permutations(range(1, MODULUS), n - 1):
        coordinates = (0, *tail)
        if all((coordinates[v] - coordinates[u]) % MODULUS in STEPS for u, v in edges):
            return coordinates
    return None


def make_graph(rows):
    provenance = {}
    for name, body in rows:
        for index, pair in enumerate(zip(body, body[1:])):
            provenance.setdefault(pair, {'body': name, 'from_index': index, 'to_index': index + 1})
    return set(provenance), provenance


def controls():
    exhaustive = []
    for n in range(1, 4):
        arcs = [(u, v) for u in range(n) for v in range(n) if u != v]
        for mask in range(1 << len(arcs)):
            edges = {edge for bit, edge in enumerate(arcs) if mask >> bit & 1}
            found = detect(edges)
            exact = exact_embedding(n, edges)
            require(not (exact is not None and found['certificates']), 'False rejection on tiny graph')
            exhaustive.append({'vertices': n, 'mask': mask, 'exact_feasible': exact is not None,
                               'rejected': bool(found['certificates'])})
    motifs = [
        ('two_forward', {(0, 1), (1, 0), (1, 2), (2, 0), (1, 3), (3, 0)}, 4),
        ('two_reverse', {(0, 1), (1, 0), (0, 2), (2, 1), (0, 3), (3, 1)}, 4),
        ('both_distinct', {(0, 1), (1, 0), (1, 2), (2, 0), (0, 3), (3, 1)}, 4),
        ('both_same', {(0, 1), (1, 0), (1, 2), (2, 0), (0, 2), (2, 1)}, 3),
    ]
    negatives = []
    for name, edges, n in motifs:
        result = detect(edges)
        require(result['certificates'] and exact_embedding(n, edges) is None,
                'Negative motif failed independent literal embedding oracle')
        negatives.append({'name': name, 'edges': sorted(edges), 'vertices': n,
                          'exact_infeasible': True, 'detected': True})
    # A single triangle and its mutual anchor edge are valid at these coordinates.
    triangle_positives = []
    for name, x, edges in [
        ('forward', (0, 50, 25), {(0, 1), (1, 0), (1, 2), (2, 0)}),
        ('reverse', (0, 33, 58), {(0, 1), (1, 0), (0, 2), (2, 1)}),
    ]:
        require(all((x[v] - x[u]) % MODULUS in STEPS for u, v in edges), 'Invalid triangle positive')
        require(not detect(edges)['certificates'], 'Rejected valid triangle')
        triangle_positives.append({'name': name, 'coordinates': x, 'survives': True})
    plants = []
    for seed in SEEDS:
        rng = random.Random(seed)
        coordinates = list(range(MODULUS))
        rng.shuffle(coordinates)
        inverse = {x: label for label, x in enumerate(coordinates)}
        rows = []
        for i, length in enumerate(LENGTHS):
            state = rng.randrange(MODULUS)
            body = [inverse[state]]
            for _ in range(length - 1):
                state = (state + rng.choice(sorted(STEPS))) % MODULUS
                body.append(inverse[state])
            rows.append([str(i), body])
        edges, _ = make_graph(rows)
        require(all((coordinates[v]-coordinates[u]) % MODULUS in STEPS for u, v in edges),
                'Invalid planted mapping')
        result = detect(edges)
        require(not result['certificates'], 'False rejection on full-size plant')
        plants.append({'seed': seed, 'labels': len({v for _, body in rows for v in body}),
                       'events': sum(len(body) for _, body in rows), 'edges': len(edges),
                       'mutual_pairs': result['mutual_anchor_pairs'], 'survives': True,
                       'coordinates': coordinates, 'body_rows': rows})
    return {'status': 'PASS', 'scope': 'Synthetic only', 'tiny_graphs': exhaustive,
            'negative_motifs': negatives, 'triangle_positives': triangle_positives,
            'matched_size_plants': plants}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['controls', 'actual'])
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--controls', type=Path)
    parser.add_argument('--review', type=Path)
    args = parser.parse_args()
    expected = None
    if args.mode == 'actual':
        require(args.controls is not None and args.review is not None, 'Controls and independent review required')
        match = re.search(r'^SHA256:\s*([0-9a-f]{64})\s*$', BRIEF.read_text(encoding='utf-8'), re.M)
        require(match is not None, 'Literal brief digest missing')
        expected = match.group(1)
    args.output.mkdir(parents=True, exist_ok=False)
    source_sha = digest(Path(__file__).read_bytes())
    write_new(args.output / 'STARTED.json', {
        'mode': args.mode, 'started_utc': datetime.now(timezone.utc).isoformat(),
        'source_sha256': source_sha, 'modulus': MODULUS, 'steps': sorted(STEPS),
        'model': 'One shared injective coordinate map, arbitrary per-body starts; no equal-plaintext assumptions.',
        'criterion': 'Any certified small motif contradicts this fixed step set only; absence is inconclusive.',
        'seeds': SEEDS, 'plant_lengths': LENGTHS, 'tiny_menu': 'All loop-free graphs n=1..3 at modulus83; four listed negative motifs',
        'input': str(INPUT) if expected else None, 'expected_input_sha256': expected,
        'controls': str(args.controls) if args.controls else None,
        'review': str(args.review) if args.review else None,
        'no_ninth_access': True,
    })
    if args.mode == 'controls':
        result = controls()
    else:
        control_raw = args.controls.read_bytes()
        control = json.loads(control_raw)
        review_raw = args.review.read_bytes()
        review = json.loads(review_raw)
        require(control['status'] == 'PASS' and control['source_sha256'] == source_sha,
                'Control source changed or controls failed')
        require(review['status'] == 'PASS' and review['producer_source_sha256'] == source_sha,
                'Independent review does not approve this source')
        raw = INPUT.read_bytes()
        require(digest(raw) == expected, 'Input digest mismatch')
        rows = json.loads(raw)['body_rows']
        require(len(rows) == 8 and sum(len(body) for _, body in rows) == 914, 'Wrong input dimensions')
        require(all(type(v) is int and 0 <= v < 83 for _, body in rows for v in body), 'Invalid label')
        require(len({name for name, _ in rows}) == 8, 'Body names must be unique')
        edges, provenance = make_graph(rows)
        found = detect(edges)
        for certificate in found['certificates']:
            certificate['edge_provenance'] = [dict(source=u, target=v, **provenance[u, v])
                                              for u, v in certificate['edges']]
        result = {'status': 'PASS', 'scope': 'Reused first eight bodies, initial markers omitted',
                  'input_sha256': expected, 'control_sha256': digest(control_raw),
                  'review_sha256': digest(review_raw), 'bodies': len(rows),
                  'events': 914, 'distinct_edges': len(edges), **found,
                  'limits': 'This excludes only Q={0,33..58} under one shared static injective wheel. No claim about other Q or plaintext.'}
    result['source_sha256'] = source_sha
    write_new(args.output / 'result.json', result)
    write_new(args.output / 'COMPLETION.json', {
        'status': result['status'], 'source_sha256': source_sha,
        'result_sha256': digest((args.output / 'result.json').read_bytes()),
        'finished_utc': datetime.now(timezone.utc).isoformat(),
        'actual_input_access': args.mode == 'actual',
    })
    print(json.dumps({'status': result['status'], 'mode': args.mode,
                      'outcome': result.get('outcome'), 'certificates': len(result.get('certificates', [])),
                      'tiny_graphs': len(result.get('tiny_graphs', [])),
                      'plants': len(result.get('matched_size_plants', [])), 'source_sha256': source_sha}))


if __name__ == '__main__':
    main()
