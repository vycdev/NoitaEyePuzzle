"""Directed support census. Exact arithmetic throughout."""
from main import *

def det(M):
    # Bareiss elimination, nonsingular reduced out-Laplacians have positive pivots.
    prev=1
    for i in range(len(M)-1):
        a=M[i][i]
        assert a>0
        for j in range(i+1,len(M)):
            for k in range(i+1,len(M)):
                u=M[j][k]*a-M[j][i]*M[i][k]
                assert u%prev==0
                M[j][k]=u//prev
        prev=a
    return M[-1][-1] if M else 1

def count(s):
    d=Counter(s[:-1])
    e=Counter(zip(s,s[1:]))
    v=sorted(set(s)-{s[-1]})
    trees=det([[d[i]*(i==j)-e[i,j] for j in v] for i in v])
    # At the root all exits can be shuffled. At other vertices fix last exit.
    labelled=trees*math.prod(math.factorial(k-(i!=s[-1])) for i,k in d.items())
    div=math.prod(math.factorial(k) for k in e.values())
    assert labelled%div==0
    return labelled//div

def trails(s):
    out={v:Counter() for v in s}
    for v,w in zip(s,s[1:]):
        out[v][w]+=1
    path=[s[0]]
    def search(v):
        if not out[v]:
            if len(path)==len(s):
                assert path[-1]==s[-1]
                yield tuple(path)
            return
        split=len(out[v])>1
        for w in sorted(out[v]):
            out[v][w]-=1
            if not out[v][w]: del out[v][w]
            # After a branch, all unused edges must still be reachable.
            if split:
                seen={w}
                q=[w]
                while q:
                    for z in out[q.pop()]:
                        if z not in seen:
                            q.append(z)
                            seen.add(z)
            if not split or all(not a or b in seen for b,a in out.items()):
                path.append(w)
                yield from search(w)
                path.pop()
            out[v][w]+=1
    yield from search(s[0])

def histogram(h):
    return [[a,b,n] for (a,b),n in sorted(h.items())]

def main():
    start=time.monotonic()
    x,_,runs=load()
    obs=[tuple(x[p][a:b]) for p,a,b in runs]
    sizes=[count(s) for s in obs]
    print(sizes,math.prod(sizes),flush=True)
    total=Counter({(0,0):1})
    rows=[]
    for (p,a,b),s,k in zip(runs,obs,sizes):
        row=dict(panel=names[p],start=a,end=b,size=k,nc=quad(s))
        rows.append(row)
        if k>500000: continue
        h=Counter()
        for path in trails(s):
            v=quad(path)
            assert v==sweep(path)
            h[v]+=1
        assert sum(h.values())==k
        row.update(hist=histogram(h))
        u=Counter()
        for (n,c),m in total.items():
            for (i,j),l in h.items(): u[n+i,c+j]+=m*l
        total=u
    res=dict(rows=rows,size=math.prod(sizes))
    if max(sizes)<=500000:
        n,c=map(sum,zip(*(quad(s) for s in obs)))
        assert min(a+b for a,b in total)>0 and sum(total.values())==res['size']
        res.update(p=sum(m for (a,b),m in total.items() if a*c>=n*b)/res['size'],
                   mean=math.fsum(score(a,b)*m/res['size'] for (a,b),m in total.items()),
                   bins=len(total))
    res.update(seconds=time.monotonic()-start)
    (OUT/'support.json').write_text(json.dumps(res,indent=1)+'\n')
    print(res['seconds'])
if __name__=='__main__': main()
