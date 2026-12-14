"""Probability bounds on alphabetic prefixes, conditional on development packets."""
import itertools,subprocess,math,time
from collections import Counter
from draws import *

def trees(edges,root):
    deg=Counter()
    for (u,v),m in edges.items():
        deg[u]+=m
    vertices=sorted(set(deg)-{root})
    matrix=[[(deg[u] if u==v else 0)-edges[u,v] for v in vertices] for u in vertices]
    # Fraction-free determinant of outgoing minor.
    pivot=1
    for i,r in enumerate(matrix):
        v=r[i]
        if not v:return 0
        for row in matrix[i+1:]:
            w=row[i]
            for j in range(i+1,len(row)):
                row[j]=(row[j]*v-w*r[j])//pivot
        pivot=v
    num=pivot*math.prod(math.factorial(m-(u!=root)) for u,m in deg.items())
    den=math.prod(math.factorial(m) for m in edges.values())
    assert num%den==0
    return num//den

def count(row,key,reverse):
    a,b=key
    lengths=(40,50,64,80,len(row))
    hits=Counter()
    z=running.restore(running.ranks([row[:25]])[0],key)
    if max(z)>=29:return [0]*5
    edges=Counter(zip(row[24:],row[25:]))
    origin=row[24]
    total=trees(edges,row[-1])
    assert total==trees(Counter((v,u) for u,v in zip(row[24:],row[25:])),origin)
    # First traversal: distinct destinations, direct recursion. Second:
    # indexed edges, replay path from scratch with ring and literal deletion.
    x=[0]+z
    path=row[:25]
    used=set()
    def dfs(u):
        t=len(path)
        if t in lengths:
            if reverse:
                remaining=Counter((row[i],row[i-1]) for i in range(25,len(row)) if i not in used)
                ways=trees(remaining,u)
            else:
                ways=trees(+edges,row[-1])
            hits[t]+=ways
            if not ways or t==len(row):return
        if reverse:
            seen=set()
            for i in range(len(row)-1,24,-1):
                v=row[i]
                if row[i-1]!=u or i in used or v in seen:continue
                seen.add(v)
                path.append(v)
                if audit.invert([path],(a,b,0))[0][-1]<29:
                    used.add(i)
                    dfs(v)
                    used.remove(i)
                path.pop()
        else:
            for src,v in edges:
                if src!=u or not edges[u,v]:continue
                ref=t-1-(x[-1]+a)%13
                value=(v-(v>u)-17*t-a-b*x[ref])%82
                if value>=29:continue
                edges[u,v]-=1
                path.append(v)
                x.append(value)
                dfs(v)
                x.pop()
                path.pop()
                edges[u,v]+=1
    dfs(origin)
    values=[hits[n] for n in lengths]
    assert total>=values[0] and values==sorted(values,reverse=True)
    return values

def conv(a,b):
    v=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        if x:
            for j,y in enumerate(b):v[i+j]+=x*y
    return v

def main():
    start=time.monotonic()
    books=sources()[0]
    cases=generate(books,'development',False)
    jobs=[]
    tiny=[]
    rng=rng_for('W646','mass')
    for _ in range(60):
        b=[rng.randrange(4)]
        while len(b)<9:
            x=rng.randrange(4)
            if x!=b[-1]:b.append(x)
        edges=lambda s:Counter(zip(s,s[1:]))
        bag=edges(b)
        tiny.append(Counter(hamming([b],[[b[0],*x,b[-1]]]) for x in set(itertools.permutations(b[1:-1])) if edges([b[0],*x,b[-1]])==bag))
        assert sum(tiny[-1].values())==trees(bag,b[-1])
        jobs.append([len(b),100000,100,*b])
    for c in cases:
        for b in c['wire']:
            for row in (b[24:],b[24:][::-1]):
                jobs.append([len(row),100000,23,*row])
    lines=subprocess.check_output([BULK/'mass'],input='\n'.join(' '.join(map(str,j)) for j in jobs),text=True).splitlines()
    native=float(lines.pop())
    it=iter(lines)
    for hist in tiny:
        splits,total,*v=map(int,next(it).split())
        assert total==sum(hist.values()) and v==[hist[j] for j in range(9)]
    report=[]
    for c in cases:
        totals=[]
        distances=[[1],[1]]
        counts=[]
        for row in c['wire']:
            totals.append(trees(Counter(zip(row[24:],row[25:])),row[-1]))
            for i in range(2):
                splits,total,*hist=map(int,next(it).split())
                assert sum(hist)==total==totals[-1]
                distances[i]=conv(distances[i],hist)
            eligible={}
            for key in running.PAIRS:
                q=count(row,key,False)
                independent=max(audit.invert([row[:25]],(*key,0))[0])<29
                if independent:
                    assert q==count(row,key,True)
                else: assert not any(q)
                if any(q):eligible[str(key)]=q
            counts.append(eligible)
        all_count=math.prod(totals)
        denom=[sum(hist[199:]) for hist in distances]
        assert all_count==sum(distances[0])==sum(distances[1])
        numerator=[0]*5
        for key in running.PAIRS:
            for i in range(5):
                poly=[1]
                for tot,v in zip(totals,counts):
                    y=v.get(str(key),[0]*5)[i]
                    poly=conv(poly,[tot-y,y])
                assert sum(poly)==all_count
                numerator[i]+=sum(poly[3:])
        bound=[min(1,n/(max(denom)-1)) for n in numerator]
        print([len(v) for v in counts],max(denom)/all_count,bound,flush=True)
        report.append(dict(totals=totals,counts=counts,numerator=numerator,denom=denom,bound=bound))
    assert next(it,None) is None
    write(OUT/'mass.json',dict(cpu=native,wall=time.monotonic()-start,rows=report,
                             dependency=pin(ROOT/'scripts/work/W646/mass.cpp')))

if __name__=='__main__':main()
