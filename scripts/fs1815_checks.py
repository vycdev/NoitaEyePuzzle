"""Independently check ranked sets and printed short-path scores."""
from itertools import combinations
from random import Random

from fs1811_repair import prefix
from fs1815_reader import rank_pins, select_release
from fs1815_run import OUT, STAGE1, checked, checkpoint
from ft1578_runtime import pin, read
from sp1788_paths import map_forward, pairs


def check_sets():
    rng = Random(181501)
    for _ in range(256):
        groups = list(range(rng.randint(1, 9)))
        cores = [rng.sample(groups, rng.randint(1, len(groups))) for _ in range(rng.randrange(8))]
        tried = [set(rng.sample(groups, rng.randint(1, len(groups)))) for _ in range(rng.randrange(4))]
        scores = {g: rng.randrange(6) for g in groups}
        cap = rng.randrange(7)
        order, support = rank_pins(groups, cores, scores)
        assert support == {g: sum(g in c for c in cores) for g in groups}
        assert order == sorted(groups, key=lambda g: (-support[g], -scores[g], g))
        expected = next((list(xs) for size in range(cap + 1) for xs in combinations(order, size)
                         if all(set(xs).intersection(c) for c in cores)
                         and not any(b.issubset(xs) for b in tried)), None)
        assert select_release(cores, tried, order, cap) == expected
    return 256


def check_scores(decision):
    data = checked(decision['input'])
    rows = checked(decision['output'])
    packet, proposal = data['packet'], data['proposal']
    n, alphabet = packet['n'], packet['a']
    moves = map_forward(proposal['T'])
    sites = proposal['sites']
    expected = {group['id']: 0 for group in rows['groups']}
    relations = set()
    contradicted = 0
    for x, y, t, u, equal, _, path in pairs(prefix(packet)):
        if len(path) > 1 and not (equal and len(path) <= data['rule']['max_equal_moves']):
            continue
        shape = (x, y, t % n, u % n, path, equal)
        if shape in relations:
            continue
        relations.add(shape)
        card = (sites[x] + t) % n
        for move, clock, direction in path:
            local = (card - clock) % n
            card = (int(moves[int(direction == 1), move, local]) + clock) % n
        if (card == (sites[y] + u) % n) == equal:
            continue
        contradicted += 1
        for group in expected:
            if group in (alphabet + x, alphabet + y) or any(group == move for move, _, _ in path):
                expected[group] += 1
    assert {str(k): v for k, v in expected.items()} == rows['short_scores']
    return dict(relations=len(relations), contradicted=contradicted)


if __name__ == '__main__':
    stage = read(OUT / 'STAGE1.json')
    assert stage['status'] in ('PASS', 'STOP')
    scores = {tag: check_scores(stage['cases'][tag]['decision']) for tag in STAGE1[:-1]}
    checkpoint('RANK_CHECK', status='PASS', finite_set_checks=check_sets(), full_score_checks=scores,
               source=pin(__file__))
