"""Route-free full-payload and three-panel necessary conditions."""
import itertools, math
from collections import Counter
from trial import *

BANKS = {'H':set(range(30)), 'L':{i for i,c in enumerate(A) if c.isalpha() or c==' '}}
EXTRA = {A.index(c) for c in ".,:;!?'\"()-"}
BANKS.update(P=BANKS['H']|EXTRA,U=BANKS['L']|EXTRA)
TRIPLES = list(itertools.combinations(range(9),3))


def phases(wires):
    return [Counter(x for w in wires for i,x in enumerate(w) if (i%100)%7==t) for t in range(7)]


def costs(counts,bank):
    loss = [[sum(c[x] for x in c if (x-d)%83 not in bank) for d in range(83)] for c in counts]
    return [sum(r[d] for r,d in zip(loss,SHIFT)),sum(min(r[:26]) for r in loss),
            sum(map(min,loss)),sum(sum(sorted(c.values(),reverse=True)[len(bank):]) for c in counts)]


def direct(wires,bank):
    # Independently slide a set of accepted wire ranks around a circular histogram.
    tab = [[0]*83 for _ in range(7)]
    for w in wires:
        for i in range(0,len(w),100):
            for t,x in enumerate(w[i:i+100]):
                tab[t%7][x]+=1
    gains = [0]*4
    for letter,row in zip('ENDGAME',tab):
        gain = [sum(row[(b+k)%83] for b in bank) for k in range(83)]
        gains[0]+=gain[ord(letter)-65]
        gains[1]+=max(gain[:26])
        gains[2]+=max(gain)
        gains[3]+=sum(
            min(len(bank),sum(x>=level for x in row)) for level in range(1,max(row)+1))
    return [sum(map(len,wires))-v for v in gains]


def verified(wires,bank):
    c = costs(phases(wires),bank)
    assert c==direct(wires,bank)
    assert all(x>=y for x,y in zip(c,c[1:]))
    return c


def blocks(wires,bank):
    return [[sum((x-SHIFT[t%7])%83 not in bank for t,x in enumerate(w[i:i+100]))
             for i in range(0,len(w),100)] for w in wires]


def toy():
    for n in range(1,6):
        w = [bytes((i*37+18*n)%83 for i in range(n))]
        for bank in BANKS.values():
            q = phases(w)[:2]
            a = costs(q,bank)
            for m,k in [(26,1),(83,2)]:
                assert a[k]==min(sum((x-d)%83 not in bank for x,d in zip(w[0],ds))
                                 for ds in itertools.product(range(m),repeat=2))
    for n in range(2,8):
        for k in range(1,n):
            c = Counter({x:(x*3+2)%5 for x in range(n)})
            assert costs([c],set(range(k)))[3]==min(sum(c[x] for x in range(n) if x not in subset)
                                                   for subset in itertools.combinations(range(n),k))


def main():
    start = time.perf_counter()
    toy()
    books = audit_books()
    for i in range(24):
        p = plant(i,books)
        assert verified(p,BANKS['H'])==[0]*4
        assert scores(p,axes('axes',i))==[135]*4
    wires = load()[2]
    result = {}
    for name,b in BANKS.items():
        total = verified(wires,b)
        byblock = blocks(wires,b)
        assert total[0]==sum(map(sum,byblock))
        for a in ARMS:
            for w,loss in zip(wires,byblock):
                assert sum(x not in b for x in inverse(w,PAIR,a))==sum(loss)
        triples = [verified([wires[i] for i in ids],b) for ids in TRIPLES]
        best = list(map(min,zip(*triples)))
        assert best[0]==sum(sorted(map(sum,byblock))[:3])
        result[name]=dict(size=len(b),total=total,blocks=byblock,triple=best,
                          worst_lower=[math.ceil(x/3) for x in best])
    # At most two blocks, so put every accepted symbol next to the join.
    result['free_run']=[n-sum(q) for n,q in zip(SIZES,result['L']['blocks'])]
    result['seconds']=time.perf_counter()-start
    print(result)
    (OUT/'bounds.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__=='__main__':
    main()
