from schedules import ORDERS
import time
from marker import A, LENGTHS, MENU, books, data, save


def anchor(packet,d,trim,reverse=False):
    # construct incidence matrix by slices
    forward = [0]*83
    backward = [0]*83
    for phase,h in enumerate(d):
        lag = 8-int(h)
        i = trim+(phase-lag-trim)%4
        for row in packet:
            for a,b in zip(row[i::4],row[i+lag::4]):
                forward[a] |= 1<<b
                backward[b] |= 1<<a
    if reverse:
        backward,forward = forward,backward
    scores = []
    for mask in backward:
        ends = 0
        while mask:
            low = mask & -mask
            ends |= forward[low.bit_length()-1]
            mask ^= low
        scores.append(bin(ends).count('1'))
    # Independently collect each pair of labels sharing a predecessor.
    sets = [set() for _ in range(83)]
    for p in packet:
        for t in range(trim,len(p)):
            u = t-8+int(d[t%4])
            if u>=trim:
                if reverse:
                    sets[p[t]].add(p[u])
                else:
                    sets[p[u]].add(p[t])
    shared = [set() for _ in range(83)]
    for group in sets:
        for letter in group:
            shared[letter].update(group)
    assert scores==list(map(len,shared))
    return max(scores),scores.index(max(scores))


def plant(x,d,kind):
    q = [ord(c)%83 for c in 'testme_']
    out = []
    for t,v in enumerate(x):
        a = q[int(d[t%4])-1]
        y = (v+pow(a,kind,83)+12)%83
        q = q[1:]+[y]
        out.append(y)
    return out


def main():
    start = time.perf_counter()
    for lang,texts in books():
        src = [list(map(A.index,s[:n-1])) for s,n in zip(texts,LENGTHS)]
        for _,_,d in MENU[:24]:
            for kind in (2,3):
                w = [plant(b,d,kind) for b in src]
                assert anchor(w,d,0)[0]<=59
                if kind==3:
                    assert len({pow(i,kind,83) for i in range(83)})==83
                    assert anchor(w,d,0,True)[0]<=59
    w = data()[2]
    rows = []
    for d in ORDERS:
        rows.append([d,anchor(w,d,0),anchor(w,d,0,True),anchor(w,d,23),
                     *[anchor(w[:i]+w[i+1:],d,0) for i in range(9)]])
    save('nonlinear.json',rows)
    for group in [rows,[r for r in rows if sorted(r[0])==list('1234')]]:
        print(len(group),[r for r in group if r[0]=='1234'])
        for col in [(1,2),(2,3),(3,4),(4,13)]:
            v = [k for r in group for k,s in r[slice(*col)]]
            print(col,min(v),max(v),sum(k<=59 for k in v))
    print(time.perf_counter()-start)


if __name__=='__main__':
    main()
