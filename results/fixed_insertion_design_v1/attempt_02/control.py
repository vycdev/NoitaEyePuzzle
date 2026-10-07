"""Compare full pop/insert with L/pivot/R and repeated-rank formula.

Pure synthetic controls; no repository input reads.
"""
import json
from pathlib import Path

MENU = Path(__file__).with_name('menu.json')


def full_step(deck, rank, depth):
    emitted = deck[rank]
    deck.pop(rank)
    deck.insert(depth, emitted)
    return emitted


def rank_from_recency(label, left, pivot, right, last_time, depth):
    if label == pivot:
        return depth
    if label in left:
        later = sum(last_time.get(other, -1) > last_time[label]
                    for other in left if other != label)
        return depth - 1 - later
    if label in right:
        later = sum(last_time.get(other, -1) > last_time[label]
                    for other in right if other != label)
        return depth + 1 + later
    raise AssertionError(f'{label} not in split state')


def split_step(left, pivot, right, rank, depth):
    if rank < depth:
        emitted = left.pop(rank)
        left.append(pivot)
        return emitted, emitted
    if rank == depth:
        return pivot, pivot
    emitted = right.pop(rank - depth - 1)
    right.insert(0, pivot)
    return emitted, emitted


def check_case(case):
    n, depth = case['n'], case['k']
    full = list(case['initial'])
    left, pivot, right = full[:depth], full[depth], full[depth + 1:]
    last_time = {}
    outputs = []
    repeat_checks = 0
    for time, rank in enumerate(case['ranks']):
        assert 0 <= rank < n
        expected = full[rank]
        if expected in last_time:
            predicted_rank = rank_from_recency(expected, left, pivot, right,
                                               last_time, depth)
            assert predicted_rank == rank, (case['name'], time, expected,
                                            predicted_rank, rank)
            repeat_checks += 1
        got = full_step(full, rank, depth)
        split_output, pivot = split_step(left, pivot, right, rank, depth)
        assert got == expected == split_output, (case['name'], time, got, split_output)
        assert full == left + [pivot] + right, (case['name'], time, full,
                                                left, pivot, right)
        outputs.append(got)
        last_time[got] = time
    return {'name': case['name'], 'events': len(case['ranks']),
            'repeat_rank_checks': repeat_checks, 'outputs': outputs}


def main():
    menu = json.loads(MENU.read_text(encoding='utf-8'))
    results = [check_case(case) for case in menu['cases']]
    print(json.dumps({'status': 'PASS', 'case_count': len(results),
                      'event_count': sum(x['events'] for x in results),
                      'repeated_rank_checks': sum(x['repeat_rank_checks'] for x in results),
                      'results': results}, separators=(',', ':')))


if __name__ == '__main__':
    main()
