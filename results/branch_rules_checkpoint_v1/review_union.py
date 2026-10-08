"""Additional independent, nontrivial synthetic checks of singleton-union feasibility."""
from itertools import permutations, product
import hashlib
import importlib.util
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
SOURCE = ROOT / 'results/coordinate_singleton_union_design_v1/singleton_union_gate.py'
AXES = list(permutations(range(3)))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, indent=2)
        f.write('\n')


def literal(bodies, order, axes, width):
    stream, owners = [], []
    for b in order:
        for value in bodies[b]:
            digit = [value // 25, value // 5 % 5, value % 5]
            stream.extend(digit[p] for p in AXES[axes[b]])
            owners.extend([b] * 3)
    found = set()
    for start in range(0, len(stream) // (3 * width) * 3 * width, 3 * width):
        for j in range(width):
            q = [start + j, start + width + j, start + 2 * width + j]
            if len({owners[p] for p in q}) == 1:
                found.add(25 * stream[q[0]] + 5 * stream[q[1]] + stream[q[2]])
    return found


def main():
    started = json.loads((SOURCE.parent / 'STARTED.json').read_bytes())
    assert sha(SOURCE) == started['checker_sha256']
    menu = {'lengths': [5, 4, 6], 'seeds': [17, 61], 'widths': [1, 2, 3, 4, 5],
            'values': '(seed + 17*b + 29*i + 7*b*i + i*i) % 125',
            'checks': 'all3! orders x6^3 axes, exact minimum, cap=min and min-1, witness, forced transition cap',
            'scope': 'synthetic only; no Eye/raw/private/scratch'}
    save('UNION_REVIEW_STARTED.json', {'status': 'FROZEN_BEFORE_CONTROLS',
         'source_sha256': sha(SOURCE), 'review_source_sha256': sha(Path(__file__)), 'menu': menu})
    spec = importlib.util.spec_from_file_location('union_gate', SOURCE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    rows = []
    assignments = 0
    for seed in menu['seeds']:
        bodies = [[(seed + 17*b + 29*i + 7*b*i + i*i) % 125 for i in range(n)]
                  for b, n in enumerate(menu['lengths'])]
        for width in menu['widths']:
            minimum = 126
            for order in permutations(range(3)):
                for axes in product(range(6), repeat=3):
                    minimum = min(minimum, len(literal(bodies, order, axes, width)))
                    assignments += 1
            assert minimum > 0, 'menu must exercise nonzero thresholds'
            accepted = module.search(bodies, width, cap=minimum)
            rejected = module.search(bodies, width, cap=minimum-1)
            assert accepted['status'] == 'PARTIAL_SINGLETON_WITNESS'
            assert accepted['singleton_group_union_size'] == minimum
            assert rejected['status'] == 'EXCLUDED_SINGLETON_UNION_OVER_CAP'
            order = accepted['minimizing_or_feasible_order_zero_based']
            axes = [0]*3
            for step in accepted['axis_and_prefix_witness']:
                axes[step['body_index']] = step['axis']
            assert sorted(literal(bodies, order, axes, width)) == accepted['singleton_group_union_symbols']
            capped = module.search(bodies, width, cap=125, transition_cap=1)
            assert capped['status'] == 'CAPPED_UNKNOWN' and not capped['resource_status']['complete']
            rows.append({'seed': seed, 'width': width, 'exact_minimum': minimum,
                         'accept_at_minimum': True, 'reject_below_minimum': True,
                         'literal_witness': True, 'forced_cap_unknown': True})
    recovery_dir = ROOT / 'results/coordinate_singleton_triples_v1/recovery'
    recovery = json.loads((recovery_dir / 'RECOVERY_RECEIPT.json').read_bytes())
    recovered = []
    for revision in ['revision_01', 'revision_02']:
        expected = recovery[revision]['pinned_sha256']
        matches = [p.name for p in recovery_dir.glob('*.py') if sha(p) == expected]
        assert len(matches) == 1
        recovered.append({'revision': revision, 'file': matches[0], 'sha256': expected})
    save('UNION_REVIEW_RESULT.json', {'status': 'PASS', 'synthetic_cases': len(rows),
        'literal_order_axis_assignments': assignments, 'rows': rows,
        'source_recovery_independently_hash_verified': recovered,
        'proof': 'At a fixed placed-body subset, future factors depend only on its length sum. If U1 is a subset of U2, every common future union added to U1 stays a subset of that added to U2. Discarding U2 preserves existence of a cap-feasible completion. Numeric subset order ensures all predecessor updates finish before a state propagates, retaining valid backpointers.',
        'limitations': 'Synthetic feasibility review, not an actual-input result. Nonempty final union covers only singleton-owned outputs. Full cipher and multi-body outputs unchecked; memory cap is an estimate.'})
    print(json.dumps({'status': 'PASS', 'cases': len(rows), 'assignments': assignments}))


if __name__ == '__main__':
    main()
