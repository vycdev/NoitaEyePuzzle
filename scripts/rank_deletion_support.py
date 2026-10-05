"""Support certificates for one fixed order with previous-symbol deletion.

Controls are synthetic. Actual mode requires a pre-existing, pinned protocol
and reads only its isolated first-eight input. It does not fit an order or text.
"""
import argparse
from collections import deque
import hashlib
import json
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as file:
        file.write(json.dumps(value, indent=2) + '\n')


def controls(out):
    out.mkdir(exist_ok=False)
    save(out / 'STARTED.json', {'scope': 'synthetic only', 'source_sha256': digest(Path(__file__)),
                               'sizes': list(range(2, 13)), 'seed': 20261006})
    books = transitions = 0
    minima = []
    for n in range(2, 13):
        full_minimum = n
        for mask in range(1 << (n - 1)):
            ranks = [d for d in range(n - 1) if mask >> d & 1]
            targets = set()
            for previous in range(n):
                remaining = [p for p in range(n) if p != previous]
                for rank in ranks:
                    target = remaining[rank]
                    targets.add(target)
                    if target not in (rank, rank + 1):
                        raise AssertionError('one-deletion displacement lemma failed')
                    if remaining.index(target) != rank:
                        raise AssertionError('literal inverse failed')
                    transitions += 1
            predicted = set(ranks) | {d + 1 for d in ranks}
            if targets != predicted or len(targets) > 2 * len(ranks):
                raise AssertionError('exact target union failed')
            if len(targets) == n:
                full_minimum = min(full_minimum, len(ranks))
            books += 1
        if full_minimum != (n + 1) // 2:
            raise AssertionError('sharp minimum rank-book size failed')
        minima.append({'n': n, 'minimum_for_all_targets': full_minimum})

    # A fixed 42-rank book can emit all 83 labels in one physical stream.
    # Find paths in the known synthetic state graph, with no Eye inputs.
    n = 83
    ranks = sorted(set(range(0, n - 1, 2)) | {n - 2})
    order = list(range(n))
    random.Random(20261006).shuffle(order)
    previous = order[-1]
    initial = previous
    emitted = []
    digits = []
    for target in order:
        queue = deque([(previous, [])])
        visited = {previous}
        while queue:
            state, path = queue.popleft()
            if state == target:
                break
            remaining = [x for x in order if x != state]
            for d in ranks:
                nxt = remaining[d]
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append((nxt, path + [d]))
        else:
            raise AssertionError('target not reachable in sharpness control')
        for d in path:
            previous = [x for x in order if x != previous][d]
            emitted.append(previous)
            digits.append(d)
    if len(set(emitted)) != n or len(set(digits)) != 42:
        raise AssertionError('83-label / 42-rank sharpness control failed')
    previous = initial
    recovered = []
    for target in emitted:
        recovered.append([x for x in order if x != previous].index(target))
        previous = target
    if recovered != digits:
        raise AssertionError('physical sharpness inverse failed')
    result = {'status': 'PASS', 'scope': 'synthetic only', 'rank_books': books,
              'literal_transitions': transitions, 'exhaustive_minima': minima,
              'sharpness': {'n': n, 'ranks': ranks, 'order': order, 'initial': initial,
                            'digits': digits, 'emitted': emitted, 'distinct_targets': n,
                            'distinct_ranks': 42, 'roundtrip': True}}
    save(out / 'COMPLETION.json', result)
    return {k: v for k, v in result.items() if k not in ('sharpness', 'exhaustive_minima')}


def actual(out):
    protocol = json.loads((out / 'STARTED.json').read_text(encoding='utf-8'))
    if protocol['source_sha256'] != digest(Path(__file__)):
        raise RuntimeError('source changed after STARTED')
    control = ROOT / protocol['control']['path']
    if digest(control) != protocol['control']['sha256']:
        raise RuntimeError('control receipt changed')
    if json.loads(control.read_text(encoding='utf-8'))['status'] != 'PASS':
        raise RuntimeError('control gate not passed')
    source = ROOT / protocol['input']['path']
    if source != ROOT / 'scratch/luna_first_eight_input_v1.json':
        raise RuntimeError('only isolated first-eight input allowed')
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != protocol['input']['sha256']:
        raise RuntimeError('input identity mismatch')
    rows = json.loads(raw)['body_rows']
    if len(rows) != 8 or len({name for name, _ in rows}) != 8:
        raise RuntimeError('expected eight distinct named bodies')
    if sum(len(seq) for _, seq in rows) != 914:
        raise RuntimeError('expected 914 events')
    if any(type(c) != int or c not in range(83) for _, seq in rows for c in seq):
        raise RuntimeError('noncanonical label')
    policies = {
        'all_body_symbols_are_outputs': lambda seq: seq,
        'first_body_symbol_is_seed_forward': lambda seq: seq[1:],
        'first_body_symbol_is_seed_reverse': lambda seq: seq[:-1],
    }
    records = []
    for name, select in policies.items():
        targets = set()
        per_body = []
        for body_name, seq in rows:
            selected = select(seq)
            support = set(selected)
            targets.update(support)
            per_body.append({'name': body_name, 'outputs': len(selected),
                             'distinct_targets': len(support)})
        count = len(targets)
        records.append({'policy': name, 'pooled_distinct_targets': count,
                        'pooled_target_labels': sorted(targets),
                        'arbitrary_fixed_rankbook_lower_bound': (count + 1) // 2,
                        'contiguous_fixed_rankbook_lower_bound': max(0, count - 1),
                        'per_body': per_body})
    result = {'status': 'COMPLETE', 'input_sha256': protocol['input']['sha256'],
              'records': records,
              'model': 'One fixed arbitrary order of 83 labels and one shared rank book. Delete the previous emitted label, emit the rank-selected remaining label, and update previous. Seeds may differ between bodies.',
              'proof': 'If rank d emits label y at position p(y), p(y) is d or d+1. Thus all outputs occupy A union (A+1), of size at most 2|A|; a contiguous rank interval of size k covers at most k+1 positions.',
              'limits': 'Only the three declared body/seed policies are counted. Larger rank books, changing orders/books, other representation units and radix82 byte packing remain outside the exclusion. No key or plaintext is recovered.'}
    save(out / 'COMPLETION.json', result)
    return {'status': result['status'], 'policies': [
        {'policy': r['policy'], 'targets': r['pooled_distinct_targets'],
         'arbitrary_rankbook_lower_bound': r['arbitrary_fixed_rankbook_lower_bound'],
         'contiguous_rankbook_lower_bound': r['contiguous_fixed_rankbook_lower_bound']}
        for r in records]}


if __name__ == '__main__':
    if sys.flags.optimize:
        raise RuntimeError('optimized Python is forbidden')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('controls', 'actual'))
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    print(json.dumps(controls(args.output) if args.mode == 'controls' else actual(args.output)))
