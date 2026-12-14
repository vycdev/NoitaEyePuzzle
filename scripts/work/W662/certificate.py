"""Exact synthetic-only post-reading check. Never used to select or change a ticket."""
import hashlib
from collections import Counter
from itertools import product


def codebooks():
    for a,b in product(range(1,9),repeat=2):
        # Exhaust the zero-carry map once, then use translation.
        f = [(x+a*y)%82*82+(y+b*(x+a*y))%82 for x,y in product(range(82),repeat=2)]
        inv = [None]*len(f)
        for i,j in enumerate(f):
            assert inv[j] is None
            inv[j] = i
        yield (a,b),(a,f,False),(a,inv,True)


def convert(row,lookup):
    a,table,back = lookup
    u = v = 0
    data = bytearray()
    for x,y in zip(row[::2],row[1::2]):
        if back:
            i,j = divmod(table[82*x+y],82)
            data.extend(((i-u)%82,(j-v)%82))
            u,v = x,y
        else:
            u,v = divmod(table[82*((x+u)%82)+(y+v)%82],82)
            data.extend((u,v))
    if len(row)%2:
        shift = table[82*u+v]//82 if not back else (u+a*v)%82
        data.append((row[-1]-shift if back else row[-1]+shift)%82)
    return bytes(data)


def encode(row,f):
    result=[66]
    for tick,x in enumerate(convert(row[1:],f),1):
        pool=list(range(83))
        pool.remove(result[-1])
        result.append(pool[(x+17*tick)%82])
    return bytes(result)


def unclock(row):
    assert row[0]==66
    data=[]
    for t in range(1,len(row)):
        assert row[t]!=row[t-1] and row[t] in range(83)
        rank=sum(x!=row[t-1] for x in range(row[t]))
        data.append((rank-17*t)%82)
    return bytes(data)


def arguments(books):
    for lang,n in [('EN',26),('FI',29)]:
        freq=Counter()
        totals=Counter()
        for k in range(1,17):
            s=books[lang][k]
            freq.update(s[j:j+4] for j in range(len(s)-3))
        for q,t in freq.items():
            totals[q[:-1]]+=t
        yield lang,n,freq,totals


def likelihood(rows,table):
    lang,n,freq,totals=table
    num,den=1,1
    invalid=0
    for row in rows:
        for i in range(len(row)-3):
            q=row[i:i+4]
            if max(q)>=n:
                invalid+=1
            else:
                num*=freq[q]+1
                den*=totals[q[:3]]+n
    return num,den*10**(9*invalid)


def certify(wires,outputs,parents,books):
    stats=list(arguments(books))
    maps=list(codebooks())
    result=[]
    for wire,out,parent in zip(wires,outputs,parents):
        original=list(map(bytes,wire))
        ranks=list(map(unclock,wire))
        o=out['offer']
        goal=None
        if parent:
            goal=list(map(bytes,parent['plain']))
            a,b,h=parent['key']
            encoder=next(f for k,f,_ in maps if k==(a,b))
            assert all(row[0]==h for row in goal)
            assert [encode(t,encoder) for t in goal]==original
        best=(0,1)
        top=[]
        hist=Counter()
        suffixes=set()
        label_count=0
        differences=[]
        checked=False
        for pair,f,inv in maps:
            tails=tuple(convert(r,inv) for r in ranks)
            suffixes.add(tails)
            if goal:
                wrong=sum(x!=y for u,v in zip(tails,goal) for x,y in zip(u,v[1:]))
                hist[wrong]+=1
                hist[wrong+9]+=28
            if o and list(pair)==o['key'][:2]:
                h=o['key'][2]
                text=[bytes([h])+t for t in tails]
                assert text==list(map(bytes,o['text']))
                assert [encode(t,f) for t in text]==original
                checked=True
                if goal:
                    differences=[[i,j,x,y] for i,(r,s) in enumerate(zip(goal,text))
                                 for j,(x,y) in enumerate(zip(r,s)) if x!=y]
            for table in stats:
                num,den=likelihood(tails,table)
                for h in range(29):
                    label_count+=1
                    n,d=likelihood([bytes([h])+t[:3] for t in tails],table)
                    n*=num
                    d*=den
                    diff=n*best[1]-best[0]*d
                    if diff>0:
                        best=n,d
                        top=[]
                    if diff>=0:
                        top.append([*pair,h,table[0]])
        assert checked==bool(o) and label_count==3712
        keys=sorted({tuple(t[:3]) for t in top})
        match=out['winners']==list(map(list,keys))
        if o:
            match=match and top[0]==[*o['key'],o['language']]
        result.append(dict(exact_agreement=match,top=top,distinct=29*len(suffixes),
            letters={str(n):n*sum(max(map(max,s))<n for s in suffixes) for n in (26,29)},
            histogram={str(k):v for k,v in hist.items()},residuals=differences,verified=checked,
            panel_sha256=[hashlib.sha256(w).hexdigest() for w in original]))
    return result
