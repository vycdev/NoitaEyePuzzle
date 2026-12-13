"""Minimum wire substitutions with fixed supplied keys. No traceback."""
import itertools, time
from functools import lru_cache
from trial import A, MENU, LENGTHS, books, eyes, save, replay, decode

CLEAN = tuple(range(30))
WIDE = tuple(i for i,c in enumerate(A) if c.isalpha() or c in " .,!?-':;")


@lru_cache(None)
def kernel(setting,t,palette):
    word, direction, sign, driver = setting
    key = [sign*(ord(c)-64) for c in word[::direction]]
    arcs = []
    for i,k in enumerate(key):
        dest = set()
        for x in palette:
            y = (x+k+t)%83
            dest.add((i+1+(x if driver=='x' else y))%len(word))
        arcs.append(sorted(dest))
    return arcs


def forward(setting,y,palette,windows):
    _,path = decode(setting,y)
    n = len(setting[0])
    table = replay.transitions(setting)
    layers = []
    for t,v in enumerate(y):
        outgoing = kernel(setting,t%83,palette)
        layer = []
        for i,row in enumerate(outgoing):
            x,j = table[t%83][i][v]
            layer.append([(k,int(k!=j or x not in palette)) for k in row])
        layers.append(layer)
    by_length = [999]*(len(y)+1)
    for start in (range(len(y)) if windows else [0]):
        costs = [1 if start else 999]*n
        costs[path[start]] = 0
        for L,edges in enumerate(layers[start:],1):
            after = [999]*n
            for i,c in enumerate(costs):
                if c>=999:
                    continue
                for j,price in edges[i]:
                    if c+price<after[j]:
                        after[j] = c+price
            costs = after
            m = min(costs)
            by_length[L] = min(by_length[L],m)
            if start and L>=24 and m>1:
                break
    if not windows:
        return by_length[-1]
    return [by_length[-1],by_length[24],max(k for k,v in enumerate(by_length) if v<=1)]


def backward(setting,y,palette,windows):
    # Enumerate emissions anew. Backward state includes suffix price and
    # longest clean extension under zero and one remaining errors.
    w,d,s,driver = setting
    n = len(w)
    path = replay.inverse(setting,y)[1]
    table = []
    for t,v in enumerate(y):
        layer = []
        for i in range(n):
            key = A.index(w[i if d==1 else n-1-i])+1
            layer.append([((i+1+(x if driver=='x' else z))%n,int(z!=v))
                          for x in palette for z in [(t+x+s*key)%83]])
        table.append(layer)
    best24 = 999
    longest = 0
    full = zero = one = [0]*n
    for t in reversed(range(len(y))):
        layer = table[t]
        full = [min(full[j]+p for j,p in row) for row in layer]
        if windows:
            one = [1+max(zero[j] if p else one[j] for j,p in row) for row in layer]
            zero = [max([0]+[1+zero[j] for j,p in row if not p]) for row in layer]
            longest = max(longest,one[path[t]],max(zero) if t else 0)
            if t+24<=len(y):
                suffix = [0]*n
                for step in reversed(table[t:t+24]):
                    suffix = [min(suffix[j]+p for j,p in row) for row in step]
                best24 = min(best24,suffix[path[t]],1+min(suffix) if t else 999)
    return [full[0],best24,longest] if windows else full[0]


def verify(setting):
    for sample in ([0,82,2],[77,74,69],[11,22,33]):
        exact = min(sum(a!=b for a,b in zip(replay.forward(setting,x),sample))
                    for x in itertools.product(CLEAN,repeat=3))
        assert exact==forward(setting,sample,CLEAN,False)==backward(setting,sample,CLEAN,False)
    bad = [((60 if setting[2]==1 else 40)+t)%83 for t in range(24)]
    assert forward(setting,bad,CLEAN,True)==backward(setting,bad,CLEAN,True)==[24,24,1]


def main():
    start = time.perf_counter()
    packet = eyes()[2]
    results = []
    for m in MENU:
        verify(m)
        for lang,texts in books():
            for n,s in zip(LENGTHS,texts):
                wire = replay.forward(m,[A.index(c) for c in s[:n-1]])
                assert forward(m,wire,CLEAN,False)==0
        rows = []
        for y in packet:
            a = forward(m,y,CLEAN,True)
            b = forward(m,y,WIDE,False)
            assert a==backward(m,y,CLEAN,True) and b==backward(m,y,WIDE,False)
            rows.append(a+[b])
        results.append(rows)
        print(len(results)-1,[f(c) for f,c in zip([sum,min,max,sum],zip(*rows))],flush=True)
    save('errors.json',results)
    print(len(WIDE),time.perf_counter()-start)


if __name__=='__main__':
    main()
