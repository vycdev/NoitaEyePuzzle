"""Two necessary projections of consecutive visits. No initial labels assigned."""
import time,json
from itertools import permutations, product
from collections import deque
import trial as T
import replay as R
import lenient as L


def chains(x):
    for i,c in enumerate(x):
        j=next((t for t in range(i+1,len(x)) if x[t]==c),len(x))
        yield i,j


def point(x,k,b,r,S,m):
    n=len(x)
    z=[k[t%len(k)] for t in range(n)]
    reads=[{(p+v)%m for p in S} for v in z]
    loops=0
    while True:
        loops+=1
        size=sum(map(len,reads))
        for i,j in chains(x):
            path=[{(b*(m-1)-z[i]*r)%m}]
            for t in range(i+1,j):
                lo,hi=min(reads[t]),max(reads[t])
                left={p+1-b for p in path[-1] if p<hi}
                right={p-b for p in path[-1] if p>lo}
                path.append({(p-z[t]*r)%m for p in left|right})
                if not path[-1]:
                    return None,loops
            possible=path[-1]
            if j<n:
                reads[j]&=possible
                if not reads[j]:
                    return None,loops
                possible=reads[j]
            for t in reversed(range(i+1,j)):
                prev=path[t-i-1]
                target={(v+z[t]*r)%m for v in possible}
                lo,hi=min(reads[t]),max(reads[t])
                left={p for p in prev if p<hi and p+1-b in target}
                right={p for p in prev if p>lo and p-b in target}
                low,high=min(left,default=m),max(right,default=-1)
                reads[t]={v for v in reads[t] if v>low or v<high}
                if not reads[t]:
                    return None,loops
                possible=left|right
        if sum(map(len,reads))==size:
            return reads,loops


def local(x,k,b,r,S,m):
    # Independent work queue on ternary relations (position, read, next position).
    n=len(x)
    sets=[{(u+k[t%len(k)])%m for u in S} for t in range(n)]
    links=[]
    prev={}
    for t,c in enumerate(x):
        if c in prev:
            links.append((prev.pop(c),t))
        prev[c]=t
    links.extend((i,n) for i in prev.values())
    constraints=[]
    for i,j in links:
        a=len(sets)
        sets.append({(b*(m-1)-r*k[i%len(k)])%m})
        if j==i+1 and j<n:
            sets[j]&=sets[a]
        for t in range(i+1,j):
            y=j if t==j-1 and j<n else len(sets)
            if y==len(sets):
                sets.append(set(range(m)))
            constraints.append((a,t,y))
            a=y
    if not all(sets):
        return None
    neighbors=[set() for _ in sets]
    for h,scope in enumerate(constraints):
        for v in scope:
            neighbors[v].add(h)
    work=deque(range(len(constraints)))
    queued=set(work)
    while work:
        h=work.popleft()
        queued.remove(h)
        a,t,y=constraints[h]
        first,second,third=set(),set(),set()
        for v in sets[t]:
            row=L.move(v,b,m)
            for p in sets[a]:
                if p!=v:
                    w=(row[p]-r*k[t%len(k)])%m
                    if w in sets[y]:
                        first.add(p)
                        second.add(v)
                        third.add(w)
        if not first:
            return None
        for u,w in zip((a,t,y),(first,second,third)):
            if w!=sets[u]:
                sets[u]=w
                for other in neighbors[u]-queued-{h}:
                    work.append(other)
                    queued.add(other)
    return sets[:n]


def check(x,k,b,r,S,m=83,witness=None):
    v,n=point(x,k,b,r,S,m)
    assert v==local(x,k,b,r,S,m)
    if witness is not None:
        assert v and all((p+k[i%len(k)])%m in v[i] for i,p in enumerate(witness))
    return dict(passes=n,survived=v is not None,total=sum(map(len,v or [])))


def tiny():
    k=(1,3,2)
    S={0,1}
    n=0
    for b,r in product(range(2),repeat=2):
        for d in permutations(range(4)):
            for p in product(sorted(S),repeat=5):
                row=list(d)
                x=[]
                for i,u in enumerate(p):
                    z=k[i%3]
                    c=row.pop((u+z)%4)
                    x.append(c)
                    row.insert(3*b,c)
                    if r:
                        row=row[z:]+row[:z]
                check(x,k,b,r,S,4,p)
                n+=1
    return n


def main():
    start=time.monotonic()
    report={'tiny':tiny(),'cases':[]}
    xs=R.inputs()
    for h,i in [(3,6),(5,0),(5,7),(7,6)]:
        key,e,r=T.menu(T.KEYS)[h]
        k=tuple(map(T.A.index,key))
        b=int(e=='back')
        for p in T.verse():
            j,x=next((j,y) for j in range(len(p)-134) if T.legal(y:=T.cipher(p[j:j+135],key,e,r,encrypt=True)))
            check(x,k,b,r,L.LENIENT,witness=p[j:j+135])
        result=check(xs[i],k,b,r,L.LENIENT)
        print(h,i,result,flush=True)
        report['cases'].append([h,i,result])
    report['seconds']=time.monotonic()-start
    print(report['seconds'])
    (T.DEST/'reverse.json').write_text(json.dumps(report)+'\n')

if __name__=='__main__':
    main()
