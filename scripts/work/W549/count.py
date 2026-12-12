"""Count high-digit covers by cardinality, without enumerating label assignments."""
from collections import defaultdict, Counter
import itertools
import audit
from trial import MENU,tag


def polynomial(rows,n,q):
    future=[0]
    for row in rows[::-1]:
        future.append(future[-1]|row)
    assert future[-1]==(1<<n)-1
    states={(0,0,0):1}
    for i,mask in enumerate(rows):
        remain=future[~(i+1)]
        leaving=mask&~remain
        dest=defaultdict(int)
        for (used,covered,miss),count in states.items():
            for take in (0,1):
                if not q-(n-i-1)<=used+take<=q:
                    continue
                new=covered|mask if take else covered
                gone=miss+bin(leaving&~new).count('1')
                if gone<=1:
                    dest[used+take,new&remain,gone]+=count
        states=dest
    return [states.get((q,0,m),0) for m in (0,1)]


def tiny():
    count=0
    for n in range(1,4):
        for rows in itertools.product(range(1,1<<n),repeat=n):
            for q in range(n+1):
                if not all(any(r>>j&1 for r in rows) for j in range(n)):
                    continue
                expected=Counter()
                for subset in itertools.combinations(rows,q):
                    v=0
                    for r in subset:
                        v|=r
                    expected[n-bin(v).count('1')]+=1
                assert polynomial(rows,n,q)==[expected[0],expected[1]]
                count+=1
    return count


def totals():
    maps,_=audit.transforms()
    out={}
    for forward in (-4649,9194,-9194):
        table=maps[tag(('D',forward,False))]
        rows=[0]*83
        for src,dst in table.items():
            if len(src)==2:
                rows[src[0]]|=1<<dst[0]
        out[forward]=polynomial(rows,83,30)
    return out


if __name__=='__main__':
    print(tiny(),totals())
