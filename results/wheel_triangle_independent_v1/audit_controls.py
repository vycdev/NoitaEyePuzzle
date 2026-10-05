import hashlib, itertools, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'scripts/wheel_triangle_obstruction.py'
CONTROLS = ROOT / 'results/wheel_triangle_controls_v1/result.json'
EXPECTED_SOURCE_SHA256 = '86293dd935fa168a3bf335752a145245f681127f9995c0dc91d556a2ff969fcd'
M = 83
Q = {0, *range(33, 59)}


def feasible(n, edges):
    # Literal independent injection oracle, fixing x[0]=0 by translation.
    if n == 1:
        assignments = [(0,)]
    else:
        assignments = ((0, *tail) for tail in itertools.permutations(range(1, M), n - 1))
    for x in assignments:
        if all((x[v] - x[u]) % M in Q for u, v in edges):
            return True
    return False


def direct_certificate(edges):
    # Directly enumerate the forbidden subgraphs, without importing the candidate.
    E = set(map(tuple, edges))
    vertices = {v for e in E for v in e}
    forward_count = reverse_count = 0
    for u in vertices:
        for v in vertices:
            if u >= v or (u, v) not in E or (v, u) not in E:
                continue
            fw = [w for w in vertices - {u, v} if (v, w) in E and (w, u) in E]
            rv = [w for w in vertices - {u, v} if (u, w) in E and (w, v) in E]
            forward_count += len(fw)
            reverse_count += len(rv)
            if len(fw) >= 2 or len(rv) >= 2 or (fw and rv):
                return True, forward_count, reverse_count
    return False, forward_count, reverse_count


def main():
    raw = CONTROLS.read_bytes()
    controls = json.loads(raw)
    src_sha = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    assert src_sha == EXPECTED_SOURCE_SHA256
    assert controls['status'] == 'PASS' and controls['source_sha256'] == src_sha
    assert len(controls['tiny_graphs']) == 69
    tiny_checked = 0
    by_n = {1: 0, 2: 0, 3: 0}
    for item in controls['tiny_graphs']:
        n, mask = item['vertices'], item['mask']
        arcs = [(u, v) for u in range(n) for v in range(n) if u != v]
        edges = [edge for bit, edge in enumerate(arcs) if mask >> bit & 1]
        exact = feasible(n, edges)
        detected, _, _ = direct_certificate(edges)
        assert exact == item['exact_feasible'], (n, mask, 'feasibility mismatch')
        assert detected == item['rejected'], (n, mask, 'certificate mismatch')
        assert not (exact and detected), (n, mask, 'false rejection')
        tiny_checked += 1
        by_n[n] += 1

    motif_results = []
    for item in controls['negative_motifs']:
        edges = item['edges']
        assert not feasible(item['vertices'], edges), item['name']
        detected, _, _ = direct_certificate(edges)
        assert detected and item['detected'] and item['exact_infeasible']
        motif_results.append(item['name'])
    positive_results = []
    for item in controls['triangle_positives']:
        x, name = item['coordinates'], item['name']
        if name == 'forward':
            edges = [(0, 1), (1, 0), (1, 2), (2, 0)]
        else:
            edges = [(0, 1), (1, 0), (0, 2), (2, 1)]
        assert len(set(x)) == 3 and all((x[v]-x[u]) % M in Q for u, v in edges)
        assert not direct_certificate(edges)[0]
        positive_results.append(name)

    plant_results = []
    for plant in controls['matched_size_plants']:
        x = plant['coordinates']
        rows = plant['body_rows']
        assert len(x) == M and len(set(x)) == M
        assert len(rows) == 8 and sum(len(body) for _, body in rows) == 914
        all_edges = set()
        for _, body in rows:
            assert all(type(v) is int and 0 <= v < M for v in body)
            for u, v in zip(body, body[1:]):
                assert (x[v] - x[u]) % M in Q
                all_edges.add((u, v))
        assert not direct_certificate(all_edges)[0]
        plant_results.append({'seed': plant['seed'], 'events': 914, 'edges': len(all_edges)})
    assert len(plant_results) == 16
    result = {
        'status': 'PASS',
        'producer_source_sha256': src_sha,
        'controls_sha256': hashlib.sha256(raw).hexdigest(),
        'scope': 'Synthetic controls only; no actual input read or tested.',
        'checks': {
            'tiny_graphs_independently_replayed': tiny_checked,
            'tiny_graphs_by_n': by_n,
            'negative_motifs_bruteforce_infeasible_and_detected': motif_results,
            'valid_triangle_positives': positive_results,
            'full_size_plants_independently_validated': plant_results,
        },
        'limits': 'Valid graph survival is necessary only; it does not establish a full message interpretation. No claim about actual graph motif presence.'
    }
    (Path(__file__).parent / 'review.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'status': result['status'], 'tiny': tiny_checked, 'motifs': len(motif_results), 'plants': len(plant_results)}))

if __name__ == '__main__':
    main()
