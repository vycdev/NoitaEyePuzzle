"""Parse arbitrary spelling under a global length code per payload."""
from itertools import product
from collections import Counter
from time import perf_counter
from common import *

LIB=c.CDLL(str(BULK/'marker.dylib'))
LIB.both.restype=None
Callback=c.CFUNCTYPE(None,c.c_uint64,c.c_uint64,c.c_int)


def paths(y,m,rule,collect=False):
    x=y[::-1] if rule.startswith('post') else y
    mod=5 if rule.endswith('5') else 127
    a,b=(c.c_uint64*87)(),(c.c_uint64*87)()
    hits=[]
    cb=Callback(lambda lo,hi,k: hits.append((lo+(hi<<64),k)))
    LIB.both(x,len(x),m,mod,a,b,cb if collect else None)
    assert list(a)==list(b) and a[0]==sum(a[3:])
    assert not collect or len(hits)==a[0]
    return dict(count=a[0],digest=list(a[1:3]),signs={k:v for k,v in enumerate(a[3:]) if v}),hits


def brute(y,m,rule):
    x=y[::-1] if rule.startswith('post') else y
    mod=5 if rule.endswith('5') else 127
    hits=[]
    for mask in range(1,1<<len(x)):
        pos=[i for i in range(len(x)) if mask>>i&1]
        if pos[0]>m: continue
        signs={x[i] for i in pos}
        if any(v in signs and not (mask>>i&1) for i,v in enumerate(x)):continue
        gaps=[b-a-1 for a,b in zip(pos,pos[1:])]
        if any(not 1<=k<=m for k in gaps):continue
        for end in range(max(1,len(x)-1-pos[-1]),m+1):
            lengths=gaps+[end]
            if all((x[p]==x[q])==(lengths[i]%mod==lengths[j]%mod)
                   for i,p in enumerate(pos) for j,q in enumerate(pos)):
                hits.append((sum(1<<v for v in signs),end))
    return sorted(hits)


def tiny():
    count=0
    for n in range(3,8):
        for row in product(range(3),repeat=n):
            if any(a==b for a,b in zip(row,row[1:])):continue
            for m in {2,n-1}:
                for rule in RULES:
                    y=bytes(row)
                    assert sorted(paths(y,m,rule,True)[1])==brute(y,m,rule)
                    count+=1
    return count


def inventory(lang):
    runos=book(lang)
    abc=alphabet(runos)
    words={w for r in runos for w in r}
    m=max(map(len,words))
    flags={a for w in words for a,b in zip(w,w[1:]) if a==b}
    counts={}
    for rule in RULES:
        values=set(b''.join(wordcode(w,rule,abc) for w in words))
        counts[rule]=len(values)
        assert len(values)==len(abc)+len(flags)+len({len(w)%(5 if '5' in rule else 127) for w in words})
    return dict(M=m,alphabet=len(abc),flags=''.join(sorted(flags)),inventory=counts)


if __name__=='__main__':
    t=perf_counter()
    checks=tiny()
    packet,_=eyes()
    distinct=[len(set(y)) for y in packet]
    assert distinct==[sum(1 for _ in groupby(sorted(y))) for y in packet]
    print('tiny',checks,'distinct',distinct,flush=True)
    data={}
    for lang in LANGS:
        info=inventory(lang)
        print(info,flush=True)
        for rule in RULES:
            rows=[paths(y,info['M'],rule)[0] for y in packet]
            info[rule]=rows
            print(lang,rule,[r['count'] for r in rows],perf_counter()-t,flush=True)
        data[lang]=info
    dump('markers.json',dict(tiny=checks,distinct=distinct,results=data,seconds=perf_counter()-t))
