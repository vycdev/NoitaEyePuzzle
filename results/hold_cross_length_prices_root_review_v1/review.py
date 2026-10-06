"""Source proof review and direct base-permutation oracle for two synthetic witnesses."""
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
WORKER = ROOT / 'results/hold_cross_length_prices_design_v1/tangent_v1/attempt_04/tangent_control.py'
EXPECTED = 'e8cc241d9d6e26b614c1580ca339f31b7590a9080653531b5aa5c2e346becc7b'
CASES = [
    ({0: {1, 6}, 1: {9}, 2: {3, 5, 7}, 3: set()}, (Fraction(0), Fraction(-1, 2))),
    ({0: {4, 5}, 1: {0, 2, 10}, 2: set(), 3: {0}}, (Fraction(-1, 2), Fraction(0))),
]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write_new(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')


def all_bases(times):
    labels = sorted(times)
    candidates = []
    for permutation in itertools.permutations(labels):
        required = set()
        for label, events in times.items():
            for t in events:
                point = label
                for _ in range(t):
                    point = permutation[point]
                required.add(point)
        candidates.append({'base': permutation, 'support': sorted(required)})
    return min(len(row['support']) for row in candidates), candidates


def main():
    worker_sha = sha(WORKER.read_bytes())
    if worker_sha != EXPECTED:
        raise ValueError('Frozen worker source changed')
    write_new('STARTED.json', {'started_utc': datetime.now(timezone.utc).isoformat(),
        'source_sha256': sha(Path(__file__).read_bytes()), 'worker_sha256': worker_sha,
        'actual_input_access': False,
        'menu': 'Two previously disclosed synthetic strict witnesses; enumerate all24 base permutations independently, reproduce exact-rational tangent bound, test tangent inequality on I,x0=0..15 and M=0..15.'})
    spec = importlib.util.spec_from_file_location('reviewed_price_bound', WORKER)
    worker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(worker)
    group = worker.load(worker.GROUP_PATH, 'price_review_groups', worker.GROUP_SHA)
    scalar_checks = 0
    for M in range(16):
        for x0 in range(16):
            alpha, beta = worker.alpha_beta(Fraction(x0), M)
            for incidence in range(16):
                function = Fraction(incidence * incidence, incidence + 2*M) if incidence + 2*M else Fraction(0)
                if alpha * incidence + beta > function:
                    raise ValueError('Tangent inequality failed')
                scalar_checks += 1
    rows = []
    for times, prices in CASES:
        exact, bases = all_bases(times)
        old = group.evaluate(times, 2)['grouped_bound']
        bound, fractional, _ = worker.priced_bound(times, 2, prices, group)
        if (old, bound, exact) != (2, 3, 3) or any(bound > len(row['support']) for row in bases):
            raise ValueError('Direct full base oracle disagrees')
        rows.append({'times': {str(x): sorted(v) for x, v in times.items()},
            'prices': list(map(str, prices)), 'unpriced': old, 'priced': bound,
            'rational_before_ceiling': str(fractional), 'direct_exact': exact, 'all_bases': bases})
    result = {'status': 'PASS_SOURCE_PROOF_AND_TWO_DIRECT_ORACLES', 'actual_input_access': False,
        'scalar_tangent_checks': scalar_checks, 'cases': rows,
        'proof': [
            'For any fixed group, the existing Mupper bounds pair intersections for every feasible selected filler set, even though its pair maxima need not be jointly attainable.',
            'For M>=0 and I>=0, f(I)=I^2/(I+2M) is convex; the stated rational derivative/intercept are a lower tangent. M=I=0 extends continuously with f(0)=0.',
            'For an actual filler subset F of size m, group support minus sum_F lambda is at least alpha*IH+beta+sum_F(alpha*s_y-lambda_y), which is at least the m-smallest-coefficients minimum.',
            'The existing integer group floor minus the m-largest price sum is another valid lower bound on the same priced group objective. Their maximum remains valid; no concavity of that maximum is required.',
            'Every actual cycle partition supplies a path in the once-per-length dynamic program. Each designated label appears once and the total filler count is |U|. Relaxing filler identities between groups can only lower its objective.',
            'An actual complete assignment uses each filler once. Adding total sum_U lambda cancels its price subtraction, so the minimum fractional path plus that sum is a lower bound on actual integer support. Rounding up only after summation is valid.'
        ],
        'limitations': 'This is a source/mathematical review plus two independent n4 base-permutation oracles, not an independent implementation of the full priced DP. Both strict examples contain an empty time set. Actual normalized frames observe all82 labels; nonempty and full-size known-key capability remains untested.'}
    write_new('result.json', result)
    write_new('COMPLETION.json', {'status': result['status'],
        'source_sha256': sha(Path(__file__).read_bytes()), 'worker_sha256': worker_sha,
        'result_sha256': sha((OUT / 'result.json').read_bytes()),
        'direct_base_permutations': 48, 'scalar_tangent_checks': scalar_checks,
        'actual_input_access': False})
    print(json.dumps({'status': result['status'], 'permutations': 48, 'scalar_checks': scalar_checks}))


if __name__ == '__main__':
    main()
