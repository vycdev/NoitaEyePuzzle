"""Small full-state tests and physical rechecks of the W703 reported minima."""
from itertools import permutations, product
from time import monotonic
from inputs703 import deals, eyes, sorted_rows, reset, inverse, save
from machines import forward
from report import load


def small():
    # Exhaust all ordered pairs of tail permutations on four cards, including
    # noncommuting choices. Compare both coordinate descriptions after each swap.
    tails = list(permutations((1,2,3)))
    steps = noncommuting = 0
    for a,b in product(tails,repeat=2):
        ca = tuple(a[x-1] for x in b)
        cb = tuple(b[x-1] for x in a)
        noncommuting += int(ca != cb)
        for reads in product(range(1,4),repeat=3):
            for rows in product((a,b),repeat=3):
                actual = bare = (0,1,2,3)
                current = (0,1,2,3)
                for r,q in zip(reads,rows):
                    card = actual[r]
                    track = bare.index(card)
                    assert current[track] == r
                    bare = tuple(bare[track if j==0 else 0 if j==track else j] for j in range(4))
                    actual = (card,) + tuple(actual[0 if j==r else j] for j in q)
                    current = tuple(0 if not x else q.index(x)+1 for x in current)
                    assert all(actual[current[k]]==bare[k] for k in range(4))
                    steps += 1
    assert noncommuting
    return steps,noncommuting


def main():
    before = monotonic()
    decks = deals()
    msgs = eyes(decks)[0]
    reg, summary = load('registry'), load('tracks')['summary']
    events = cases = 0
    for group, result in summary.items():
        for i,panel in enumerate(result['panels']):
            n,wi,axis,stop = panel['best']
            assert n == next(j for j,v in enumerate(panel['hist']) if v)
            mode,inv,sel,(_,f,swap) = reg['axes'][axis]
            w,ct = reg['keys'][wi],msgs[i]
            # Undo the unused swaps on D rather than resuming from identity.
            from inputs703 import P,S
            b = list(decks['D'])
            for k in range(82,stop,-1):
                j = (83-k)*(pow(16807,k,P)*S%P)
                q,rem = divmod(j,P)
                j = q+int(2*rem>P)
                b[83-k],b[j] = b[j],b[83-k]
            assert b[74+i] == ct[0]
            direct = tuple(sorted_rows(w,mode))
            gather = tuple(map(inverse,direct)) if inv else direct
            dest = direct if inv else tuple(map(inverse,direct))
            d = reset(b,ct[f-1],swap)
            ranks = []
            for t,card in enumerate(ct[f:]):
                r = d.index(card)
                assert r
                ranks.append(r)
                k = dict(rank=r,clock=t%len(w)%83,zero=0)[sel]
                d = (card,) + tuple(d[x if x!=r else 0] for x in gather[k])
            assert len(set(ranks)) == n
            assert forward(ct[:f],b,swap,dest,sel,len(w),ranks)==ct
            events += len(ranks)
            cases += 1
    tiny,pairs = small()
    receipt = dict(physical_minima=cases, events=events, tiny_steps=tiny,
                   noncommuting_pairs=pairs, seconds=monotonic()-before)
    print(receipt)
    save('certify.json',receipt)


if __name__ == '__main__':
    main()
