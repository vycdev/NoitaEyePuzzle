"""Conservative post-3m contamination bounds with one-cell input errors."""
import itertools
import json
import time
from screen import OUT, MENU, ABC, decode, h, verses, data

LENGTHS=(16,24,32,40,48)
PALETTE=set(ABC[:30]+ABC[-15:]+''.join(map(chr,[46,44,33,63,58,59,39,34,45,40])))
TRIPLES=list(itertools.combinations(range(9),3))


def bits(indices):
    return sum(1<<j for j in indices)


def delta(x,y):
    return bits(i for i,(a,b) in enumerate(zip(x,y)) if a!=b)


def change(k,i):
    return k[:i]+ABC[(ABC.index(k[i])+1)%83]+k[i+1:]


def masks(c,arm):
    key,s,b=arm
    m=len(key)
    n=len(c)
    base=decode(c,*arm)
    keys=[bits([j] if b=='C' else range(j,n,m)) for j in range(m)]
    assert keys==[delta(base,decode(c,change(key,j),s,b)) for j in range(m)]
    pulses=[]
    for j in range(n):
        x=c.copy()
        x[j]=(x[j]+1)%83
        support=delta(base,decode(x,*arm))
        assert support==bits(t for t,v in enumerate(h.impulse(n,j,m,s,b)) if v)
        pulses.append(support)
    if b=='C':
        cover=[bits(range(j,min(n,j+2*m),m)) for j in range(n)]
        assert cover==pulses
    else:
        cover=[keys[j] | (bits(range(m if j==m-1 else m+j+1,n,m)) if b=='M' else 0)
               for j in range(m)]
        # Only the late region matters. Before the primer ends, the adjacent
        # input term is absent. Start representatives in generation one.
        late=bits(range(3*m,n))
        cover=[v&late for v in cover]
        assert cover==[v&late for v in pulses[m:2*m]]
        assert all(((v&late)|cover[j%m])==cover[j%m] for j,v in enumerate(pulses))
    return [0]+keys,[0]+cover,pulses


def plants(packet):
    checks=0
    for book in verses():
        for key,s,b in MENU:
            offset=0
            j=len(key)-1
            for row in packet:
                n=len(row)
                text=book[offset:offset+n]
                offset+=n
                c=h.encrypt(text,key,s,b)
                p=list(map(ABC.index,text))
                for i in range(n):
                    y=c.copy()
                    y[i]=(y[i]+17)%83
                    z=decode(y,change(key,j),s,b)
                    chain={j} if b=='C' else set(range(j,n,len(key)))
                    affected=chain|{t for t,v in enumerate(h.impulse(n,i,len(key),s,b)) if v}
                    assert all(p[t]==z[t] for t in range(n) if t not in affected)
                    checks+=1
    return checks


def minima(text,start,length,keys,cover):
    # For each possible shared primer location, minimize the number of unmasked
    # exceptions over all local windows, with and without a ciphertext pulse.
    bad=bits(i for i,ch in enumerate(text) if ch not in PALETTE)
    windows=[bad & (((1<<length)-1)<<t) for t in range(start,len(text)-length+1)]
    out=[]
    for k in keys:
        left={w & ~k for w in windows}
        clean=min(bin(w).count('1') for w in left)
        pulse=min(bin(w & ~a).count('1') for w in left for a in cover)
        out.append((clean,pulse))
    return out


def replay(text,start,length,keys,pulses):
    # All ciphertext locations, no dominance reduction. Remove the union of
    # supports globally before sliding the window. Costs floor out at zero.
    bad={t for t,ch in enumerate(text) if ch not in PALETTE and t>=start}
    windows=[bits(i for i in bad if j<=i<j+length) for j in range(start,len(text)-length+1)]
    out=[]
    for k in keys:
        trials=[]
        for x in [0]+pulses:
            omit=k|x
            trials.append(min(bin(v | omit).count('1') for v in windows)-bin(omit).count('1'))
        out.append((trials[0],min(trials)))
    return out


def main():
    start=time.perf_counter()
    packet=data()[2]
    fixtures=plants(packet)
    print('plants',fixtures,flush=True)
    literal={tuple(map(int,r.split()[:4])):r.split()[4] for r in
             (OUT/'linked2.txt').read_text().splitlines()}
    report=[]
    for index,arm in enumerate(MENU):
        m=len(arm[0])
        inputs=[(h.strands(c,*arm),masks(c,arm)) for c in packet]
        for length in LENGTHS:
            rows=[]
            for text,(keys,cover,pulses) in inputs:
                a=minima(text,3*m,length,keys,cover)
                assert a==replay(text,3*m,length,keys,pulses)
                rows.append(a)
            counts=[]
            for keyerr,cterr in [(0,0),(1,0),(0,1),(1,1)]:
                best=[min(sum(rows[i][j][cterr] for i in triple)
                          for j in range(m+1 if keyerr else 1)) for triple in TRIPLES]
                if not keyerr and not cterr:
                    assert ''.join(str(int(v<=3)) for v in best)==literal[index,55,length,3]
                counts.append([min(best),sum(v<=3 for v in best)])
            report.append(dict(arm=index,length=length,results=counts))
        print(index,time.perf_counter()-start,flush=True)
    (OUT/'faults.json').write_text(json.dumps(report)+'\n')
    for length in LENGTHS:
        chunk=[v['results'] for v in report if v['length']==length]
        print(length,[(min(x[0] for x in col),sum(x[1] for x in col)) for col in zip(*chunk)])


if __name__=='__main__':
    main()
