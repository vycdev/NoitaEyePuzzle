"""Direct physical reconstruction, first-return replay and pooled audit."""
from collections import Counter
import csv
import json
from math import sqrt
from random import Random
from time import perf_counter
import screen as sc


def physical():
    data=json.loads((sc.DATA/'messages.json').read_text())['messages']
    bodies=[]
    lines=[]
    for name in sc.NAMES:
        rows=data[name]['rows']
        body=[]
        line=[]
        for i in range(0,len(rows),2):
            u,v=rows[i:i+2]
            for j in range(0,len(u),3):
                body.append(25*u[j]+5*u[j+1]+v[j])
                line.append(i//2)
                if j+2<len(v):
                    body.append(25*v[j+2]+5*v[j+1]+u[j+2])
                    line.append(i//2)
        assert body==data[name]['values']
        bodies.append(body[1:])
        lines.append(line[1:])
    return bodies,lines


def audit(bodies):
    seen=set()
    counts=Counter()
    for b,a in enumerate(bodies):
        for j,y in enumerate(a):
            p=tuple(a[:j+1])
            for d in range(1,min(40,j)+1):
                x=a[j-d]
                live=x not in a[j-d+1:j]
                for key in (str(b),'pooled'):
                    for l,val in enumerate([x==y,1,live and x==y,live,x==y]):
                        if p not in seen or l==4:
                            counts[key,d,l]+=val
            seen.add(p)
    with open('results/retspec_1248_20261110/GAPS.csv') as f:
        rows=list(csv.reader(f))[1:]
    assert len(rows)==400
    for b,d,*cells in rows:
        assert [counts[b,int(d),i] for i in range(5)]==list(map(int,cells)),(b,d)
    assert len(seen)==918


def direct(bodies,lines):
    records=[]
    paths=[]
    Z=[]
    for w in (0,6,7):
        z=[]
        for d in sc.D:
            cells=[[0,0,0],[0,0,0]]
            for b,(a,L) in enumerate(zip(bodies,lines)):
                for i in range(24,len(a)-d):
                    j=i+d
                    cross=L[i]!=L[j] if not w else i//w!=j//w
                    live=a[i] not in a[i+1:j]
                    hit=live and a[j]==a[i]
                    cells[cross][0]+=1
                    cells[cross][1]+=live
                    cells[cross][2]+=hit
                    if hit and not w:
                        paths.append([sc.NAMES[b],i,j,d,a[i],int(cross),int(i//6!=j//6),int(i//7!=j//7)])
            (u,ru,y),(c,rc,x)=cells
            n=c+u
            k=x+y
            diff=x/c-y/u if c*u else None
            variance=k/n*(1-k/n)*n/(n-1)*(1/c+1/u) if c*u else None
            stat=diff/sqrt(variance) if variance else (0 if c*u else None)
            z.append(stat)
            records.append([w or 'native',d,u,ru,y,c,rc,x,diff,stat])
        Z.append(z)
    for name,header,rows in [
        ('counts','layout lag within risk_in hits_in cross risk_cross hits_cross difference score',records),
        ('paths','panel start end lag label native w6 w7',paths)]:
        with (sc.OUT/(name+'.csv')).open('w') as f:
            writer=csv.writer(f,lineterminator='\n')
            writer.writerow(header.split())
            writer.writerows(rows)
    return Z


def check_scores(z,other):
    for a,b in zip(z,other):
        for x,y in zip(a,b):
            assert (x is None and y is None) or abs(x-y)<1e-10


def alternate(bodies,edges):
    counts=Counter()
    for a,seams in zip(bodies,edges):
        for i in range(24,len(a)):
            for d in range(2,min(len(a)-i,9)):
                cross=any(t in seams for t in range(i+1,i+d+1))
                if cross:
                    counts[d,0]+=1
                if a[i+d]==a[i] and a[i] not in a[i+1:i+d]:
                    counts[d,1]+=1
                    counts[d,2]+=cross
    out=[]
    for d in sc.D:
        n=sum(len(a)-24-d for a in bodies)
        c,k,x=[counts[d,j] for j in range(3)]
        mean=k*c/n
        var=c*(n-c)/(n-1)*k/n*(1-k/n)
        out.append((x-mean)/sqrt(var) if var else 0)
    return max(out)


def replay(bodies,seams,top,seed1=45601,seed2=45602):
    r=Random(seed1)
    t=0
    for _ in range(999):
        edges=[]
        for a,s in zip(bodies,seams):
            h=r.randrange(len(a)-24)
            edges.append({24+(e-24+h)%(len(a)-24) for e in s})
        t+=alternate(bodies,edges)>=top-1e-12
    r=Random(seed2)
    u=0
    for _ in range(399):
        sample=[]
        for a in bodies:
            tail=a[24:]
            while True:
                r.shuffle(tail)
                b=a[:24]+tail
                if all(b[i]!=b[i-1] for i in range(1,len(a))):
                    break
            assert Counter(a)==Counter(b)
            sample.append(b)
        u+=alternate(sample,seams)>=top-1e-12
    return [t,u]


def main():
    start=perf_counter()
    bodies,lines=physical()
    seams=[[i for i in range(1,len(L)) if L[i]!=L[i-1]] for L in lines]
    assert (bodies,seams)==sc.load()
    audit(bodies)
    z=direct(bodies,lines)
    saved=json.loads((sc.OUT/'screen.json').read_text())
    check_scores(z,saved['eye']['z'])
    tails=replay(bodies,seams,max(z[0]))
    assert tails==saved['eye']['ties_or_higher']
    r=Random(45603)
    design=sc.Design(bodies,seams)
    for pair in saved['pairs']:
        for reset,rec in zip([True,False],pair):
            sample=sc.plant(bodies,seams,r,reset)
            assert set().union(*sample)==set(range(83))
            for a,L in zip(sample,lines):
                for i,x in enumerate(a):
                    for j in range(max(0,i-8),i):
                        assert x!=a[j] or (reset and L[i]!=L[j] and i-j>1)
            check_scores(design.measure(sample),rec['z'])
            assert abs(alternate(sample,seams)-rec['top'])<1e-10
    print('physical, 2000 gap cells, 48 controls, both tails pass',tails,perf_counter()-start)


if __name__=='__main__':
    main()
