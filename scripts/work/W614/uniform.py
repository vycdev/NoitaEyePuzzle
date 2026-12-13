"""Exact bounds under independent uniform payload letters."""
from draws import *
import math,time,hashlib
from collections import Counter
from fractions import Fraction

def tally(n,a,b):
    # Each edge corresponds to one source letter x. Root state repeats on x=0.
    m=[running.U[(a[0]*x+a[1])%40] for x in range(n)]
    v=[running.INV[(b[0]*y+b[1])%40] for y in range(29)]
    graph={}
    root=m[0]*v[0]%82
    todo=[root]
    while todo:
        r=todo.pop()
        if r in graph:continue
        row=[m[x]*v[y]%82 for x in range(n) for y in [r*x%82] if y<29]
        graph[r]=row
        todo.extend(t for t in row if t not in graph)
    # Backward word counts by starting ratio and forward counts by ending ratio.
    # Reverse adjacency derived by trying a common output against both tables.
    back={r:[] for r in graph}
    for r in graph:
        for x in range(n):
            y=(r*x)%82
            if y>=29:continue
            u=audit.TABLES[(a[0]*x+a[1])%40]
            w=audit.TABLES[(b[0]*y+b[1])%40]
            back[w.index(u[1])].append(r)
    p=[1]*82
    q=[0]*82
    q[root]=1
    same={1:1,root:1}
    choices=sum(m[x]*v[x]%82==1 for x in range(n))
    exact=alphabet=1
    for tick in range(1,136):
        new=[0]*82
        other=[0]*82
        for r,targets in graph.items():
            total=0
            for w in targets:total+=p[w]
            new[r]=total
            count=0
            for w in back[r]:count+=q[w]
            other[r]=count
        p,q=new,other
        assert p[root]==sum(q)
        # When r != 1 only x=0 keeps equality. At r=1 every x
        # is legal, and the next state need only distinguish 1 vs non-1.
        if tick==1:yes,no=1,1
        yes,no=choices*yes+(n-choices)*no,yes if root==1 else no
        identical=yes if root==1 else no
        if tick==3:
            direct=equal=0
            for x in range(n):
                y=x*root%82
                if y>=29:continue
                for s in range(n):
                    t=s*m[x]*v[y]%82
                    if t>=29:continue
                    direct+=sum(j*m[s]*v[t]%82<29 for j in range(n))
                    if x==y and s==t:equal+=n if m[s]*v[t]%82==1 else 1
            assert p[root]==direct and identical==equal
        if tick+1 in LENGTHS:
            exact*=identical
            alphabet*=p[root]
    assert 0<exact<=alphabet<=n**1018
    return alphabet,exact

def main():
    start=time.process_time()
    support=read(OUT/'support.json')
    res={}
    for n in [26,29]:
        denominator=n**1018
        data=[[],[]]
        sha=hashlib.sha256()
        for i,a in enumerate(running.PAIRS):
            miss=Fraction(support['upper'][str(n)][i],1<<468)
            row=[(j,tally(n,a,b)) for j,b in enumerate(running.PAIRS) if j!=i]
            sha.update(dumps(row))
            for k in range(2):
                count,rival=max((values[k],j) for j,values in row)
                total=sum(values[k] for j,values in row)
                bound=Fraction(total,denominator)
                cond=bound/(1-miss) if miss<1 else None
                data[k].append(dict(pair=i,rival=rival,largest=count,total=total,
                    conditional_log10=math.log10(cond.numerator)-math.log10(cond.denominator) if cond else None))
        records=[]
        for seq in data:
            ind=max(seq,key=lambda r:r['largest'])
            worst=max(seq,key=lambda r:r['total'])
            rec=dict(individual=ind,worst=worst,
                     log10_individual=math.log10(ind['largest'])-math.log10(denominator),
                     log10_worst=math.log10(worst['total'])-math.log10(denominator),
                     log10_conditional=max(t['conditional_log10'] for t in seq))
            print(n,ind['pair'],ind['rival'],worst['pair'],rec['log10_individual'],rec['log10_worst'],rec['log10_conditional'],flush=True)
            records.append(rec)
        res[str(n)]=dict(records=records,sha256=sha.hexdigest())
    write(OUT/'uniform.json',dict(data=res,cpu=time.process_time()-start))
if __name__=='__main__':main()
