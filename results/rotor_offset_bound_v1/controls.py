"""Synthetic oracle for body-offset robust selected-label support bound."""
from itertools import permutations, product
import random


def bound(sets, n):
    """Minimum union size with distinct coordinates; normalize coordinate 0."""
    best = n + 1
    for tail in permutations(range(1, n), len(sets) - 1):
        coords = (0, *tail)
        merged = set()
        for s, x in zip(sets, coords):
            merged.update((v + x) % n for v in s)
        best = min(best, len(merged))
    return best


def oracle(sets, n):
    return min(len({(v+x)%n for s,x in zip(sets, coords) for v in s})
               for coords in permutations(range(n), len(sets)))


def offset_bound(first, second, labels, n):
    return min(bound([first[a] | {(v-d)%n for v in second[a]} for a in labels], n)
               for d in range(n))


def offset_oracle(first, second, labels, n):
    # Brute-force unknown relative body offset and all injective coordinates.
    return min(oracle([first[a] | {(v-d)%n for v in second[a]} for a in labels], n)
               for d in range(n))


def main():
    rng = random.Random(2026100606)
    checks = 0
    # Exhaust every pair of subsets in the two-label n=3 universe.
    subs = [set(i for i in range(3) if mask & (1 << i)) for mask in range(8)]
    for a1,a2,b1,b2 in product(subs, repeat=4):
        f, s = {0:a1,1:a2}, {0:b1,1:b2}
        labels=(0,1)
        assert offset_bound(f,s,labels,3) == offset_oracle(f,s,labels,3)
        checks += 1
    # Random n=5 sets, three selected labels; independently verify every delta.
    for _ in range(80):
        f={a:{i for i in range(5) if rng.randrange(2)} for a in range(3)}
        s={a:{i for i in range(5) if rng.randrange(2)} for a in range(3)}
        labels=(0,1,2)
        for d in range(5):
            sets=[f[a] | {(v-d)%5 for v in s[a]} for a in labels]
            assert bound(sets,5) == oracle(sets,5)
            checks += 1
        assert offset_bound(f,s,labels,5) == offset_oracle(f,s,labels,5)
        checks += 1
    # Planted two-body model: q support absorbs all selected translated residues.
    n=11; q={0,2,4,6,8}; delta=7
    first={a:{(-i)%n for i in range(a, a+3)} for a in range(4)}
    second={a:{(-i)%n for i in range(a+2, a+5)} for a in range(4)}
    shifted=[first[a] | {(v-delta)%n for v in second[a]} for a in range(4)]
    planted_q=set().union(*shifted)
    assert offset_bound(first,second,range(4),n) <= len(planted_q)
    print({'status':'PASS','exhaustive_n3_two_label_cases':4096,
           'seeded_n5_delta_checks':400,
           'seeded_n5_outer_checks':80,'planted_n11_bound':offset_bound(first,second,range(4),n),
           'planted_support_size':len(planted_q),'seed':2026100606})

if __name__=='__main__': main()



