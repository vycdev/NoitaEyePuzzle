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
