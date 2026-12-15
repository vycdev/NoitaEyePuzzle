"""Cross-check the retained-slot correction with physical tiny books."""
import itertools
from fractions import Fraction
from hide import aggregate, weighted
from inputs806 import STATES
from practice import layouts, emit


def pattern(book,t,g,s,mode):
    w=emit(book,t,g,s,mode)
    if w is None:
        return None
    return tuple(book[:v].count(book[v]) for v in w)


def consistent(text,observed,alternative):
    for i,x in enumerate(text):
        for j in range(i):
            if text[j]!=x:
                continue
            if (observed[i]<observed[j])!=(alternative[i]<alternative[j]):
                return False
            if (observed[i]==observed[j])!=(alternative[i]==alternative[j]):
                return False
    return True


def run():
    comparisons=0
    sizes=(1,2,3)
    books=list(layouts(sizes))
    n=sum(sizes)
    seq=[bytes(t) for t in itertools.product(range(3),repeat=3)]
    for s in STATES.values():
        _,stats=aggregate(seq,sizes,s,0)
        expected=weighted(seq,sizes,s,stats)
        # One book with g ranging over all slots realizes every possible
        # first deletion. Choose independently per panel in the relaxation.
        candidates={t:{pattern(books[0],t,g,s,'always') for g in range(-1,n)}-{None}
                    for t in seq}
        for g in range(n):
            hits=0
            for b in books:
                ranks={t:pattern(b,t,g,s,'pause') for t in seq}
                valid=[t for t in seq if ranks[t] is not None]
                for t,u in itertools.product(valid,repeat=2):
                    comparisons+=1
                    hits+=any(consistent(t+u,ranks[t]+ranks[u],a+c)
                              for a in candidates[t] for c in candidates[u])
            assert Fraction(n*hits,len(books))==expected[g]
    print('Fixed slots verified in',comparisons,'legal ordered pairs')


if __name__=='__main__':
    run()
