"""Deterministic, bounded artificial menu; no producer data involved."""
import itertools as it
import random

from interpreter import bases, masks


def window(i, j, start, other_start, length):
    return dict(i=i, j=j, start=start, other_start=other_start, length=length)


def menu():
    specs = [
        ('no_blocks', 3, [[0, 1, 0, 2]]*3, [-1]*3, []),
        ('zero_fill_boundary', 3, [[0, 1, 0]]*3, [-1]*3, [window(0, 1, 0, 0, 1)]),
        ('positive_weight_variation', 3, [[0, 1, 0, 2]]*3, [-1]*3, [window(0, 1, 0, 0, 1)]),
        ('overlapping_windows', 4, [[0, 1, 2, 0, 1, 3]]*3, [0]*3,
         [window(0, 1, 1, 1, 3), window(0, 2, 2, 2, 3)]),
        ('fixed_block_intersections', 5, [[0, 1, 2, 3, 4, 0]]*3, [0, 1, 0],
         [window(0, 1, 0, 0, 3), window(1, 2, 1, 1, 3)]),
        ('disconnected_histograms', 3, [[0, 1, 0, 1], [0, 2, 0, 2], [2, 1, 2, 1]], [-1]*3,
         [window(0, 2, 2, 1, 1), window(0, 1, 0, 3, 1)]),
    ]
    return [dict(name=name, N=N, S=S, OPEN=op, H=H, cap=100000,
                 trial=428000000+i, id='ARTIFICIAL', language='artificial')
            for i, (name, N, S, op, H) in enumerate(specs)]


def verify_selection():
    """Recreate the bounded discovery, including all preceding rejected candidates."""
    selection = {}
    for L in range(2, 5):
        for seq in it.product(range(3), repeat=L):
            if any(a == b for a, b in zip(seq, seq[1:])):
                continue
            legal = [t for t in set(it.permutations(seq)) if all(a != b for a, b in zip(t, t[1:]))]
            for pos in range(L):
                p = {'S': [list(seq)]*3, 'H': [window(0, 1, pos, pos, 1)]}
                Ms = []
                for P in it.permutations(range(3)):
                    B = bases(p, P, [-1]*3)
                    if B is not None:
                        counts = [sum(all(a is None or a == b for a, b in zip(row, t)) for t in legal) for row in B]
                        Ms.append(counts[0]*counts[1]*counts[2])
                if 0 in Ms and 'zero' not in selection:
                    selection['zero'] = dict(length=L, sequence=seq, position=pos, M=Ms)
                if len({m for m in Ms if m}) > 1 and 'positive_variation' not in selection:
                    selection['positive_variation'] = dict(length=L, sequence=seq, position=pos, M=Ms)
    assert selection['zero']['sequence'] == (0, 1, 0)
    assert selection['positive_variation']['sequence'] == (0, 1, 0, 2)
    r = random.Random(428000000)
    for z in range(4626):
        S = []
        for _ in range(3):
            s = [r.randrange(3)]
            for t in range(1, 4):
                s.append(r.choice([v for v in range(3) if v != s[-1]]))
            S.append(s)
        H = []
        for _ in range(r.randint(1, 4)):
            i, j = sorted(r.sample(range(3), 2))
            H.append(window(i, j, r.randrange(4), r.randrange(4), 1))
        p = {'S': S, 'H': H}
        states = {P for P in it.permutations(range(3)) if bases(p, P, [-1]*3) is not None}
        seen, todo = {tuple(range(3))}, [tuple(range(3))]
        while todo:
            P = todo.pop()
            for a, b in it.combinations(range(3), 2):
                C = list(P)
                C[a], C[b] = C[b], C[a]
                C = tuple(C)
                if C in states and C not in seen:
                    seen.add(C)
                    todo.append(C)
        if len(seen) < len(states):
            assert z == 4625
            assert S == menu()[5]['S'] and H == menu()[5]['H']
            selection['disconnected'] = dict(candidate_index=z, tested=z+1, seed=428000000,
                                              feasible=len(states), identity_reachable=len(seen))
            break
    return selection
