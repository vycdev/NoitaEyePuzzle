"""All seven-slot phase schedules. Two-step capacity independent of origin."""
from collections import Counter
import itertools
import time
from marker import A, LENGTHS, MENU, books, circle, data, save
from numbering import graph

ORDERS = list(map(''.join,itertools.product('1234567',repeat=4)))


def phase_counts(w):
    return [len({y for p in w for t,y in enumerate(p) if t>=7 and t%4==j}) for j in range(4)]


def reach(e):
    masks = [[0]*83 for _ in range(2)]
    for u,v in e:
        masks[0][u] |= 1<<v
        masks[1][v] |= 1<<u
    best = (-1,)
    for i,adj in enumerate(masks):
        for u,a in enumerate(adj):
            left = right = 0
            while a:
                v = (a&-a).bit_length()-1
                a &= a-1
                left |= masks[0][v]
                right |= masks[1][v]
            best = max(best,(bin(left).count('1'),u,i,0),(bin(right).count('1'),u,i,1))
    return best


def verify(w,d,witness):
    # Rebuild edges by separate residue-class slices and replay the proof.
    count,u,i,j = witness
    arcs = []
    for t,digit in enumerate(d):
        lag = 8-int(digit)
        k = lag+(t-lag)%4
        for b in w:
            arcs.extend(zip(b[k-lag::4],b[k::4]))
    mids = {edge[1-i] for edge in arcs if edge[i]==u}
    ends = {edge[1-j] for edge in arcs if edge[j] in mids}
    assert len(ends)==count


def mixed(src,d,feed,seed):
    w = []
    for row in src:
        q = seed.copy()
        p = []
        for t,x in enumerate(row):
            h = q[int(d[t%4])-1]
            y = (x+h)%83
            if t>=8-int(d[t%4]):
                u = t-8+int(d[t%4])
                if feed[u%4]=='x':
                    assert h==row[u] and y<59
                else:
                    assert h==p[u] and (y-p[u])%83<30
            q.pop(0)
            q.append(x if feed[t%4]=='x' else y)
            p.append(y)
        w.append(p)
    return w


def main():
    start = time.perf_counter()
    for lang,texts in books():
        src = [list(map(A.index,s[:n-1])) for s,n in zip(texts,LENGTHS)]
        for m in MENU:
            p = mixed(src,m[2],m[1]*4,[ord(ch)%83 for ch in m[0]])
            assert p==[circle(m,x,True)[0] for x in src]
            if m[1]=='y':
                assert reach(graph(p,m[2]))[0]<=59
            else:
                assert max(phase_counts(p))<=59
        for j,d in enumerate(ORDERS):
            feed = ''.join('xy'[(j>>k)&1] for k in range(4))
            p = mixed(src,d,feed,list(range(7)))
            for t,n in enumerate(phase_counts(p)):
                assert n<=59 or feed[(t+int(d[t]))%4]=='y'
        print(lang,'passes',time.perf_counter()-start,flush=True)
    w = data()[2]
    counts = phase_counts(w)
    assert min(counts)>59
    assert counts==[len(set(itertools.chain(*(p[8+phase::4] for p in w))) |
                         ({p[7] for p in w} if phase==3 else set())) for phase in range(4)]
    rows = []
    for d in ORDERS:
        parents = {(t+int(v))%4 for t,v in enumerate(d)}
        schedules = sum(all(f[k]=='y' for k in parents) for f in itertools.product('xy',repeat=4))
        assert schedules==2**(4-len(parents))
        e = graph(w,d)
        v = reach(e)
        verify(w,d,v)
        rows.append([d,schedules,*v])
    save('schedules.json',rows)
    print('phases',counts,'remaining',sum(r[1] for r in rows))
    for group in [rows,[r for r in rows if sorted(r[0])==list('1234')]]:
        print(len(group),Counter(r[2] for r in group),min(group,key=lambda r:r[2]),[r for r in group if r[0]=='1234'])
    print('open',sum(r[2]<=59 for r in rows),time.perf_counter()-start)


if __name__=='__main__':
    main()
