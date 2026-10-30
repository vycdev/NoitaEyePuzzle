"""Exact small physical path oracle against direct moment recursion."""
from fractions import Fraction as F
from itertools import product
from model521 import build, IDS

def matstep(h, actions, weights):
    n=len(h)
    return [[sum(w*h[actions[a][i]][actions[b][j]] for a,b,w in weights) for j in range(n)] for i in range(n)]
def reward(h, readers, weights):
    return sum(w*h[readers[a]][readers[b]] for a,b,w in weights)
def check():
    actions=[[1,2,3,4,5,6,7,0],[2,3,4,1,5,6,7,0]]; readers=[0,4]; p=[F(1,3),F(2,3)]
    unequal=[(a,b,p[a]*p[b]/(1-sum(x*x for x in p))) for a,b in product(range(2),repeat=2) if a!=b]
    common=[(a,a,p[a]) for a in range(2)]
    h=[[F(i==j) for j in range(8)] for i in range(8)]
    h=matstep(h,actions,unequal)
    # Enumerate explicit decks with separate branches and compare each lag for K=1,3,9.
    for k in (1,3,9):
        h1=h
        states=[(tuple(actions[a]),tuple(actions[b]),w) for a,b,w in unequal]
        for lag in range(1,5):
            weights=unequal if lag<k else common
            physical=sum(w*ww*(d[readers[a]]==e[readers[b]]) for d,e,w in states for a,b,ww in weights)
            assert physical==reward(h1,readers,weights),(k,lag)
            if lag==4: break
            states=[(tuple(d[actions[a][i]] for i in range(8)),tuple(e[actions[b][i]] for i in range(8)),w*ww) for d,e,w in states for a,b,ww in weights]
            h1=matstep(h1,actions,weights)
    for name in IDS:
        for A in (27,30):
            u,r=build(name,A)
            assert len(set(r))==A, (name,A,'reader')
            assert all(u[a,r[b]]!=r[a] for a,b in product(range(A),repeat=2)),(name,A,'doubles')
    print('PASS: exact physical paths K=1,3,9; 24 action legality checks')
if __name__=='__main__': check()

def expanded():
    from engine521 import compute
    from consumer521 import summary,verify,prose,dumps,compare
    import copy, json, numpy as np
    from itertools import product
    p=[F(1,6),F(1,3),F(1,2)]
    for n in (7,8,9):
        # Reader set 0,1,2 is taken to 3,4,5. Permutations differ away from that set.
        acts=[]
        for a in range(3):
            t=list(range(n)); t[0],t[a]=t[a],t[0]
            if a==2: t[3],t[4]=t[4],t[3]
            acts.append([(x+3)%n for x in t])
        rr=[0,1,2]
        assert all(acts[a][rr[b]]!=rr[a] for a,b in product(range(3),repeat=2))
        uni=[(a,a,p[a]) for a in range(3)];den=1-sum(x*x for x in p)
        dif=[(a,b,p[a]*p[b]/den) for a,b in product(range(3),repeat=2) if a!=b]
        masses={1:F(1,4),3:F(1,2),9:F(1,4)}
        hist=[0]*10;hist[1]=1;hist[3]=2;hist[9]=1
        expected=[F(0)]*4
        for k,pk in masses.items():
            states=[(tuple(acts[a]),tuple(acts[b]),w) for a,b,w in dif]
            for lag in range(1,5):
                weights=dif if lag<k else uni
                expected[lag-1]+=pk*sum(w*ww*(d[rr[a]]==e[rr[b]]) for d,e,w in states for a,b,ww in weights)
                if lag<4: states=[(tuple(d[acts[a][i]] for i in range(n)),tuple(e[acts[b][i]] for i in range(n)),w*ww) for d,e,w in states for a,b,ww in weights]
        exact=compute(np.array(acts),np.array(rr),[1,2,3],hist,4,True)
        approx=compute(np.array(acts),np.array(rr),[1,2,3],hist,4)
        assert exact==expected and max(abs(float(x)-y) for x,y in zip(exact,approx))<1e-14
    try: compute(np.array([[0,1],[1,0]]),np.array([0,1]),[1,0],[0,1],1)
    except ValueError: pass
    else: raise AssertionError('zero unequal denominator')
    # Consumer fixtures exercise actual end-to-end verifier and all gate branches.
    books=[{'book':i,'language':'en' if i<3 else 'fi','counts':[1]* (27 if i<3 else 30)} for i in range(9)]
    actions={f'{name}:{A}':{'readers':build(name,A)[1].tolist(),'actions':build(name,A)[0].tolist()} for name in IDS for A in (27,30)}
    snapshot={'books':books,'actions':actions};floats={};exact={}
    for i,name in enumerate(IDS):
        v=[0.0]*4+[0.01]*4 if i%3==0 else ([0.04]*4+[0.07]*4 if i%3==1 else [0.08]*8)
        for b in books:
            key=f'{name}:{b["book"]}';floats[key]=v+[0.01]*56;exact[key]=[str(F(str(x))) for x in v]
    rows=summary(floats,books);erows=json.loads(dumps(summary(exact,books,True))); text=prose(rows)
    def oracle(u,r,b):
        # Recover the matching arm by action identity; the synthetic oracle is frozen above.
        name=next(name for name in IDS if np.array_equal(u,build(name,len(b['counts']))[0]))
        k=f'{name}:{b["book"]}';return floats[k],[F(x) for x in exact[k]]
    verify(snapshot,floats,exact,rows,erows,text,oracle,lambda:books)
    assert {rows[n]['balanced']['status'] for n in IDS}=={'PASS','FAIL'}
    assert rows[IDS[0]]['balanced']['ratio'] is None
    for which in ('source','action','curve','exact','score','status','prose'):
        s=copy.deepcopy(snapshot);f=copy.deepcopy(floats);e=copy.deepcopy(exact);rw=copy.deepcopy(rows);ew=copy.deepcopy(erows);t=text
        key=f'{IDS[0]}:0'
        if which=='source':s['books'][0]['counts'][0]+=1
        if which=='action':s['actions'][f'{IDS[0]}:27']['actions'][0][0]+=1
        if which=='curve':f[key][20]+=0.1
        if which=='exact':e[key][0]='1/2'
        if which=='score':rw[IDS[0]]['S2']+=1
        if which=='status':rw[IDS[0]]['balanced']['status']='FAIL'
        if which=='prose':t+='altered\n'
        # Rehashing changed content cannot bypass recomputation.
        import hashlib; hashlib.sha256(dumps([s,f,e,rw,ew,t]).encode()).hexdigest()
        try: verify(s,f,e,rw,ew,t,oracle,lambda:books)
        except AssertionError: pass
        else: raise AssertionError('mutation accepted: '+which)
    assert compare({'a':[0.1,'1/3']},{'a':[0.1+1e-12,'1/3']})
    try: compare({'a':0.1},{'a':0.2})
    except AssertionError: pass
    else: raise AssertionError('comparison mutation')
    print('PASS: 3-symbol mixed K physical oracle; consumer mutations and gate branches')

if __name__=='__main__': expanded()
