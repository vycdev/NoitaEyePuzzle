"""Last-exit counts and bounds on retention of complete panels."""
from draws import *
from collections import Counter
import math,itertools,subprocess,time
from fractions import Fraction

def det(mat):
    a=[row[:] for row in mat]
    d=1
    for i in range(len(a)):
        v=a[i][i]
        if not v:return 0
        for j in range(i+1,len(a)):
            w=a[j][i]
            for k in range(i+1,len(a)):
                a[j][k]=(a[j][k]*v-w*a[i][k])//d
        d=v
    return d

def check(mat):
    a=[list(map(Fraction,r)) for r in mat[::-1]]
    value=1
    while a:
        row=a.pop()
        v=row.pop(0)
        if not v:return 0
        value*=v
        for r in a:
            f=r.pop(0)/v
            if f:
                for j,q in enumerate(row):r[j]-=f*q
    return value

def ways(b,verify=False):
    edges=Counter(zip(b,b[1:]))
    deg=Counter(b[:-1])
    nodes=sorted(set(b)-{b[-1]})
    mat=[[(deg[u] if u==v else 0)-edges[u,v] for v in nodes] for u in nodes]
    trees=det(mat)
    if verify:assert trees==check(mat)
    if trees==0:return 0
    d=math.prod(math.factorial(m) for m in edges.values())
    x=trees*math.prod(math.factorial(deg[u]-int(u!=b[-1])) for u in set(b))
    assert x%d==0
    return x//d

def count(bodies):
    poly=[1]
    for b in bodies:
        m=ways(b[24:],True)
        poly=[x*(m-1)+y for x,y in zip(poly+[0],[0]+poly)]
    return poly

def tiny():
    rng=rng_for('W614','leak')
    for _ in range(100):
        b=[rng.randrange(4)]
        while len(b)<9:
            x=rng.randrange(4)
            if x!=b[-1]:b.append(x)
        edges=lambda s:Counter(zip(s,s[1:]))
        bag=edges(b)
        total=sum(edges([b[0],*x,b[-1]])==bag for x in set(itertools.permutations(b[1:-1])))
        assert total==ways(b,True)

def upper(row):
    adj=set(zip(row,row[1:]))
    f=[{row[0]}]
    g=[{row[-1]}]
    for _ in row[1:]:
        f.append({v for u,v in adj if u in f[-1]})
        g.append({u for u,v in adj if v in g[-1]})
    assert all(x in p&q for x,p,q in zip(row,f,g[::-1]))
    return sum(len(p&q)>1 for p,q in zip(f,g[::-1]))

def main():
    start=time.process_time()
    tiny()
    books,counts,replay=sources()
    parents=generate(books,'development',False)
    jobs=[]
    for c in parents:
        for i,b in enumerate(c['wire']):
            row=b[24:]
            bound=upper(row)
            jobs.append([len(row),bound if i in (2,4,5,6,7) else 0,*row])
    proc=subprocess.check_output([str(BULK/'leak')],input='\n'.join(' '.join(map(str,j)) for j in jobs),text=True)
    lines=proc.splitlines()
    native=float(lines.pop())
    it=iter(lines)
    report=[]
    for case,c in enumerate(parents):
        w=c['wire']
        poly=count(w)
        records=[]
        alternatives=[]
        for b in w:
            row=b[24:]
            total,nodes,accepted,probes,peak,calls,*alt=map(int,next(it).split())
            assert total==ways(row) and peak<=upper(row)
            if peak:
                assert alt[0]==row[0] and alt[-1]==row[-1]
                assert Counter(zip(row,row[1:]))==Counter(zip(alt,alt[1:]))
                assert hamming([row],[alt])==peak
            alternatives.append(b[:24]+alt)
            cap=calls>=5000000 and peak<upper(row)
            bound=peak if calls and not cap else upper(row)
            records.append([total,nodes,accepted,probes,peak,calls,bound])
        allowed=math.prod(t[2] for t in records)
        lo=next((k for k in range(1,10) if sum(sorted([t[6] for t in records],reverse=True)[:k])>=199),None)
        print(case,'peaks',[t[4] for t in records],'bounds',[t[6] for t in records],'p lower',allowed/sum(poly),'upper',sum(poly[3:])/max(1,allowed-1),flush=True)
        chosen=sorted(range(9),key=lambda j:-records[j][4])
        v=w.copy()
        changed=[]
        for j in chosen:
            if records[j][4]:
                v[j]=alternatives[j]
                changed.append(j)
                if hamming(w,v)>=199:break
        distance=samples.check_null(w,v)
        out=running.solve(v,running.tables_for(counts))
        audit.verify(v,out,replay)
        print('retained',9-len(changed),'at most',9-lo,distance,out['winners'],flush=True)
        report.append(dict(records=records,poly=poly,allowed=allowed,lower=lo,changed=changed,
            distance=distance,wire=v,output=out))
    write(OUT/'leak.json',dict(records=report,cpu=[time.process_time()-start,native]))
if __name__=='__main__':main()
