"""Supplied-source identification of a delay table versus affine fixed taps."""
from draws import *
from collections import Counter
import time,math

def solve(X,y,p):
    basis={}
    for i,(r,z) in enumerate(zip(X,y)):
        row=list(r)+[z]
        combo=[0]*i+[1]
        for j in sorted(basis):
            if row[j]%p:
                mult=row[j]
                u,v=basis[j]
                row=[(x-mult*w)%p for x,w in zip(row,u)]
                for h,w in enumerate(v):combo[h]=(combo[h]-mult*w)%p
        pivot=next((k for k,x in enumerate(row[:-1]) if x%p),None)
        if pivot is None:
            if row[-1]%p:
                nonzero=[(i,x) for i,x in enumerate(combo) if x]
                for col in range(14):assert sum(v*X[h][col] for h,v in nonzero)%p==0
                assert sum(v*y[h] for h,v in nonzero)%p
                return dict(tick=i+1,weights=nonzero)
        else:
            factor=pow(row[pivot],-1,p)
            basis[pivot]=([x*factor%p for x in row],[x*factor%p for x in combo])
    ans=[0]*14
    for j in sorted(basis,reverse=True):
        row,_=basis[j]
        ans[j]=(row[-1]-sum(x*v for x,v in zip(row,ans)))%p
    assert all((sum(x*v for x,v in zip(row,ans))-z)%p==0 for row,z in zip(X,y))
    return dict(rank=len(basis),answer=ans)

def memory(case):
    X=[]
    for r in case['plain']:
        history=[0]*13
        panel=[]
        for x in r[1:]:
            panel.append([1]+history[::-1])
            history=history[1:]+[x]
        X.append(panel)
    result=[]
    certs=[]
    fixed={}
    flat=[r for panel in X for r in panel]
    # The intercept is forced at reset. An observed scalar identifies
    # all delays pointing to its matching tap value (or preimage set).
    for b in range(1,9):
        fixed[b]=[]
        for r in flat:
            table={}
            for j,u in enumerate(r[1:]):
                s=b*u%82
                table[s]=table.get(s,0)|(1<<j)
            fixed[b].append(table)
    for a,b in running.PAIRS:
        key=(a,b,case['key'][2])
        w=emit(case['plain'],key)
        z=running.ranks(w)
        y=[[(u-v)%82 for u,v in zip(row,r[1:])] for row,r in zip(z,case['plain'])]
        assert all(t[0]==a for t in y)
        # Work once per a: 41 never divides b. Reuse its homogeneous
        # certificate after checking against every actual vector.
        if b==1:
            sol=[[solve(P,u,p) for p in (2,41)] for P,u in zip(X,y)]
            certs.append(sol)
        for panel,u,S in zip(X,y,sol):
            for p,f in zip((2,41),S):
                if not b%p:
                    assert all((t-a)%p==0 for t in u)
                elif 'weights' in f:
                    assert sum(m*u[j] for j,m in f['weights'])%p
                else:
                    v=[v*b for v in f['answer']]
                    v[0]+=a*(1-b)
                    assert all((sum(k*x for k,x in zip(v,row))-t)%p==0 for row,t in zip(panel,u))
        shifts=[(t-a)%82 for row in y for t in row]
        count={}
        for d in range(1,9):
            allowed=[8191]*82
            for r,t,table in zip(flat,shifts,fixed[d]):
                allowed[r[1]]&=table.get(t,0)
            test=[8191]*82
            for lag in range(1,14):
                invalid=set()
                for r,zrow in zip(case['plain'],z):
                    seq=[0]*lag+r[1:]
                    invalid.update(prev for v,prev,x,t in zip(seq,[0]+r[1:],r[1:],zrow)
                                   if (x+d*v+a)%82!=t)
                for prev in invalid:test[prev]-=1<<(lag-1)
            assert test==allowed
            reduced=[8191]*13
            for i,mask in enumerate(allowed):reduced[i%13]&=mask
            if min(allowed):
                size=26 if case['language']=='EN' else 29
                total=lambda q:math.prod(bin(i).count('1') for i in q)
                count[str(d)]=dict(letter=total(allowed[:size]),residue=total(reduced),
                                   masks=allowed[:size],reduced=reduced)
            if d==b:
                assert all(mask&(1<<((i+a)%13)) for i,mask in enumerate(reduced))
        result.append(dict(a=a,b=b,tables=count))
    return dict(records=result,proofs=certs)

if __name__=='__main__':
    start=time.process_time()
    results=[]
    for c in generate(sources()[0],'development',False):
        r=memory(c)
        results.append(r)
        print(c['key'],Counter((len(t['tables']),sum(v['residue'] for v in t['tables'].values()),
              sum(v['letter'] for v in t['tables'].values())) for t in r['records']),flush=True)
    write(OUT/'memory.json',dict(cpu=time.process_time()-start,rows=results))
