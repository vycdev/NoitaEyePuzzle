from fractions import Fraction as F
import hashlib, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCALE = 2

def main():
    started = json.loads((HERE / 'STARTED.json').read_text(encoding='utf-8'))
    if hashlib.sha256(Path(__file__).read_bytes()).hexdigest() != started['source_sha256']:
        raise ValueError('source changed after STARTED')
    # f(I)=I^2/(I+2M); tangent at x0=1 for M=1, evaluated at I=1.
    x0 = F(1); overlap = F(1); incidence = F(1)
    den = x0 + 2 * overlap
    alpha = x0 * (x0 + 4 * overlap) / den**2
    beta = -2 * overlap * x0**2 / den**2
    exact_tangent = alpha * incidence + beta
    scaled_floor_numerator = (SCALE * exact_tangent).numerator // (SCALE * exact_tangent).denominator
    rounded_lower_bound = F(scaled_floor_numerator, SCALE)
    assert alpha == F(5, 9) and beta == F(-2, 9)
    assert exact_tangent == F(1, 3)
    assert rounded_lower_bound == F(0) < exact_tangent
    # A sum of individually floored edges cannot exceed the exact sum.
    edges = [F(1, 3), F(7, 6), F(-1, 3)]
    floors = [F((SCALE * x).numerator // (SCALE * x).denominator, SCALE) for x in edges]
    assert sum(floors, F(0)) <= sum(edges, F(0))
    result = {'status': 'PASS_FORCED_FRACTIONAL_ROUND_DOWN', 'scale': SCALE,
              'M': str(overlap), 'x0': str(x0), 'I': str(incidence),
              'tangent_alpha': str(alpha), 'tangent_beta': str(beta),
              'exact_edge': str(exact_tangent), 'floored_edge': str(rounded_lower_bound),
              'edge_sum_exact': str(sum(edges, F(0))),
              'edge_sum_floored': str(sum(floors, F(0))),
              'interpretation': 'Flooring each scaled rational edge never rounds above that edge; summing floors preserves a lower bound.'}
    raw = (json.dumps(result, indent=2) + '\n').encode()
    (HERE / 'result.json').write_bytes(raw)
    (HERE / 'COMPLETION.json').write_text(json.dumps({'status': result['status'],
        'source_sha256': started['source_sha256'], 'result_sha256': hashlib.sha256(raw).hexdigest()}, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result))

if __name__ == '__main__': main()
