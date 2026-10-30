#!/Users/vycdev/eyeloop/venv/bin/python
"""Exact full physical-deck versus independently propagated relative-deck law."""
from preflight509 import F, subset_paths, probs, checkpoint, HERE
from itertools import permutations, product
from collections import defaultdict
import json

def comp(a,b):return tuple(a[b[i]] for i in range(len(a)))
def inverse(a):return tuple(a.index(i) for i in range(len(a)))
def transitions(p,g,same):
    one,two=probs(p,g)
    return {(a,b):(one[a] if a==b else F(0)) if same else two[a][b] for a in range(len(p)) for b in range(len(p)) if ((same and a==b) or (not same and a!=b))}
def physical(U,r,p,sequence):
    N=len(U[0]); initial=tuple(range(N)); states={(initial,initial,False):F(1)};o=[];risk=[];first=[]
    for g,same in sequence:
        # Enumerate actual g-tuples, including the unobserved classes.
        tuples=subset_paths(p,g);out=defaultdict(F);h=ri=fi=F(0)
        for (D,E,dead),w in states.items():
            for tup,q in tuples.items():
                a,b=tup[0],tup[0] if same else tup[1];hit=D[r[a]]==E[r[b]]
                h+=w*q*hit;ri+=w*q*(not dead);fi+=w*q*(not dead and hit)
                out[(comp(D,U[a]),comp(E,U[b]),dead or hit)]+=w*q
        states=out;o.append(h);risk.append(ri);first.append(fi)
    return o,risk,first

def relative(U,r,p,sequence):
    n=len(U[0]);eye=tuple(range(n));states={(eye,False):F(1)};o=[];risk=[];first=[]
    for g,same in sequence:
        T=transitions(p,g,same);out=defaultdict(F);h=ri=fi=F(0)
        for (delta,dead),w in states.items():
            for (a,b),q in T.items():
                hit=delta[r[b]]==r[a];h+=w*q*hit;ri+=w*q*(not dead);fi+=w*q*(not dead and hit)
                d=comp(inverse(U[a]),comp(delta,U[b]));out[(d,dead or hit)]+=w*q
        states=out;o.append(h);risk.append(ri);first.append(fi)
    return o,risk,first

def moments(U,r,p,sequence):
    n=len(U[0]); H=[[F(int(i==j)) for j in range(n)] for i in range(n)]; out=[]
    for g,same in sequence:
        T=transitions(p,g,same)
        out.append(sum(q*H[r[a]][r[b]] for (a,b),q in T.items()))
        H=[[sum(q*H[U[a][i]][U[b][j]] for (a,b),q in T.items()) for j in range(n)] for i in range(n)]
    return out

def main():
    checkpoint('physical_enumeration_start');cases=0
    # All 3-site permutations, all pairs of actions, and mixed active/shared schedules.
    perms=list(permutations(range(3)));p=[F(1,4),F(3,4)];r=(0,1)
    for actions in product(perms,repeat=2):
        for pattern in product((True,False),repeat=3):
            seq=[(2,x) for x in pattern]
            phys=physical(actions,r,p,seq); assert phys==relative(actions,r,p,seq); assert phys[0]==moments(actions,r,p,seq)
            cases+=1
    # Three-class marginal must depend on g, including same-class law.
    p=[F(1,10),F(3,10),F(6,10)]; assert probs(p,2)!=probs(p,3)
    for actions in product(perms,repeat=3):
        seq=[(3,False),(2,True),(3,False)]
        phys=physical(actions,(0,1,2),p,seq); assert phys==relative(actions,(0,1,2),p,seq); assert phys[0]==moments(actions,(0,1,2),p,seq)
        cases+=1
    (HERE/'DECK_CONTROLS.json').write_text(json.dumps({'status':'PASS','cases':cases,'physical_enumeration':'full two physical decks and all class tuples','comparison':'independent N^2 moment occupancy and relative permutation risk/first-event using g-dependent marginals','limits':'synthetic three-site decks; no source or reporting implementation validated'},indent=2)+'\n')
    checkpoint('physical_enumeration_complete')
if __name__=='__main__':main()
