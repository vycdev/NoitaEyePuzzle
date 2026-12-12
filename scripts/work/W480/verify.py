"""CSV-only, unpruned circular alignment replay and primary break summary."""
from screen import OUT, replay_data, json, perf_counter
from itertools import product
from bisect import bisect_left
from functools import lru_cache


@lru_cache(None)
def rank(v,o):
    def left(x):
        a,b,c = x//25,x//5%5,x%5
        return (b,c,a) if o else (a,c,b)
    return bisect_left(sorted(map(left,range(83))),left(v))


def cyclic(w):
    # Rotate to start at the least element. Reversal covers descending.
    if len(set(w))<len(w):
        return False
    i = w.index(min(w))
    return w[i:]+w[:i]==sorted(w)


def pairs(a,b):
    hits = []
    for i,j,s,q in product(range(13),range(13),[1,-1],[1,-1]):
        z = [None]*24
        z[::2] = a[i:i+12][::s]
        z[1::2] = b[j:j+12][::q]
        if cyclic(z) or cyclic(z[::-1]):
            hits.append((i,j,s,q))
    return hits


def main():
    start = perf_counter()
    for i,j,s,q in product([0,5,12],[0,9,12],[1,-1],[1,-1]):
        z = [(78+2*k)%83 for k in range(24)]
        a = [50]*24
        b = [51]*24
        a[i:i+12] = z[::2][::s]
        b[j:j+12] = z[1::2][::q]
        assert (i,j,s,q) in pairs(a,b)
        b[j+3],b[j+4] = b[j+4],b[j+3]
        assert (i,j,s,q) not in pairs(a,b)
    t,windows = replay_data()
    ref = json.loads((OUT/'screen.json').read_text())['windows']
    count = 0
    # Every ordered panel pair, not just the first choice
    for name,rows in windows.items():
        d = int(name[1:].split('.')[0])
        for label,w in rows.items():
            r = [[v for v,o in w],[rank(v,o) for v,o in w]]
            assert r==ref[name]['examples'][label]['ranks']
            if name[0]=='H':
                for z in r:
                    for i in range(len(z)-11):
                        assert not cyclic(z[i:i+12]) and not cyclic(z[i:i+12][::-1])
            else:
                u,v = label.split('-')
                for f in [lambda x,y:x,rank]:
                    a,b = [[f(*x) for x in t[n][d:d+24]] for n in (u,v)]
                    for z in (a,b):
                        for i in range(13):
                            assert not cyclic(z[i:i+12]) and not cyclic(z[i:i+12][::-1])
                    assert not pairs(a,b)
                    count+=13*13*4
    print(count,'ordered panel-pair chart alignments verified',perf_counter()-start)
    for k,item in ref.items():
        a,b = item['minimum']
        print(k,''.join(str(a[i]) for i in (0,3)),''.join(str(b[i]) for i in (0,3)),
              min(x['distinct'] for x in item['examples'].values()))


if __name__=='__main__':
    main()
