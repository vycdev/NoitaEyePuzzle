"""No transition crosses a panel. Only each exit cursor persists."""
from itertools import permutations
from time import perf_counter
from collections import Counter

from run636 import eyes, lists, save


def period(w):
    # The first nontrivial self-overlap is the least period.
    k = next(i for i in range(1,len(w)+1) if w.startswith(w[i:]))
    border = [0]*len(w)
    for i in range(1,len(w)):
        h = border[i-1]
        while h and w[h]!=w[i]:
            h = border[h-1]
        border[i] = h+int(w[h]==w[i])
    assert k==len(w)-border[-1]
    return k


def check(packet,t,order,total):
    table = lists(packet,t)
    words = []
    for rows in table:
        stream = [a for p in order for a in rows[p]]
        k = next(h for h in range(1,len(stream)+1)
                 if all(v==stream[j%h] for j,v in enumerate(stream)))
        words.append(stream[:k])
    assert sum(map(len,words))==total
    pos = [0]*83
    for p in order:
        x = packet[p][t]
        for y in packet[p][t+1:]:
            w = words[x]
            assert y==w[pos[x]%len(w)]
            pos[x]+=1
            x = y
    return words


def scores(rows,orders):
    active = bytes(i for i,r in enumerate(rows) if r)
    deleted = bytes(i for i,r in enumerate(rows) if not r)
    parts = list(map(bytes,rows))
    values = {}
    for ids in permutations(active):
        w = b''.join(map(parts.__getitem__,ids))
        values[bytes(ids)] = period(w)
    return [values[o.translate(None,deleted)] for o in orders]


def main():
    start = perf_counter()
    packet = eyes()
    orders = [bytes(o) for o in permutations(range(9))]
    totals = [0]*len(orders)
    source66 = None
    for i,rows in enumerate(lists(packet,0)):
        v = scores(rows,orders)
        if i==66:
            source66 = v
        totals = [a+b for a,b in zip(totals,v)]
    for t in (0,1):
        if t:
            payload = lists(packet,1)
            assert all(i==66 or r==payload[i] for i,r in enumerate(lists(packet,0)))
            totals = [a-b+c for a,b,c in zip(totals,source66,scores(payload[66],orders))]
        best = min(totals)
        first = list(orders[totals.index(best)])
        print(t,totals[0],best,totals.count(best),max(totals),first)
        save('carry'+str(t),dict(natural=totals[0],best=best,first=first,
                                  histogram=Counter(totals),
                                  natural_words=check(packet,t,orders[0],totals[0]),
                                  best_words=check(packet,t,first,best)))
    print(perf_counter()-start)


if __name__=='__main__':
    main()
