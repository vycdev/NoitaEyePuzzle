from collections import Counter
import json
import time
import random
import hashlib
from marker import MENU, OUT, TMP, data, fifo, save, score, show, shuffle


def other(w, r, arm, n, lead):
    rng = random.Random(int(hashlib.sha256(('W617|%s|%d'%(arm,r)).encode()).hexdigest(),16))
    for panel in w:
        while True:
            z = panel.copy()
            for k in range(len(z)-1,n,-1):
                h = rng.randrange(n,k+1)
                z[k],z[h] = z[h],z[k]
            if z[0]!=lead and all(z[i-1]!=z[i] for i in range(1,len(z))):
                yield z
                break


def lag(m,y):
    word,f,d = m
    history = list(word.encode())
    x = []
    for t,b in enumerate(y):
        a = (b-history[t+int(d[t%4])-1])%83
        history.append(a if f=='x' else b)
        x.append(a)
    return x


def count(packet,wide=False):
    best = 0
    for p in packet:
        n = 0
        for a in p:
            n = n+1 if a<30 or (wide and a>=68) else 0
            if n>best:
                best = n
    return best


def main():
    start = time.perf_counter()
    _,chart,w = data()
    for i in range(136):
        p = [[29]*i+[30]+[0]*i,[2]*i]
        assert score(p)==count(p)==i
    rows = json.loads((OUT/'actual.json').read_text())
    for m,row in zip(MENU,rows):
        p = [lag(m,b) for b in w]
        assert row[:5]==[*m,count(p),count(p,True)]
        assert row[5]==hashlib.sha256(b''.join(map(bytes,p))).hexdigest()
    for arm,k in [('N',0),('P23',23)]:
        matrix = []
        high = -1
        for r in range(1,200):
            p = list(other(w,r,arm,k,chart.index(66)))
            assert p==list(shuffle(w,r,chart.index(66),arm,k))
            line = []
            for j,m in enumerate(MENU):
                x = [lag(m,b) for b in p]
                v = count(x)
                if arm=='P23':
                    assert v==score([fifo(m,b) for b in p])
                if v>high:
                    high,at,printed = v,(r,j),show(j,x)
                line.append(v)
            matrix.append(line)
        if arm=='N':
            assert matrix==json.loads((OUT/'N.json').read_text())
            assert printed==(TMP/'best.txt').read_text()
        else:
            save(arm+'.json',matrix)
            (TMP/'P23.txt').write_text(printed)
        print(arm,high,at,Counter(map(max,matrix)),time.perf_counter()-start,flush=True)


if __name__=='__main__':
    main()
