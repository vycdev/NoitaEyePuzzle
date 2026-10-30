from common662 import *
from graph646 import recount
from lag646 import lag,decide
from graph662 import measure as graph_measure
from certify662 import certify
from collections import Counter
from itertools import combinations

def flat(s):
    c=Counter(s);n=len(s);return (83*sum(v*v for v in c.values())-n*n)/n

def extra(S,H):
    first=[0]*64;risk=[0]*64;runs=[];longest=0
    for a,b in combinations(S,2):
        fork=next((i for i,(u,v) in enumerate(zip(a,b)) if u!=v),min(len(a),len(b)));alive=True;run=0
        for k in range(1,66):
            valid=k<=64 and 0<fork<min(len(a),len(b)) and fork+k<min(len(a),len(b));hit=valid and a[fork+k]==b[fork+k]
            if valid and alive:risk[k-1]+=1
            if hit:
                if alive:first[k-1]+=1;alive=False
                run+=1
            elif run:runs.append(run);run=0
    e=sum(first[:4])/sum(risk[:4]) if sum(risk[:4]) else None;l=sum(first[4:8])/sum(risk[4:8]) if sum(risk[4:8]) else None
    offsets=[];N=0
    for s in S:offsets.append(N);N+=len(s)
    par=list(range(N))
    def root(x):
        while par[x]!=x:par[x]=par[par[x]];x=par[x]
        return x
    direct=set()
    for h in H:
        for t in range(h['length']):
            x=offsets[h['i']]+h['start']+t;y=offsets[h['j']]+h['other_start']+t
            direct.add(tuple(sorted((x,y))));par[root(y)]=root(x)
    sizes=Counter(root(i) for i in range(N));nontrivial=[n for n in sizes.values() if n>1]
    return dict(first_counts=first,risk_counts=risk,H=l/e if e else None,Lmax=max(runs,default=0),run13_count=sum(n>=13 for n in runs),flatness=flat(sum(S,[])),b=flat([v for s,n in zip(S,(24,24,24,5,9,5,20,20,20)) for v in s[n:]]),R=sum(n-1 for n in nontrivial),J=sum(n*(n-1)//2 for n in nontrivial),M=max(nontrivial,default=1),repeat_direct_edges=len(direct),repeat_positions_constrained=sum(nontrivial),repeat_nontrivial_classes=len(nontrivial))

def measure(q,cap=.05):
    if q.get('FAIL'):return {k:q[k] for k in ('trial','id','language','replica','FAIL')}
    v=recount(q['S'],q['H']);v.update(lag(q['S']));v.update(decide(v));v.update(extra(q['S'],q['H']))
    g=graph_measure(q['S'],cap);certify(q['S'],g)
    v.update(U=g['U'],OCT_lower=g['lower'],OCT_upper=g['upper'],packing_lower=g['packing_lower'],OCT_exact=g['exact'])
    v.update({k:q[k] for k in ('trial','id','language','book','replica')});v['doubles']=sum(a==b for s in q['S'] for a,b in zip(s,s[1:]));return v,g
