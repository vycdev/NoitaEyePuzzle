"""Slot support bounds. No alphabet assignment is inferred."""
import itertools
import json
import time
import trial as t
from audit import OLD

K=(30,45,56)


def schedules():
    for name,key in [('title',t.A),('new',t.B),('old',OLD)]:
        for sign in (1,-1):
            for phase in range(len(key)):
                yield f'{name}/{sign}/{phase}',tuple(key[(phase+sign*i)%len(key)] for i in range(len(key)))
    yield 'end',()


def target(j,i,key):
    return (j+t.ABC.index(key[i%len(key)])+1)%83 if key else 82


def trace(s,key):
    deck=list(range(83))
    uses=[0]*83
    history=[]
    for i,j in enumerate(s):
        idx=deck.pop(j)
        dest=target(j,i,key)
        deck.insert(dest,idx)
        uses[idx]+=1
        # Independently unwind each prior move using index intervals.
        pos=j
        for p,q in reversed(history):
            if pos==q:
                pos=p
            elif p<=pos<q:
                pos+=1
            elif q<pos<=p:
                pos-=1
        assert pos==idx
        shift=ord(key[i%len(key)])-64 if key else 0
        if key and key[i%len(key)] in 'ÅÄÖ':
            shift=27+'ÅÄÖ'.index(key[i%len(key)])
        history.append((j,(j+shift)%83 if key else 82))
        assert history[-1][1]==dest
    return uses


def bound(hist,k):
    return sum(sorted(hist,reverse=True)[k:])


def measures(hist):
    return [sum(x>0 for x in hist),*(bound(hist,k) for k in K),
            sum(hist[30:]),sum(hist[30:68]),bound(hist[30:68],11)]


def control():
    for hist in itertools.product(range(3),repeat=5):
        for k in range(1,5):
            assert bound(hist,k)==min(sum(hist[i] for i in perm[k:]) for perm in itertools.permutations(range(5)))
    texts=list(t.verse())
    for arm in t.MENU:
        seed,key=t.params(arm)
        deck=''.join(dict.fromkeys(seed+t.ABC))
        for text in texts:
            s=t.inverse(text,arm)
            h=trace(s,key if arm[-1]!='E' else ())
            assert h==[text.count(c) for c in deck] and not any(measures(h)[1:])


def main():
    start=time.perf_counter()
    control()
    packet=t.inputs()
    out={}
    for name,key in schedules():
        h=[trace(s[2:],key) for s in packet]
        total=list(map(sum,zip(*h)))
        out[name]=dict(total=measures(total),panels=list(map(measures,h)),counts=total)
    for name in ('new/1/0','new/-1/26','title/1/0','title/-1/12','end'):
        print(name,out[name]['total'])
    for scope in ('new','old','title','end',''):
        rows=[v for k,v in out.items() if k.startswith(scope)]
        panels=[list(map(min,zip(*p))) for p in zip(*(v['panels'] for v in rows))]
        print(scope or 'all',len(rows),list(map(min,zip(*(v['total'] for v in rows)))),
              list(map(sum,zip(*panels))))
        if not scope:
            print(panels)
    elapsed=time.perf_counter()-start
    print(elapsed)
    (t.OUT/'support.json').write_text(json.dumps(dict(seconds=elapsed,schedules=out))+'\n')


if __name__=='__main__':
    main()
