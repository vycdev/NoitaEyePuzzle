"""Implications of identical letters reading fixed slots and permuting slots.
Only equality consequences are computed. No assignments of unknown letters.
"""
from projection import *
sys.path.insert(0,str(Path(__file__).resolve().parent))
import controls as practice_module
from collections import defaultdict

def components(edges):
    # Coordinates are 160*p+c (room for the boundary after a panel).
    adj=defaultdict(set)
    for i,j in edges:
        adj[i].add(j)
        adj[j].add(i)
    group={}
    for i in sorted(adj):
        if i in group:continue
        todo=[i]
        while todo:
            k=todo.pop()
            if k in group:continue
            group[k]=i
            todo.extend(adj[k])
    return group

def close(labels):
    groups=defaultdict(list)
    for v,k in labels.items():groups[k].append(v)
    return sorted(pair for g in groups.values() for pair in it.combinations(sorted(g),2))

def implied(edges):
    # Independent transitive expansion by neighbourhoods.
    sets=defaultdict(set)
    for i,j in edges:
        whole=sets[i]|sets[j]|{i,j}
        for v in whole:sets[v]=whole
    pairs={(i,j) for i in sets for j in sets[i] if i<j}
    assert sorted(pairs)==close(components(edges))
    spans=[]
    for i,j in sorted(pairs):
        if (i-1,j-1) in pairs:continue
        n=1
        while (i+n,j+n) in pairs:n+=1
        spans.append((i,j,n))
    return spans

def tied_run_ok(z,spans):
    for i,j,n in spans:
        if n<2:continue
        x=[z[i+k] for k in range(n)]
        y=[z[j+k] for k in range(n)]
        if len(set(x))!=len(set(y)) or len(set(x))!=len(set(zip(x,y))):return False
    return True

def join(z,edges,labels):
    # Lazy components of (boundary, card). A merge creates new pairs to
    # propagate forward or backward through matching reader moves.
    units={}
    todo=[((i,z[i]),(j,z[j])) for i,j in edges]
    while todo:
        a,b=todo.pop()
        A=units.setdefault(a,{a[0]:a[1]})
        B=units.setdefault(b,{b[0]:b[1]})
        if A is B:continue
        if len(A)<len(B):A,B=B,A
        if any(j in A for j in B):return 0
        for i,x in A.items():
            for j,y in B.items():
                if i in labels and labels[i]==labels.get(j):todo.append(((i+1,x),(j+1,y)))
                if i-1 in labels and labels[i-1]==labels.get(j-1):todo.append(((i-1,x),(j-1,y)))
        for j,y in B.items():units[j,y]=A
        A.update(B)
    for i,g in z.items():
        comp=units.get((i+1,g),{i+1:g})
        if any(z.get(j)==y for j,y in comp.items()):return 1
    return 2

def relation(z,pairs):
    # Independent: track all pairwise equalities. Extend by transitivity,
    # including pairs involving intermediate cards that were never emitted.
    rel=defaultdict(set)
    todo=[(i*100+z[i],j*100+z[j]) for i,j in pairs]
    while todo:
        u,v=todo.pop()
        if u==v or u in rel[v]:continue
        i,j=u//100,v//100
        if i==j:return 0
        for w in rel[u]:todo.append((v,w))
        for w in rel[v]:todo.append((u,w))
        rel[u].add(v)
        rel[v].add(u)
        a,b=sorted((i,j))
        if (a,b) in pairs:todo.append((u+100,v+100))
        if (a-1,b-1) in pairs:todo.append((u-100,v-100))
    readers={i*100+x for i,x in z.items()}
    for u in readers:
        if u+100 in readers or rel.get(u+100,set())&readers:return 1
    return 2

def outcome(z,edges,labels,pairs,spans):
    a=join(z,edges,labels)
    b=relation(z,pairs)
    assert a==b
    if not tied_run_ok(z,spans):
        assert a==0
        return 'run conflict'
    return ['joint conflict','universal conflict','compatible'][a]

def tiny():
    # Two short panels in different initial orders, the first two letters
    # reversed. Exhaust reader choices, moves and initial decks to certify
    # that neither closure removes a legal pair. Also audit every pair of
    # three-card outputs, including impossible ones.
    words=[[0,1,2],[1,0,2]]
    edges=[(0,161),(1,160),(2,162)]
    labs=components(edges)
    pairs=set(close(labs))
    spans=implied(edges)
    def score(a,b):
        z={160*p+i:x for p,r in enumerate([a,b]) for i,x in enumerate(r)}
        return outcome(z,edges,labs,pairs,spans)
    allrows=list(it.product(range(3),repeat=3))
    scores={(a,b):score(a,b) for a,b in it.product(allrows,repeat=2)}
    orders=list(it.permutations(range(3)))
    total=universal=0
    for R in allrows:
        for U in it.product(orders,repeat=3):
            safe=all(U[x][r]!=R[x] for x in range(3) for r in R)
            outs=[[] for _ in words]
            for p,word in enumerate(words):
                for B in orders:
                    seq=[]
                    for x in word:
                        seq.append(B[R[x]])
                        B=[B[k] for k in U[x]]
                    outs[p].append(tuple(seq))
            for key in it.product(*outs):
                s=scores[key]
                assert s in ('compatible','universal conflict')
                total+=1
                if safe:
                    assert s=='compatible'
                    universal+=1
    assert universal
    return dict(pairs=Counter(scores.values()),settings=total,universal=universal)

EDGES=[(p*160+i+1,q*160+j+1) for (p,i),(q,j) in w.TIES['trim_edges']]
LABELS=components(EDGES)
PAIRS=set(close(LABELS))
SPANS=implied(EDGES)
PREFIX=[(p*160+i+1,q*160+j+1) for (p,i),(q,j) in w.TIES['prefix_edges']]
assert max(v%160 for e in PREFIX for v in e)<min(v%160 for v in LABELS)-1
assert set(close(components(EDGES+PREFIX)))==PAIRS|set(close(components(PREFIX)))

def evaluate(z):
    return outcome(z,EDGES,LABELS,PAIRS,SPANS)

def practice_check(z,frame):
    check={p*160+frame+t:x for p,g in enumerate(z) for t,x in enumerate(g)}
    assert evaluate(check)=='compatible'

def internal_region(rows,cell,tr):
    stop,frame,inv=cell
    Q=masks(stop,inv,max(map(len,rows))-frame)
    return {160*p+c:Q[tr[c-33]].index(g[c]) for p,g in enumerate(rows)
            for c in range(33,min(105,len(g)))}

def main():
    tic=time.process_time()
    checks=tiny()
    print(checks,flush=True)
    rows=w.inputs()
    assert len(practice_module.practice(rows,practice_check))==48
    summary=[]
    for tag,rows,decks,cell,seen in passing():
        base={160*p+c:g[c] for p,g in enumerate(rows) for c in range(33,min(105,len(g)))}
        counts=Counter()
        weights=Counter()
        for tr,n in seen.items():
            s=evaluate(internal_region(rows,cell,tr))
            counts[s]+=1
            weights[s]+=n
        record=dict(tag=tag,cell=cell,identity=evaluate(base),counts=counts,ways=weights)
        summary.append(record)
        print(record,flush=True)
    dump('joint.json',dict(tiny=checks,practice=48,rows=summary,implied_pairs=len(PAIRS),
        spans=[(i//160,i%160,j//160,j%160,n) for i,j,n in SPANS],cpu=time.process_time()-tic))

if __name__=='__main__':main()
