"""Connected adjacency graph constrains every fixed-width overlap codebook.

No language assumption. Injective label-to-word map, width w, overlap r.
If the head/tail bipartite graph is connected, every boundary character is
label-independent. For N>1: 2r>=w is impossible; otherwise N<=K**(w-2r).
The latter bound is attainable by constant boundaries and distinct middles.
"""
import argparse
import hashlib
import itertools
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MENU = {
    'model': 'Shared stationary injective label-to-word map, fixed width w and fixed suffix/prefix overlap r, 1<=r<w; one arbitrary character alphabet of size K. Separate bodies, no boundary joins.',
    'theorem': 'Connected bipartite adjacency graph on all 2N head/tail vertices implies identical codewords if 2r>=w. Otherwise the exact minimum K is the least integer with K**(w-2r)>=N.',
    'controls': 'All 16 directed graphs on two labels; all connected ones, w2..5, every r1..w-1, K1/2 by literal injective word enumeration. Two connected three-label graphs (tree/full), w2..4, every r, K1/2. Disconnected counterexample and explicit boundary/middle constructions.',
    'illustrations': [[2,1],[3,1],[3,2],[4,1],[5,2],[6,3],[8,3],[9,4],[12,1],[12,6]],
    'actual_scope': 'Pooled isolated first-eight body_rows, unchanged token order and omitted initial markers; no ninth.',
    'decision': 'Apply the all-width theorem only after all head/tail vertices are connected. A disconnected graph is UNKNOWN for this theorem, never exclusion.',
    'randomness': 'None; exhaustive bounded controls and deterministic graph traversal.',
}


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def save(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')


def components(labels, edges):
    vertices = [(side, c) for side in ('H', 'T') for c in labels]
    neighbours = {v: [] for v in vertices}
    for c, d in sorted(set(edges)):
        neighbours['H', c].append(('T', d))
        neighbours['T', d].append(('H', c))
    unseen = set(vertices)
    groups, forest = [], []
    for start in vertices:
        if start not in unseen:
            continue
        unseen.remove(start)
        group, queue = [start], [start]
        for vertex in queue:
            for other in neighbours[vertex]:
                if other in unseen:
                    unseen.remove(other)
                    group.append(other)
                    queue.append(other)
                    h, t = (vertex, other) if vertex[0] == 'H' else (other, vertex)
                    forest.append([h[1], t[1]])
        groups.append(group)
    return groups, forest


def minimum_alphabet(n, w, r):
    if not 1 <= r < w or n < 2:
        raise ValueError('the theorem requires N>=2, 1<=r<w')
    middle = w - 2*r
    if middle <= 0:
        return None
    k = 1
    while k**middle < n:
        k += 1
    return k


def literal_exists(n, edges, w, r, k):
    words = list(itertools.product(range(k), repeat=w))
    return any(all(assignment[a][-r:] == assignment[b][:r] for a, b in edges)
               for assignment in itertools.permutations(words, n))


def controls():
    cases, connected_two = [], 0
    pairs = list(itertools.product(range(2), repeat=2))
    menus = []
    for mask in range(16):
        edges = [e for i, e in enumerate(pairs) if mask & (1 << i)]
        if len(components(range(2), edges)[0]) == 1:
            connected_two += 1
            menus.append((2, edges, 5))
    menus.extend([(3, [(0,0),(0,1),(0,2),(1,0),(2,0)], 4),
                  (3, list(itertools.product(range(3), repeat=2)), 4)])
    for n, edges, max_w in menus:
        if len(components(range(n), edges)[0]) != 1:
            raise ValueError('control graph is disconnected')
        for w in range(2, max_w+1):
            for r in range(1, w):
                bound = minimum_alphabet(n, w, r)
                for k in (1, 2):
                    truth = literal_exists(n, edges, w, r, k)
                    prediction = bound is not None and k >= bound
                    if truth != prediction:
                        raise ValueError(('theorem mismatch', n, edges, w, r, k))
                    cases.append({'n':n, 'edges':edges, 'w':w, 'r':r, 'k':k, 'exists':truth})
    disconnected = [(0,1),(1,0)]
    if len(components(range(2), disconnected)[0]) != 2 or not literal_exists(2, disconnected, 2, 1, 2):
        raise ValueError('disconnected exception control')
    construction_checks = 0
    for n in (2, 3, 27, 83):
        for w in range(3, 13):
            for r in range(1, (w-1)//2+1):
                k = minimum_alphabet(n, w, r)
                m = w-2*r
                # First N base-K words; no large K**m list is materialized.
                words = []
                for number in range(n):
                    digits = [0]*m
                    for j in range(m-1, -1, -1):
                        digits[j], number = number % k, number // k
                    words.append((0,)*r + tuple(digits) + (0,)*r)
                if len(set(words)) != n or any(a[-r:] != b[:r] for a in words for b in words):
                    raise ValueError('attaining construction failed')
                construction_checks += 1
    return {'status':'PASS','connected_two_graphs':connected_two,
            'literal_cases':len(cases),'cases':cases,
            'attaining_constructions':construction_checks,
            'disconnected_exception_verified':True,'eye_input_read':False}


def actual(expected):
    path = ROOT / 'scratch/luna_first_eight_input_v1.json'
    raw = path.read_bytes()
    if sha(raw) != expected:
        raise ValueError('isolated input identity')
    rows = json.loads(raw)['body_rows']
    if len(rows) != 8 or sum(len(row) for _, row in rows) != 914:
        raise ValueError('isolated input shape')
    labels = sorted({c for _, row in rows for c in row})
    if labels != list(range(83)):
        raise ValueError('isolated label set')
    witnesses = {}
    for name, row in rows:
        for i, (a,b) in enumerate(zip(row,row[1:])):
            witnesses.setdefault((a,b), {'body':name,'position':i,'labels':[a,b]})
    groups, forest = components(labels, witnesses)
    connected = len(groups) == 1
    examples = [{'width':w,'overlap':r,'free_middle_characters':max(0,w-2*r),
                 'minimum_alphabet_size':minimum_alphabet(len(labels),w,r),
                 'injective_codebook_impossible':2*r>=w}
                for w,r in MENU['illustrations']] if connected else []
    return {'status':'CONNECTED_THEOREM_APPLIES' if connected else 'UNKNOWN_DISCONNECTED',
            'input_sha256':sha(raw),'labels':len(labels),'vertices':2*len(labels),
            'observed_adjacencies':sum(len(row)-1 for _,row in rows),
            'distinct_adjacencies':len(witnesses),'component_sizes':list(map(len,groups)),
            'spanning_forest_certificate':[witnesses[tuple(edge)] for edge in forest],
            'illustrations':examples,'eye_solution':False,
            'limits':'Generalizes prior fixed-overlap results. Does not exclude noninjective maps, variable widths/overlaps, transposed streams or other cipher mechanisms. First eight extensively reused; no statistical significance or ninth validation claimed.'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=('controls','actual'))
    parser.add_argument('--output', required=True)
    parser.add_argument('--controls')
    args = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError('optimized assertions forbidden')
    marker = {'mode':args.mode,'source_sha256':sha(Path(__file__).read_bytes()),'menu':MENU}
    if args.mode == 'actual':
        control_path = ROOT / args.controls
        record = json.loads(control_path.read_text(encoding='utf-8'))
        if record['status'] != 'PASS':
            raise ValueError('controls did not pass')
        brief = (ROOT/'scratch/luna_breadth_brief_v3.md').read_text(encoding='utf-8-sig')
        marker['input_expected_sha256'] = re.search(r'^SHA256: ([0-9a-f]{64})$',brief,re.M).group(1)
        marker['control_result_sha256'] = sha(control_path.read_bytes())
    out = (ROOT/args.output).resolve()
    out.relative_to(ROOT)
    out.mkdir(parents=True, exist_ok=False)
    save(out/'STARTED.json', marker)
    result = controls() if args.mode == 'controls' else actual(marker['input_expected_sha256'])
    save(out/'result.json', result)
    save(out/'COMPLETION.json', {'status':result['status'],'result_sha256':sha((out/'result.json').read_bytes()),
                               'source_sha256':marker['source_sha256']})
    print(json.dumps({k:v for k,v in result.items() if k not in ('cases','spanning_forest_certificate')}))


if __name__ == '__main__':
    main()
