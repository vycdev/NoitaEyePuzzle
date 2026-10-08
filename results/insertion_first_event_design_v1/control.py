from itertools import permutations, combinations
from random import Random


def literal(bodies, pivot, left, right, order_l, order_r, k, n):
    # The reviewed canonical post-first deck convention.
    initial = list(order_l) + [pivot] + list(reversed(order_r))
    ranks = []
    for body in bodies:
        deck = initial[:]
        seen = {body[0]}
        for c in body[1:]:
            r = deck.index(c)
            if c not in seen:
                ranks.append((c, r))
            deck.pop(r); deck.insert(k, c)
            seen.add(c)
    return ranks


def predicate(bodies, pivot, left, right, order_l, order_r, k, n):
    pos = {c:i for i,c in enumerate(order_l)} | {c:i for i,c in enumerate(order_r)}
    sides = {'L':set(left), 'R':set(right)}
    out=[]
    for body in bodies:
        seen={body[0]}
        for c in body[1:]:
            if c not in seen:
                side = 'L' if c in sides['L'] else 'R'
                unseen = sides[side]-seen
                q=sum(pos[x]<pos[c] for x in unseen)
                rank=q if side=='L' else n-1-q
                out.append((c,rank))
            seen.add(c)
    return out

rng=Random(20261008)
checks=0
for n in range(4,7):
    labels=list(range(n)); pivot=0; pool=labels[1:]
    for k in range(1,n-1):
        for left_tuple in combinations(pool,k):
            left=list(left_tuple); right=[x for x in pool if x not in left]
            ols=list(permutations(left)); ors=list(permutations(right))
            # All pairs where feasible, bounding tiny total permutations.
            bodies=[[pivot]+[rng.randrange(n) for _ in range(7)] for __ in range(2)]
            for ol in ols:
                for ore in ors:
                    assert literal(bodies,pivot,left,right,ol,ore,k,n)==predicate(bodies,pivot,left,right,ol,ore,k,n)
                    checks+=1
print({'status':'PASS','literal_event_pairs_compared':checks,'N_range':[4,6],'bodies_per_case':2,'scope':'constructed tiny controls'})
