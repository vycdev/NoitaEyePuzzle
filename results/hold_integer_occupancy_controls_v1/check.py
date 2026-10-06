"""Exact integer-occupancy support lines; synthetic controls only."""
from fractions import Fraction
from itertools import combinations_with_replacement
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import importlib.util
import json
import random
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GROUP = ROOT / 'scripts/hold_length_group_bound.py'
GROUP_SHA = '3e8fc4e0eb6ada9699f8dfbea0670f39257cde3a948acb77fc4f47f903684b29'
OLD = ROOT / 'scripts/hold_occupant_bound.py'
OLD_SHA = 'beb119a63e88dc66e9840f1e0de443a3a3295cb0997bb04b92c8a3c7dda817d0'
SEED = 2026100613


def write(name, value):
    with (HERE / name).open('x', encoding='utf-8', newline='\n') as out:
        json.dump(value, out, indent=2)
        out.write('\n')


def load(path, digest, name):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def line_ceiling(incidence, pair_upper, q):
    denominator = q * (q + 1)
    numerator = 2 * (q * incidence - pair_upper)
    return -((-numerator) // denominator)


def enhance(times, gm):
    individual, groups, meta = gm.tables(times, 2)
    labels, k = meta['labels'], len(meta['designated'])
    n, u = len(labels), len(meta['rest'])
    before, before_path = gm.length_partition(groups, k)
    changed = []
    for L in range(1, n + 1):
        sets = [{t % L for t in times[x]} for x in labels]
        sizes = [len(s) for s in sets]
        overlap = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                overlap[i][j] = overlap[j][i] = max(
                    (len(sets[i] & {(t + d) % L for t in sets[j]}) for d in range(1, L)), default=0)
        light_sizes = sorted(sizes[k:])
        light_pairs = sorted((overlap[i][j] for i in range(k, n) for j in range(i + 1, n)), reverse=True)
        for copies in range(1, n // L + 1):
            for H, prior in enumerate(groups[L][copies]):
                if prior is None:
                    continue
                selected = [i for i in range(k) if H >> i & 1]
                m = copies * L - len(selected)
                I = sum(sizes[i] for i in selected) + sum(light_sizes[:m])
                hh = sum(overlap[i][j] for p, i in enumerate(selected) for j in selected[p + 1:])
                cross = sorted((sum(overlap[i][j] for i in selected) for j in range(k, n)), reverse=True)
                full, tail = divmod(m, L)
                max_pairs = full * L * (L - 1) // 2 + tail * (tail - 1) // 2
                M = hh + sum(cross[:m]) + sum(light_pairs[:max_pairs])
                new = max(prior, *(line_ceiling(I, M, q) for q in range(1, L + 1)))
                assert 0 <= new <= copies * L
                groups[L][copies][H] = new
                if new > prior:
                    changed.append({'length': L, 'copies': copies, 'mask': H, 'I': I, 'M': M, 'old': prior, 'new': new})
    after, after_path = gm.length_partition(groups, k)
    return {'old': before, 'new': after, 'old_path': before_path, 'new_path': after_path,
            'changed_cells': changed}


def main():
    write('STARTED.json', {
        'utc': datetime.now(timezone.utc).isoformat(), 'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'dependencies': {str(GROUP.relative_to(ROOT)): GROUP_SHA, str(OLD.relative_to(ROOT)): OLD_SHA},
        'proof': 'For positive integer v and q>=1, (v-q)(v-q-1)>=0; sum over occupied points. Pair count <= M implies U>=2(qI-M)/(q(q+1)). Positive slope permits replacing actual I with its lower bound.',
        'scalar_menu': 'All sorted occupancy vectors: union sizes1..7, positive multiplicities1..5; pair slack0..3; q1..16. Also exact strict witness I14 M3 U11.',
        'time_set_menu': '60 seeded n4..6 schedules; each label1..4 times from0..11; two designated; all q1..L per group. Compare whole bound against exhaustive cycle-partition oracle.',
        'seed': SEED, 'seconds_cap': 60, 'actual_input_or_public_corpus_access': False,
    })
    begin = time.monotonic()
    scalar_checks = 0
    for size in range(1, 8):
        for occupancy in combinations_with_replacement(range(1, 6), size):
            I = sum(occupancy)
            pair = sum(v * (v - 1) // 2 for v in occupancy)
            for slack in range(4):
                M = pair + slack
                for q in range(1, 17):
                    assert 2 * (q * I - M) <= size * q * (q + 1)
                    assert line_ceiling(I, M, q) <= size
                    scalar_checks += 1
    occupancy = [2, 2, 2] + [1] * 8
    assert sum(occupancy) == 14 and sum(v * (v - 1) // 2 for v in occupancy) == 3
    assert (14 * 14 + 19) // 20 == 10 and line_ceiling(14, 3, 1) == len(occupancy) == 11
    gm, old = load(GROUP, GROUP_SHA, 'group'), load(OLD, OLD_SHA, 'old')
    rng = random.Random(SEED)
    rows = []
    for case in range(60):
        n = 4 + case % 3
        times = {x: set(rng.sample(range(12), 1 + rng.randrange(4))) for x in range(n)}
        row = enhance(times, gm)
        exact = old.exact_oracle(times)
        assert row['old'] <= row['new'] <= exact
        row.update(case=case, times={str(x): sorted(v) for x, v in times.items()}, exact=exact)
        rows.append(row)
        if time.monotonic() - begin > 60:
            raise TimeoutError('synthetic control cap')
    result = {'status': 'PASS_SYNTHETIC', 'scalar_checks': scalar_checks,
              'strict_scalar_example': {'I': 14, 'M': 3, 'old': 10, 'integer_line': 11, 'realized_union': 11},
              'cases': rows, 'strict_global_cases': sum(r['new'] > r['old'] for r in rows),
              'changed_group_cells': sum(len(r['changed_cells']) for r in rows),
              'elapsed_seconds': time.monotonic() - begin,
              'actual_input_or_public_corpus_access': False}
    write('result.json', result)
    write('COMPLETION.json', {k: v for k, v in result.items() if k != 'cases'})
    print(json.dumps({k: v for k, v in result.items() if k != 'cases'}))


if __name__ == '__main__':
    main()
