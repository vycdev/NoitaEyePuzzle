"""Count nominal h and distinct schedules over a specified horizon. No eye-key decisions here."""
from collections import Counter
import json
from common import L, OUT, registry, save


def shapes(words,n):
    keys = set()
    for w in words:
        keys.add(tuple((ord(w[j%len(w)])-ord(w[0]))%82 for j in range(n)))
    return keys


def memberships(ks,limit):
    count=Counter()
    for k in ks:
        ds=[d for d in range(1,limit+1) if len({(x-y)%82 for x,y in zip(k[d:],k)})==1]
        if k[limit+1:]==k[:-limit-1]:
            ds.append(limit+1)
        count[''.join(map(str,ds)) or '-']+=1
    return count


def distinct(ks,limit):
    # Disjoint primitive periods of first differences. The extra flat period
    # (4 or 7) overlaps on proper divisor periods with vanishing full drift.
    table=memberships(ks,limit)
    primitive={}
    for d in range(1,limit+1):
        primitive[d]=82**d-sum(v for j,v in primitive.items() if d%j==0)
    if limit==3:
        # period 2 differences summing to zero twice, including constants
        overlap=2*82**2
    else:
        assert limit==6
        overlap=82
    n=82*sum(primitive.values())+82**(limit+1)-overlap+82*table['-']
    return dict(orbits=len(ks),membership=table,unique=n)


def run():
    words=registry()
    ks=shapes(words,33)
    primary=distinct(ks,3)
    assert primary['unique']==json.loads((OUT/'literal.json').read_text())['registry']['unique_h']
    extended=distinct(ks,6)
    lengths={len(w)-f for w in L.load() for f in (1,3)}
    unlimited={n:distinct(shapes(words,n),3) for n in sorted(lengths)}
    save('aliases',dict(primary=primary,extended=extended,unlimited=unlimited))
    print(primary,extended)
    print([(n,v['unique']) for n,v in unlimited.items()])


if __name__=='__main__':run()
