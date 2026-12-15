"""Follow-up 4: fair-bit mass of simultaneous returns and few forced pairs."""
import sys
import time
from itertools import product
from functools import lru_cache
import numpy as np
from base import (X, C, A, TMP, LANG, rng, dump, selected, NEXT, EP, EQ, EC, CP, CQ, CC)
from fresh import samples

F = selected('W778/bitspace.py', ('make_clauses','reduce_graph','masks','solve','hits_for'),
             dict(lru_cache=lru_cache,P=X.OP,Q=X.OQ,C=X.OC))


def contract(n,edges,terms):
    comp = list(range(n))
    for u,v in edges:
        a,b = comp[u],comp[v]
        if a!=b:
            comp = [a if x==b else x for x in comp]
    roots = sorted(set(comp))
    lab = [roots.index(i) for i in comp]
    rules = [tuple(sorted(set(tuple(sorted((lab[u],lab[v]))) for u,v in clause if lab[u]!=lab[v])))
             for clause in terms]
    return len(roots),lab,sorted(rules,key=len)


def independent(n,edges,terms):
    """Recursive direct fixing with propagation of parity for one-edge residual clauses."""
    graph = [set() for _ in range(n)]
    for u,v in edges:
        graph[u].add(v)
        graph[v].add(u)
    groups = []
    labels = {}
    for i in range(n):
        if i not in labels:
            st = [i]
            while st:
                u = st.pop()
                if u not in labels:
                    labels[u]=i
                    st.extend(graph[u])
            groups.append(i)
    rules = [[(labels[u],labels[v]) for u,v in term if labels[u]!=labels[v]] for term in terms]
    def branch(free,todo,limit):
        if limit<0:
            return 0
        if not todo:
            return 1<<free
        clause = min(todo,key=len)
        if not clause:
            rest = todo.copy()
            rest.remove(clause)
            return branch(free,rest,limit-1)
        u,v = clause[0][:2]
        total = 0
        for invert in [0,1]:
            remain = []
            for part in todo:
                new = []
                for i,j,*k in part:
                    flag = (k[0] if k else 0) ^ (invert and (i==v or j==v))
                    i,j = (u if i==v else i),(u if j==v else j)
                    if i==j:
                        if flag:
                            break
                    else:
                        new.append((i,j,flag))
                else:
                    remain.append(new)
            total+=branch(free-1,remain,limit)
        return total
    return (1<<len(groups),branch(len(groups),rules,0),branch(len(groups),rules,1))


def count(n,edges,terms,verify):
    k,lab,rules = contract(n,edges,terms)
    a,b,d,w = F['solve'](rules,k)
    if a is None:
        return (1<<k,-1,-1,d)
    if w is not None:
        bits = [w[i] for i in lab]
        assert all(bits[i]==bits[j] for i,j in edges)
        assert F['hits_for'](terms,bits)==(0 if a else 1)
    if verify:
        assert (1<<k,a,b) == independent(n,edges,terms)
    return (1<<k,a,b,d)


def tiny():
    g = rng('partition','tiny')
    tested = 0
    for n in range(2,11):
        for _ in range(64):
            edges = [g.sample(range(n),2) for _ in range(g.randrange(n))]
            clauses = [[g.sample(range(n),2) for _ in range(g.randrange(5))]
                       for j in range(g.randrange(15))]
            c,a,b,_ = count(n,edges,clauses,True)
            vals = [F['hits_for'](clauses,w) for w in product((0,1),repeat=n)
                    if all(w[i]==w[j] for i,j in edges)]
            assert (c,a,b)==(len(vals),vals.count(0),vals.count(0)+vals.count(1))
            tested+=1
    return tested


def run(lang,n,pilot):
    g = rng('partition','pilot' if pilot else 'study',lang)
    t = time.perf_counter()
    out = np.empty((n,3,3,4),np.int64)
    stats = [0,0]
    for lo in range(0,n,100):
        x = samples(g,lang,min(n-lo,100),stats)
        e = C['equal'](x)
        hits = e[:,NEXT] & e[:,NEXT+1]
        for j,row in enumerate(x.tolist()):
            last = [(row[p][c],row[q][c]) for p,q,c in zip(EP,EQ,EC)]
            all_edges = set()
            for h,m in enumerate([2,3,4]):
                bigrams = F['make_clauses'](row,NEXT[hits[j]],1,m)
                all_edges = {(row[p][d],row[q][d]) for p,q,c in zip(CP,CQ,CC)
                             for d in range(c-m,c) if row[p][d]!=row[q][d]}
                assert set(last)<=all_edges
                for a,eq in enumerate(([],last,sorted(all_edges))):
                    ans = count(A[lang],eq,bigrams,lo+j < (2 if pilot else 20))
                    out[lo+j,h,a] = ans
        if (lo+len(x))%1000==0:
            print(lang,lo+len(x),round(time.perf_counter()-t,2),flush=True)
    data = {}
    for h,m in enumerate((2,3,4)):
        for a,s in enumerate(('free','last','all')):
            r = out[:,h,a]
            good = r[:,1]>=0
            bounds_l = np.maximum(0,r[:,:3])
            bounds_u = np.where(good[:,None],bounds_l,r[:,[0]])
            v = bounds_l/2**A[lang]
            data[f'{m}-{s}']=dict(complete=int(good.sum()),max_active=int(r[:,3].max()),
                  possible=(bounds_l>0).sum(0),lower=v.mean(0),upper=(bounds_u/2**A[lang]).mean(0),
                  se=v.std(0,ddof=1)/np.sqrt(n),numerators=bounds_l.sum(0))
    assert (out[:,:,1,0] == out[:,[0],1,0]).all()
    assert (np.diff(out[:,:,2,0],axis=1)<=0).all()
    if (out[:,:,:,1]>=0).all():
        assert (np.diff(out[:,:,:,:3],axis=2)<=0).all()
    sec = time.perf_counter()-t
    print(lang,n,'seconds',sec,'max_active',int(out[:,:,:,3].max()),flush=True)
    if not pilot:
        np.save(TMP/f'partition-{lang}.npy',out)
    return dict(n=n,seconds=sec,stats=stats,cells=data)


if __name__ == '__main__':
    if sys.argv[1]=='pilot':
        dump('pilot',dict(tiny=tiny(),run=[run(l,200,True) for l in LANG]))
    else:
        lang = sys.argv[1]
        dump('partition_'+lang,run(lang,int(sys.argv[2]),False))
