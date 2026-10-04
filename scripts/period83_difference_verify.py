"""Exact necessary F83 period-83 bound for a consecutive <=30-rank alphabet."""
import argparse
import hashlib
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / 'results/breadth_first_eight_v1.json'
INPUT_SHA = 'f4a6ab935b5b2265ff66f834e94deba57128d28c5719e953d5bd51a333a077b3'
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119)
P, T, K = 83, 83, 30


def save(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')


def distance(delta, scale):
    d = delta * scale % P
    return min(d, P - d)


def interval_pair_accepts(x, y):
    """Independent direct enumeration of all translated cyclic intervals."""
    return any((x - start) % P < K and (y - start) % P < K for start in range(P))


def fits(seq, scale):
    return all(distance(seq[i + T] - seq[i], scale) < K for i in range(len(seq) - T))


def controls():
    comparisons = 0
    for x in range(P):
        for y in range(P):
            assert (distance(y - x, 1) < K) == interval_pair_accepts(x, y)
            comparisons += 1
    rng = random.Random(860583)
    key = [rng.randrange(P) for _ in range(T)]
    inverse = pow(7, -1, P)
    plants = [[(inverse * rng.randrange(K) + key[i % T]) % P for i in range(n)]
              for n in LENGTHS]
    assert all(fits(seq, 7) and fits(seq, P - 7) for seq in plants)
    boundaries = []
    for delta in (0, 29, 30, 41, 42, 53, 54, 82):
        seq = [0] * (T + 1)
        seq[T] = delta
        got = fits(seq, 1)
        assert got == (delta in (0, 29, 54, 82))
        boundaries.append({'difference': delta, 'accepted': got})
    return {'all_residue_pair_interval_comparisons': comparisons,
            'fixed_seed_planted_bodies': len(plants), 'plant_scale': 7,
            'plant_seed': 860583, 'boundary_controls': boundaries}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=False)
    spec = {
        'source': str(Path(__file__).relative_to(ROOT)),
        'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'input': str(INPUT.relative_to(ROOT)), 'input_sha256': INPUT_SHA,
        'period': T, 'modulus': P, 'plaintext_rank_count': K,
        'scales': list(range(1, 42)), 'negative_scales': 'equivalent under cyclic interval reflection',
        'lengths': LENGTHS, 'seed': 860583,
        'model': 'c[m,t] = inverse(a_m)*p[m,t] + key_m[(t+phase_m) mod83] mod83, p in0..29',
        'relaxation': 'Independent key, scale and phase allowed per body; failure also excludes a shared key/scale.',
        'criterion': 'Every lag83 pair must have scaled cyclic distance <=29 for at least one scale per body.',
        'justification': 'Lengths<166 give at most two entries per phase. Additive key cancels in each lag83 difference. '
                         'Two ranks fit a translated length30 interval iff their cyclic distance is <=29.',
        'direction_scope': 'Forward and full token-order reversal have identical lag83 difference magnitudes; '
                           'arbitrary within-trigram digit reorderings are outside scope.',
        'controls': 'All83x83 residue pairs versus direct translated-interval enumeration;8 fixedseed plants;8 boundaries.',
        'ninth_read': False, 'first_eight_reused': True,
        'decision_scope': 'A pass supplies per-body rank/key compatibility only, not common-key feasibility or natural text.',
    }
    save(args.output_dir / 'STARTED.json', spec)
    checked = controls()
    # STARTED precedes the first actual-data read or hash.
    blob = INPUT.read_bytes()
    if hashlib.sha256(blob).hexdigest() != INPUT_SHA:
        raise ValueError('pinned first-eight projection changed')
    rows = json.loads(blob)['body_rows']
    if tuple(len(b) for _, b in rows) != LENGTHS:
        raise ValueError('input lengths changed')
    output, common = [], set(range(1, 42))
    comparisons = reversal_checks = 0
    for name, seq in rows:
        scores, rejected_witnesses = [], []
        for a in range(1, 42):
            deltas = [distance(seq[i + T] - seq[i], a) for i in range(len(seq) - T)]
            worst = max(deltas, default=0)
            direct = all(interval_pair_accepts(a * seq[i] % P, a * seq[i + T] % P)
                         for i in range(len(seq) - T))
            assert direct == (worst < K)
            assert fits(seq, a) == fits(seq, P - a) == fits(seq[::-1], a)
            comparisons += 1
            reversal_checks += 2
            scores.append(worst)
            if worst >= K:
                i = next(i for i, d in enumerate(deltas) if d >= K)
                rejected_witnesses.append({'scale': a, 'positions_zero_based': [i, i + T],
                                           'scaled_cyclic_distance': deltas[i]})
        survivors = [a for a, worst in enumerate(scores, 1) if worst < K]
        common.intersection_update(survivors)
        output.append({'body': name, 'length': len(seq), 'lag_pairs': len(seq) - T,
                       'minimum_required_rank_count_over_scales': min(scores) + 1,
                       'worst_distance_by_scale': scores, 'surviving_scale_representatives': survivors,
                       'failure_witnesses': rejected_witnesses})
    all_compatible = all(row['surviving_scale_representatives'] for row in output)
    result = {'spec': spec, 'controls': checked, 'bodies': output,
              'actual_direct_interval_comparisons': comparisons,
              'actual_sign_and_reversal_comparisons': reversal_checks,
              'all_bodies_independently_compatible': all_compatible,
              'shared_scale_necessary_survivors': sorted(common),
              'status': 'NECESSARY_CONDITION_PASSED' if all_compatible else 'SCOPED_MODEL_EXCLUDED',
              'eye_solution_status': 'UNSOLVED',
              'limitations': 'Only period83 overF83 with consecutive <=30 plaintext ranks and this reading. '
                             'Nonconsecutive alphabets, other periods, nonlinear rules and other tokenizations remain outside scope.'}
    save(args.output_dir / 'result.json', result)
    print(json.dumps({'status': result['status'], 'body_scale_cases': len(output) * 41,
                      'body_minimum_rank_counts': [b['minimum_required_rank_count_over_scales'] for b in output],
                      'survivors_by_body': [b['surviving_scale_representatives'] for b in output]}))


if __name__ == '__main__':
    main()
