"""N support: Hall certificates or synthetic packets with exact counts."""
from collections import Counter
import json,time
from screen import inputs,menu,legal,scan,OUT,rng,pairs_ok


def allocate(ts,ys):
    counts = [Counter(y[1:]) for y in ys]
    D = {c:[v for v in range(83) if all(u[v]>=t.count(c) for u,t in zip(counts,ts))]
         for c in sorted(set(''.join(ts)))}
    owner = {}
    def place(c,ranks,letters):
        letters.add(c)
        for v in D[c]:
            if v in ranks:
                continue
            ranks.add(v)
            if v not in owner or place(owner[v],ranks,letters):
                owner[v]=c
                return True
        return False
    for c in sorted(D,key=lambda c:len(D[c])):
        ranks,letters=set(),set()
        if not place(c,ranks,letters):
            union = set().union(*(D[z] for z in letters))
            assert union==ranks and len(union)<len(letters)
            return None,dict(deficit=''.join(sorted(letters)),available=len(union))
    return {c:v for v,c in owner.items()},None


def construct(t,y,d,r):
    block = [d[c] for c in t]
    rest = list(y[1:])
    for v in block:
        rest.remove(v)
    # Interior start avoids forcing the first rank away from 66.
    for _ in range(10000):
        r.shuffle(rest)
        i = len(rest)//2
        x = (66,*rest[:i],*block,*rest[i:])
        if legal(x):
            assert Counter(x)==Counter(y)
            return x,i+1
    raise AssertionError('no witness constructed')


def main():
    start = time.monotonic()
    xs = inputs()
    results = {}
    for z,(key,a,b,h) in enumerate(menu()):
        rows = {}
        for p,x in enumerate(xs):
            for q,y in enumerate(xs):
                if (p==q)!=bool(h):
                    continue
                r = rng('support',81*z+9*p+q+1)
                ts,ys = ([a+b[h:]],[x]) if h else ([a,b],[x,y])
                d,error = allocate(ts,ys)
                if d is not None:
                    zs = xs.copy()
                    zs[p],i = construct(ts[0],x,d,r)
                    if h:
                        j = i+len(a)-h
                    else:
                        zs[q],j = construct(b,y,d,r)
                    assert pairs_ok(a+b[h:],zs[p][i:i+len(a)]+zs[q][j+h:j+len(b)])
                    assert (p,i,q,j) in scan(zs,a,b,h,True)['full']
                    error = dict(witness=[i,j])
                rows[f'{p},{q}']=error
        results[key]=rows
        print(key,Counter(v.get('deficit','yes') for v in rows.values()),flush=True)
    results['elapsed']=time.monotonic()-start
    print(results['elapsed'])
    (OUT/'support.json').write_text(json.dumps(results,indent=2)+'\n')


if __name__ == '__main__':
    main()
