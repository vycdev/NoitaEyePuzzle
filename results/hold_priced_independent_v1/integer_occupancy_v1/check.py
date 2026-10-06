import hashlib, itertools, json
from pathlib import Path

HERE = Path(__file__).resolve().parent

def check():
    started = json.loads((HERE / 'STARTED.json').read_text(encoding='utf-8'))
    if hashlib.sha256(Path(__file__).read_bytes()).hexdigest() != started['source_sha256']:
        raise ValueError('source changed after STARTED')
    checked = 0
    for support in range(1, 6):
        for occupancy in itertools.product(range(1, 6), repeat=support):
            incidence = sum(occupancy)
            pair_total = sum(v * (v - 1) // 2 for v in occupancy)
            for q in range(1, 6):
                bound_num = 2 * (q * incidence - pair_total)
                bound_den = q * (q + 1)
                assert bound_num <= support * bound_den, (occupancy, q)
            checked += 1
    vector = [3] + [1] * 11
    incidence = sum(vector); pair_total = sum(v * (v - 1) // 2 for v in vector)
    cauchy = -(-(incidence * incidence) // (incidence + 2 * pair_total))
    q1 = 2 * (incidence - pair_total) // 2
    assert (incidence, pair_total, len(vector), cauchy, q1) == (14, 3, 12, 10, 11)
    return {'status': 'PASS_INTEGER_OCCUPANCY_INEQUALITY', 'vectors_checked': checked,
            'q_values': [1, 2, 3, 4, 5], 'strict_example': {'occupancies': vector,
            'I': incidence, 'M': pair_total, 'support': len(vector),
            'ceil_cauchy': cauchy, 'q1_bound': q1},
            'proof': 'For each integer v>=1, C(v,2)-q*v+q(q+1)/2=(v-q)(v-q-1)/2>=0. Sum over the U occupied addresses, then use total pair count <= M to derive U>=2(qI-M)/(q(q+1)).'}

if __name__ == '__main__':
    out = check(); raw = (json.dumps(out, indent=2) + '\n').encode()
    (HERE / 'result.json').write_bytes(raw)
    (HERE / 'COMPLETION.json').write_text(json.dumps({'status': out['status'],
        'source_sha256': json.loads((HERE / 'STARTED.json').read_text())['source_sha256'],
        'result_sha256': hashlib.sha256(raw).hexdigest(), 'vectors_checked': out['vectors_checked']}, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(out))
