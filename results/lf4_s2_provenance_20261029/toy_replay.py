#!/usr/bin/env python3
"""Seven-site physical replay controls; synthetic inputs only.

Decks map positions to labels. Actions map new positions to old positions.
The alternate implementation stores the inverse map and scatters updates.
"""
import json
import random
from pathlib import Path


def gather(key, word, lf):
    deck = key['deck'][:]
    readers, actions = key['read'], key['actions']
    spare = next(x for x in range(len(deck)) if x not in readers)
    hist, previous, out, states = [], None, [], []
    for a in word:
        requested = readers[(sum(hist) - a) % len(readers)] if lf else readers[a]
        guard = previous is not None and deck.index(previous) in readers
        effective = spare if guard and deck[requested] == previous else requested
        c = deck[effective]
        states.append([deck[:], hist[:], previous, requested, effective, guard])
        out.append(c)
        deck = [deck[p] for p in actions[a]]
        hist = (hist + [a])[-3:]
        previous = c
    return out, states


def scatter(key, word, lf):
    inv = [0] * len(key['deck'])
    for p, c in enumerate(key['deck']):
        inv[c] = p
    readers, actions = key['read'], key['actions']
    spare = next(x for x in range(len(inv)) if x not in readers)
    hist, previous, out, states = [], None, [], []
    for a in word:
        requested = readers[(sum(hist) - a) % len(readers)] if lf else readers[a]
        guard = previous is not None and inv[previous] in readers
        effective = spare if guard and inv[previous] == requested else requested
        c = inv.index(effective)
        deck = [inv.index(p) for p in range(len(inv))]
        states.append([deck, hist[:], previous, requested, effective, guard])
        out.append(c)
        inverse_action = [0] * len(inv)
        for new, old in enumerate(actions[a]):
            inverse_action[old] = new
        inv = [inverse_action[p] for p in inv]
        hist = (hist + [a])[-3:]
        previous = c
    return out, states


def s2(a, b):
    n = min(len(a), len(b))
    d = next((i for i in range(n) if a[i] != b[i]), n)
    if not 0 < d < n:
        return 0
    return sum(a[t] == b[t] for t in range(d + 1, min(n, d + 33)))


def run():
    rng = random.Random(336000000)
    # Search finite legal seven-site controls, without any natural-source data.
    examples = {}
    comparisons = 0
    for _ in range(10000):
        actions = []
        for _a in range(3):
            action = list(range(7))
            rng.shuffle(action)
            actions.append(action)
        deck = list(range(7))
        rng.shuffle(deck)
        key = {'deck': deck, 'read': [0, 1, 2], 'actions': actions}
        prefix = [rng.randrange(3) for _ in range(3)]
        words = [prefix + [rng.randrange(3) for _ in range(20)] for _ in range(2)]
        outs = []
        for lf in (False, True):
            arm = []
            for word in words:
                one = gather(key, word, lf)
                two = scatter(key, word, lf)
                assert one == two
                arm.append(one)
                comparisons += len(word)
            outs.append(arm)
        gap = s2(outs[0][0][0], outs[0][1][0]) - s2(outs[1][0][0], outs[1][1][0])
        if gap and ('loss' if gap > 0 else 'gain') not in examples:
            examples['loss' if gap > 0 else 'gain'] = {'key': key, 'words': words, 'gap': gap}
        if len(examples) == 2:
            break
    assert len(examples) == 2
    for example in examples.values():
        k, words = example['key'], example['words']
        assert s2(gather(k, words[0], False)[0], gather(k, words[1], False)[0]) - s2(gather(k, words[0], False)[0], gather(k, words[1], False)[0]) == 0
    result = {'namespace': 336000000, 'physical_representations_agree_at_ticks': comparisons,
              'examples': examples, 'scope': 'toy physical controls; not full exporter rehearsal'}
    output = Path(__file__).parent / 'generated' / 'toy_controls.json'
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
    print(json.dumps({'tick_checks': comparisons, 'loss': examples['loss']['gap'], 'gain': examples['gain']['gap']}))


if __name__ == '__main__':
    run()
