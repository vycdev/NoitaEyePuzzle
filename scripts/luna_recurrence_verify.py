"""Independent exact-rank audit of bounded autonomous recurrences; first eight only."""
import argparse
import hashlib
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / 'results/breadth_first_eight_v1.json'
DIGEST = 'f4a6ab935b5b2265ff66f834e94deba57128d28c5719e953d5bd51a333a077b3'


def rank(rows, prime):
    a = [[v % prime for v in row] for row in rows]
    r = 0
    for c in range(len(a[0]) if a else 0):
        pivot = next((k for k in range(r, len(a)) if a[k][c]), None)
        if pivot is None:
            continue
        a[r], a[pivot] = a[pivot], a[r]
        inv = pow(a[r][c], -1, prime)
        a[r] = [(v * inv) % prime for v in a[r]]
        for k in range(r + 1, len(a)):
            scale = a[k][c]
            if scale:
                a[k] = [(v - scale * w) % prime for v, w in zip(a[k], a[r])]
        r += 1
        if r == len(a):
            break
    return r


def audit(seq, prime):
    # Every order <=8 model embeds in order8 by zeroing its extra coefficients.
    # Dropping the first seven possible equations only weakens the rejection.
    rows = [[1] + seq[t-8:t] for t in range(8, len(seq))]
    aug = [row + [seq[t]] for t, row in enumerate(rows, 8)]
    ra, rb = rank(rows, prime), rank(aug, prime)
    witness = None
    if rb > ra:
        for n in range(1, len(rows) + 1):
            if rank(aug[:n], prime) > rank(rows[:n], prime):
                witness = n
                break
    return {'modulus': prime, 'order_upper_bound': 8, 'equations': len(rows),
            'coefficient_rank': ra, 'augmented_rank': rb,
            'inconsistent': rb > ra, 'inconsistent_prefix_equations': witness}


def controls():
    cases = 0
    for prime in (5, 83):
        for order in range(1, 9):
            rng = random.Random(510000 + prime * 100 + order)
            co = [rng.randrange(prime) for _ in range(order)]
            bias = rng.randrange(prime)
            seq = [rng.randrange(prime) for _ in range(order)]
            while len(seq) < 100:
                seq.append((bias + sum(a*b for a,b in zip(co, seq[-order:]))) % prime)
            if audit(seq, prime)['inconsistent']:
                raise RuntimeError('planted affine recurrence rejected')
            cases += 1
        # A stream with eight zero seeds, another zero, then a one violates
        # any deterministic function of the last eight values: same input,
        # different output. This tests affine rejection without random luck.
        if not audit([0] * 9 + [1] + [0] * 20, prime)['inconsistent']:
            raise RuntimeError('contradictory identical-state control accepted')
        cases += 1
    return cases


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output-dir', type=Path, required=True)
    args = ap.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=False)
    spec = {'input': str(INPUT.relative_to(ROOT)), 'input_sha256': DIGEST,
            'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'model': 'x_t = bias + sum of fixed coefficients times previous <=8 values',
            'cases': 'eight F83 label streams and 24 separate canonical F5 coordinates',
            'reset': 'independent coefficients, bias and arbitrary seeds for each stream',
            'decision': 'exact coefficient rank less than augmented rank rejects orders1..8',
            'ninth_read': False, 'controls': '16 planted recurrences and two exact contradictions'}
    with (args.output_dir / 'STARTED.json').open('x', encoding='utf-8') as f:
        json.dump(spec, f, indent=2)
    passed = controls()
    raw = INPUT.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise RuntimeError('pinned input digest mismatch')
    data = json.loads(raw)
    rows = data['body_rows']
    if len(rows) != 8 or sum(len(v) for _, v in rows) != 914:
        raise RuntimeError('unexpected first-eight projection')
    results = []
    for name, seq in rows:
        results.append({'body': name, 'representation': 'label', **audit(seq, 83)})
        for c, divisor in enumerate((25, 5, 1)):
            results.append({'body': name, 'representation': 'coordinate_' + str(c),
                            **audit([(n // divisor) % 5 for n in seq], 5)})
    out = {'spec': spec, 'controls_passed': passed, 'cases': results,
           'inconsistent_cases': sum(r['inconsistent'] for r in results),
           'limits': 'Autonomous direct scalar recurrences only; no encrypted-plaintext, hidden-state or general PRNG exclusion.'}
    with (args.output_dir / 'result.json').open('x', encoding='utf-8') as f:
        json.dump(out, f, indent=2)
    print(json.dumps({'controls_passed': passed, 'cases': len(results),
                      'inconsistent_cases': out['inconsistent_cases']}))


if __name__ == '__main__':
    main()
