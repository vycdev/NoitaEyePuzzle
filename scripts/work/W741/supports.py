"""Odd-walk speed support enumeration and independent signed sums."""
from itertools import combinations
from functools import lru_cache


def enumerate_supports(n=83,A=37):
    odd=max([x for x in range(1,n,2) if x*A>(x//2)*n])
    full=(1<<n)-1
    def allowed(S):
        # If a shorter odd walk closes, pad with out-and-back edges.
        t=1
        for _ in range(odd):
            a=0
            for d in S:
                a|=(t<<d)|(t>>(n-d))|(t>>d)|(t<<(n-d))
            t=a&full
        return not t&1
    @lru_cache(None)
    def reach(S,L):
        if not L:return {0}
        if not S:return set() if L%2 else {0}
        return {(v+i*S[-1])%n for i in range(-L,L+1)
                for v in reach(S[:-1],L-abs(i))}
    def separate(S):
        # Minimize the L1 norm of a signed integer relation, parity fixed.
        # Pair cancellations contribute two, so use all lengths of like parity.
        for i in range(-odd,odd+1):
            if (i*S[-1])%n in reach(S[:-1],odd-abs(i)):return False
        return True
    sets=[()]
    out=[]
    while sets:
        nxt=[]
        for s in sets:
            for d in range(s[-1]+1 if s else 1,n//2+1):
                u=s+(d,)
                if len(u)>2 and any(u[:i]+u[i+1:] not in byset for i in range(len(u))):continue
                ok=allowed(u)
                assert ok==separate(u)
                if ok:nxt.append(u)
        sets=nxt
        byset=set(sets)
        out+=sets
    reach.cache_clear()
    return out


def orbit(S,n=83):
    return {tuple(sorted(min(i*x%n,-i*x%n) for x in S)) for i in range(1,n//2+1)}


if __name__=='__main__':
    from collections import Counter
    ss=enumerate_supports()
    print(Counter(map(len,ss)))
    print([x for x in ss if x==min(orbit(x))])
