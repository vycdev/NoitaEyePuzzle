"""Necessary conditions on repeated output labels. Never construct a fitted list."""
from itertools import combinations, permutations, product
from functools import lru_cache
import json,time
import trial as T
import replay as R

A=T.A
SETS=[set(range(30)),set(range(30))|set(map(A.index,".,!?'\":-")),
      {i for i,c in enumerate(A) if c==' ' or c.isalpha()}]


def pairs(x):
    prev={}
    for j,c in enumerate(x):
        if c in prev:
            yield prev[c],j
        prev[c]=j


@lru_cache(None)
def sums(word,n):
    whole,r=divmod(n,len(word))
    return {whole*sum(word)+sum(s) for s in combinations(word,r)}


def domain(x,i,j,k,b,r,m=83,free=False):
    sign=1-2*b
    edge=(m-1)*b
    d=j-i
    if r:
        shifts=sums(k,d+1) if free else [sum(k[t%len(k)] for t in range(i,j+1))]
        delta=range(d)
    else:
        shifts=set(k) if free else [k[j%len(k)]]
        delta=[len(set(x[i+1:j]))]
    return {(edge+sign*a-z)%m for z in shifts for a in delta}


@lru_cache(None)
def possible(k,n):
    # Polynomial product indexed by count, a bit per possible sum
    a=[1]
    for v in k:
        a=[u|(w<<v) for u,w in zip(a+[0],[0]+a)]
    bits=a[n%len(k)]
    return [s+sum(k)*(n//len(k)) for s in range(bits.bit_length()) if (bits>>s)&1]


@lru_cache(None)
def advance(m,b,p):
    opts=set()
    for q in range(m):
        if p==q:
            continue
        row=list(range(m))
        card=row.pop(q)
        row.insert((m-1)*b,card)
        opts.add(row.index(p))
    return opts


@lru_cache(None)
def drift(m,b,d):
    if d==1:
        return {(m-1)*b}
    steps={v-p for p in range(m) for v in advance(m,b,p)}
    return {(p+s)%m for p in drift(m,b,d-1) for s in steps}


def verify(x,i,j,k,b,r,m=83,free=False):
    if r:
        if free:
            # Crossing a boundary where a tracked card cannot move further
            # only shrinks the real set. Check the modular relaxation directly.
            base=drift(m,b,min(m,j-i))
            return {(v-s)%m for v in base for s in possible(k,j-i+1)}
        positions={((m-1)*b-k[i%len(k)])%m}
        for t in range(i+1,j):
            positions={(v-k[t%len(k)])%m for p in positions for v in advance(m,b,p)}
        return {(v-k[j%len(k)])%m for v in positions}
    history=[]
    for c in x[j-1::-1]:
        if c==x[j]:
            break
        if c not in history:
            history.append(c)
    z=len(history)
    return {((m-1-z if b else z)-s)%m for s in (k if free else [k[j%len(k)]])}


def check_path(x,p,k,b,r,m=83):
    n=0
    for i,j in pairs(x):
        for free in (0,1):
            d=domain(x,i,j,k,b,r,m,free)
            v=verify(x,i,j,k,b,r,m,free)
            assert p[j] in v <= d
            if free or not r:
                assert v==d,(x,i,j,k,b,r,free,v,d)
        n+=1
    return n


def tiny():
    m=4
    paths=events=0
    for deck in permutations(range(m)):
        for b,r in product(range(2),repeat=2):
            k=(1,3,2)
            for x in product(range(m),repeat=4):
                d=list(deck)
                p=[]
                for t,c in enumerate(x):
                    s=k[t%3]
                    p.append((d.index(c)-s)%m)
                    d.remove(c)
                    d.insert(3*b,c)
                    if r:
                        d=d[s:]+d[:s]
                events+=check_path(x,p,k,b,r,m)
                paths+=1
    return paths,events


def score(x,k,b,r,free=False):
    forced=[[] for _ in SETS]
    for i,j in pairs(x):
        d=domain(x,i,j,k,b,r,free=free)
        v=verify(x,i,j,k,b,r,free=free)
        assert v <= d
        if free or not r:
            assert v==d,(x,i,j,k,b,r,free,v,d)
        for a,s in zip(forced,SETS):
            if d.isdisjoint(s):
                a.append(j)
    return [[len(a),max(v-u-1 for u,v in zip([-1]+a,a+[len(x)])),a[0] if a else None] for a in forced]


def context(xs,screen):
    contexts=[]
    for spec in (1,5):
        _,panel,start,_=screen['actual']['runs'][spec]
        x=xs[panel]
        k,e,r=T.menu(T.KEYS)[spec]
        win=range(start,start+14)
        statuses=[next((t-u for u in range(t-1,-1,-1) if x[u]==x[t]),0) for t in win]
        variants=[T.cipher(R.draw(xs,'Chart',h)[0][panel],k,e,r) for h in range(199)]
        counts=[sum(y[t] in SETS[2] for y in variants) for t in win]
        contexts.append([spec,statuses,counts,sum(all(y[t] in SETS[2] for t in win) for y in variants)])
    return contexts


def main():
    start=time.monotonic()
    report={'tiny':tiny()}
    xs=R.inputs()
    screen=json.loads((T.DEST/'screen.json').read_text())
    report['context']=context(xs,screen)
    print(report)
    report['settings']=[]
    for h,(key,e,r) in enumerate(T.menu(T.KEYS)):
        b=int(e=='back')
        k=tuple(map(A.index,key))
        paths=0
        for x,text in zip(xs,screen['plaintext'][h]):
            paths+=check_path(x,list(map(A.index,text)),k,b,r)
        for p in T.verse():
            x=T.cipher(p[:135],key,e,r,encrypt=True)
            paths+=check_path(x,p,k,b,r)
        # One legal ABA return forces a rank outside 0..29 under these first shifts.
        assert score([1,2,1],k,b,r)[0][0]==1
        phases=[[score(x,k[t:]+k[:t],b,r) for x in xs] for t in range(len(k))]
        free=[score(x,k,b,r,True) for x in xs]
        result=dict(paths=paths,phase=phases,free=free)
        report['settings'].append(result)
        for label,rows in [('literal',phases[:1]),('phase',phases),('free',[free])]:
            stats=[]
            for a in range(3):
                counts=[min(row[i][a][0] for row in rows) for i in range(9)]
                stats.append((sum(counts),min(counts),max(panel[a][1] for row in rows for panel in row)))
            print(h,label,stats)
    report['seconds']=time.monotonic()-start
    print(report['seconds'])
    (T.DEST/'returns.json').write_text(json.dumps(report)+'\n')

if __name__=='__main__':
    main()
