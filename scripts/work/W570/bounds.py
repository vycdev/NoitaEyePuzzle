"""Transposition-independent counts, checked by Hall's theorem and direct matching."""
from itertools import product, permutations
from collections import Counter
import json, time, re
import trial570 as t
import replay, power

sets={'U':t.A[:30], 'P':t.A[:30]+".,'?!:\"-", 'L':''.join(c for c in t.A if c.isalpha() or c==' ')}

def allowed(chars):
    return {t.A.index(c) for c in chars}

def hall(x,shifts,chars):
    # A shift subset's neighborhood is the union of reachable occurrence sets.
    freq=Counter(shifts)
    neigh=[sum(1<<j for j,c in enumerate(x) if (c-k)%83 in chars) for k in freq]
    unions=[(0,0)]
    for m,n in zip(neigh,freq.values()):
        unions += [(u|m,v+n) for u,v in unions]
    return (len(x)-bin(unions[-1][0]).count('1'),max(v-bin(u).count('1') for u,v in unions))

def matching(x,shifts,chars):
    slots={c:[j for j,k in enumerate(shifts) if c in {(a+k)%83 for a in chars}] for c in set(x)}
    occupied=[None]*len(x)
    def augment(c,seen):
        for j in slots[c]:
            if j in seen: continue
            seen.add(j)
            if occupied[j] is None or augment(occupied[j],seen):
                occupied[j]=c
                return True
        return False
    return sum(not slots[c] for c in x),sum(not augment(c,set()) for c in x)

def fixed(x,key,b,chars):
    txt=replay.read(x,key,b)
    runs=re.findall('['+re.escape(chars)+']+',txt)
    result=(sum(c not in chars for c in txt),max(map(len,runs),default=0))
    u=allowed(chars)
    bad=[i for i,y in enumerate(t.dec(x,key,b)) if y not in u]
    assert result==(len(bad),max(j-i-1 for i,j in zip([-1]+bad,bad+[len(x)])))
    return result

def tiny():
    rand=t.rng('tiny',0)
    for i in range(120):
        n=1+i%7
        x=rand.choices(range(83),k=n)
        shifts=rand.choices(range(-25,26),k=n)
        chars=allowed(list(sets.values())[i%3])
        v=hall(x,shifts,chars)
        assert v==matching(x,shifts,chars)
        assert v[1]==min(sum((c-s)%83 not in chars for c,s in zip(x,p)) for p in permutations(shifts))

def schedule(k,n,sign):
    return [sign*(ord(k[i%len(k)])-65) for i in range(n)]

def main():
    before=time.monotonic()
    tiny()
    xs=replay.source()
    assert sum(map(len,xs))==1018
    report={}
    for tag,chars in sets.items():
        u=allowed(chars)
        anyaz={}
        for sign in [1,-1]:
            reach={(v+sign*k)%83 for v in u for k in range(26)}
            assert set(range(83))-reach=={x for x in range(83) if all(t.A[(x-sign*y)%83] not in chars for y in range(26))}
            anyaz[sign]=dict(unreachable=sorted(set(range(83))-reach),counts=[sum(c not in reach for c in x) for x in xs])
        print(tag,[(s,sum(v['counts']),v['counts']) for s,v in anyaz.items()],flush=True)
        rows=[]
        for key in t.keys:
            routes={b:[fixed(x,key,b,chars) for x in xs] for b in t.routes}
            for sign in [1,-1]:
                bounds=[]
                for x in xs:
                    shift=schedule(key,len(x),sign)
                    h=hall(x,shift,u)
                    assert h==matching(x,shift,u)
                    bounds.append(h)
                if sign==1:
                    assert all(v[0]>=h[1] for vals in routes.values() for v,h in zip(vals,bounds))
                rows.append(dict(key=key,sign=sign,bounds=bounds,fixed=routes if sign==1 else None))
                print(key,sign,*map(sum,zip(*bounds)),min(h[1] for h in bounds),
                      [(sum(z for z,_ in vals),max(l for _,l in vals)) for vals in routes.values()] if sign==1 else '',flush=True)
        report[tag]=dict(anyaz=anyaz,rows=rows)
    count=0
    for _,v in power.texts():
        for k,b in product(t.keys,t.routes):
            _,packet=power.make(v,k,b)
            for x in packet:
                s=schedule(k,len(x),1)
                assert hall(x,s,allowed(sets['U']))==(0,0)
                count+=1
    report.update(tiny=120,controls=count,seconds=time.monotonic()-before)
    print(report['seconds'])
    (t.out/'bounds.json').write_text(json.dumps(report,ensure_ascii=False)+'\n')

if __name__=='__main__': main()
