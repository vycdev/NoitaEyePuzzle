"""Independent exhaustive arithmetic controls for the finite-field gate."""
import hashlib
import itertools
import json
import random
from datetime import datetime, timezone
from pathlib import Path
import gate

OUT = Path(__file__).resolve().parent


def save(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2)
        f.write('\n')


def numeric_rank(rows, n):
    a = [[v % 3 for v in row] for row in rows]
    rank = 0
    for col in range(n):
        choices = [i for i in range(rank, len(a)) if a[i][col]]
        if not choices:
            continue
        p = choices[0]
        a[p], a[rank] = a[rank], a[p]
        if a[rank][col] == 2:
            a[rank] = [(-v) % 3 for v in a[rank]]
        for i in range(rank + 1, len(a)):
            z = a[i][col]
            a[i] = [(v - z * b) % 3 for v, b in zip(a[i], a[rank])]
        rank += 1
    return rank


def main():
    paths = [Path(__file__), OUT / 'gate.py']
    pins = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    save('CALIBRATION_STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(), 'pins': pins,
         'menu': 'All pairs of ternary vectors dimensions1..5; all ternary matrices up to3rows/3columns with at most6cells; 200seeded matrices each dimension1..10, rows0..n+3, coefficients-9..9; seed202610071901. Exhaust every nonzero vector for each matrix. Cap control dimension18.'})
    save('CALIBRATION_EXECUTION.json', {'pins': pins, 'scope': 'generated matrices only'})
    addition_cases = 0
    for n in range(1, 6):
        vectors = list(itertools.product(range(3), repeat=n))
        for a in vectors:
            for b in vectors:
                assert gate.add(gate.pack(a), gate.pack(b), (1 << n) - 1) == gate.pack(x + y for x, y in zip(a, b))
                addition_cases += 1
    matrices = 0
    exclusions = 0
    def check(rows, n):
        nonlocal matrices, exclusions
        result = gate.inspect([gate.pack(row) for row in rows], n)
        assert result['rank'] == numeric_rank(rows, n), (rows, result)
        exists = any(all(sum(a * b for a, b in zip(row, signs)) % 3 == 0 for row in rows)
                     for signs in itertools.product((1, 2), repeat=n))
        assert (result['status'] != 'EXCLUDED') == exists, (rows, result)
        if exists:
            p, m = result['witness_plus_bits'], result['witness_minus_bits']
            signs = [1 if p & (1 << j) else 2 for j in range(n)]
            assert p | m == (1 << n) - 1 and p & m == 0
            assert all(sum(a * b for a, b in zip(row, signs)) % 3 == 0 for row in rows)
        exclusions += not exists
        matrices += 1
    for n in range(1, 4):
        for r in range(4):
            if r * n <= 6:
                for values in itertools.product(range(3), repeat=r * n):
                    check([values[i*n:(i+1)*n] for i in range(r)], n)
    rng = random.Random(202610071901)
    for n in range(1, 11):
        for _ in range(200):
            check([[rng.randrange(-9, 10) for _ in range(n)] for _ in range(rng.randrange(n + 4))], n)
    assert gate.inspect([], 18)['reason'] == 'nullity cap'
    save('CALIBRATION_RESULT.json', {'status': 'PASS', 'pins': pins, 'addition_cases': addition_cases,
         'matrix_cases': matrices, 'exact_empty_kernels': exclusions, 'integer_solution_claim': False})
    print(json.dumps({'addition_cases': addition_cases, 'matrices': matrices, 'excluded': exclusions}))


if __name__ == '__main__':
    main()
