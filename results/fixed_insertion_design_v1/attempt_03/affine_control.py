"""Independently check the affine side-owner rank formula on synthetic traces."""
import json
from pathlib import Path


MENU = Path(__file__).resolve().parents[1] / 'attempt_02' / 'menu.json'


def run(case):
    n, k = case['n'], case['k']
    deck = list(case['initial'])
    owner = {}
    left_bit = {}
    last = {}
    previous = None
    repeats = 0
    for t, rank in enumerate(case['ranks']):
        emitted = deck[rank]
        actual_rank = deck.index(emitted)
        assert actual_rank == rank
        if t:
            assert deck[k] == previous
            if emitted in last:
                if emitted == previous:
                    predicted = k
                else:
                    card_owner = owner[emitted]
                    assert card_owner is not None
                    lc = left_bit[card_owner]
                    more_recent = [v for v, when in last.items()
                                   if when > last[emitted] and owner[v] is not None]
                    sum_left = sum(left_bit[owner[v]] for v in more_recent)
                    size = len(more_recent)
                    predicted = k + 1 + size - sum_left - (size + 2) * lc
                assert actual_rank == predicted, (case['name'], t, emitted,
                                                  actual_rank, predicted)
                repeats += 1
            old_pivot = deck[k]
            owner[old_pivot], owner[emitted] = owner[emitted], owner[old_pivot]
        deck.pop(rank)
        deck.insert(k, emitted)
        last[emitted] = t
        previous = emitted
        if t == 0:
            owner = {label: (None if i == k else label)
                     for i, label in enumerate(deck)}
            left_bit = {label: int(i < k)
                        for i, label in enumerate(deck) if i != k}
        assert sum(left_bit.values()) == k
        for i, label in enumerate(deck):
            tag = owner[label]
            if i == k:
                assert tag is None
            else:
                assert tag is not None and left_bit[tag] == int(i < k)
    return repeats


def main():
    cases = json.loads(MENU.read_text(encoding='utf-8'))['cases']
    count = sum(run(case) for case in cases)
    print(json.dumps({'status': 'PASS', 'case_count': len(cases),
                      'event_count': sum(len(c['ranks']) for c in cases),
                      'affine_repeat_rank_checks': count}, separators=(',', ':')))


if __name__ == '__main__':
    main()
