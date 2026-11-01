"""Synthetic last-write generator and independent diagonal/window theorem engine."""
from collections import defaultdict
from itertools import combinations, permutations
from observer801 import metrics

CATEGORIES=('F','C','B','O')

def construct(bases, books, plan):
    text=[list(x) for x in bases]
    provenance=[[dict(kind='residual',value=c) for c in x] for x in bases]
    for serial,w in enumerate(plan):
        i,start,book,at,n,donor=w
        assert at>=0 and at+n<=len(books[book])
        for u in range(n):
            t=start+u
            if 0<=t<len(text[i]):
                text[i][t]=books[book][at+u]
                provenance[i][t]=dict(kind='donor',donor=donor,book=book,at=at+u,
                                      column=u,write=serial)
    return dict(bodies=[''.join(x) for x in text], provenance=provenance,
                books=books,plan=plan,bases=bases)

def same_donor(a,b):
    return (a is not None and b is not None and a['kind']==b['kind']=='donor'
            and (a['donor'],a['column'])==(b['donor'],b['column']))

def segments(mask):
    out=[]; begin=None
    for t,v in enumerate(list(mask)+[False]):
        if v and begin is None: begin=t
        if not v and begin is not None:
            out.append((begin,t));begin=None
    return out

def donor_segments(a,b,lo,hi,d):
    out=[];begin=None;previous=None
    for p in range(lo,hi+1):
        key=None
        if p<hi and same_donor(a[p],b[p+d]):
            key=(a[p]['donor'],a[p]['column']-p)
        if key!=previous:
            if previous is not None:out.append((begin-lo,p-lo))
            begin=p if key is not None else None
        previous=key
    return out

def edge_intervals(edges):
    groups=defaultdict(set)
    for (i,p),(j,q) in edges:
        groups[i,j,q-p].add(p)
    out=[]
    for (i,j,d),positions in sorted(groups.items()):
        for p in sorted(positions):
            if p-1 not in positions:
                end=p+1
                while end in positions:end+=1
                out.append((i,j,d,p,end))
    return out

def engine(case,L,s):
    bodies=case['bodies'];prov=case['provenance'];T=L+s
    literal=set();forced=set();runs=[];forced_intervals=[];promotions=[]
    for i,a in enumerate(bodies):
        for j in range(i+1,len(bodies)):
            b=bodies[j]
            for d in range(1-len(a),len(b)):
                if not d:continue
                lo=max(0,-d);hi=min(len(a),len(b)-d)
                eq=[a[p]==b[p+d] for p in range(lo,hi)]
                equal_runs=segments(eq)
                for x,y in equal_runs:
                    if y-x>=T:
                        p=lo+x;q=p+d;n=y-x
                        runs.append((i,j,p,q,n))
                        literal.update(((i,t),(j,t+d)) for t in range(p+s,p+n))
                for x,y in donor_segments(prov[i],prov[j],lo,hi,d):
                    p=lo+x;end=lo+y
                    assert all(eq[x:y]),'inconsistent donor provenance'
                    alpha=0;beta=0
                    while x-alpha>0 and eq[x-alpha-1]:alpha+=1
                    while y+beta<len(eq) and eq[y+beta]:beta+=1
                    eligible=(y-x+alpha+beta>=T)
                    admitted=[t for t in range(p,end)
                              if ((i,t),(j,t+d)) in literal]
                    predicted=list(range(max(p,p-alpha+s),end)) if eligible else []
                    assert admitted==predicted, 'promotion criterion'
                    if y-x>=T:
                        forced_intervals.append((i,j,d,p+s,end))
                        forced.update(((i,t),(j,t+d)) for t in range(p+s,end))
                    if y-x<T and admitted:
                        promotions.append((i,j,d,p,end,alpha,beta,len(admitted)))
    assert forced<=literal
    categories={k:set() for k in (*CATEGORIES,'U')}
    for edge in literal:
        (i,p),(j,q)=edge;a=prov[i][p];b=prov[j][q]
        if a is None or b is None:k='U'
        elif edge in forced:k='F'
        elif same_donor(a,b):k='C'
        elif (a['kind']==b['kind']=='donor' and a['donor']!=b['donor']
              and (a['book'],a['at'])==(b['book'],b['at'])):k='B'
        else:k='O'
        categories[k].add(edge)
    intervals=[(i,j,q-p,p+s,p+n) for i,j,p,q,n in runs]
    return dict(runs=sorted(runs),edges=literal,forced=forced,categories=categories,
                promotions=sorted(promotions),literal=metrics(literal,intervals),
                forced_metrics=metrics(forced,forced_intervals))

def incidence(case,forced,added):
    # Retain singleton vertices; otherwise class merges can silently lose mass.
    vertices=[(i,p) for i,b in enumerate(case['bodies']) for p in range(len(b))]
    parent={v:v for v in vertices}
    def find(v):
        while parent[v]!=v:
            parent[v]=parent[parent[v]];v=parent[v]
        return v
    for a,b in forced:parent[find(a)]=find(b)
    blocks=defaultdict(set)
    for v in vertices:blocks[find(v)].add(v)
    roots={v:r for r,part in blocks.items() for v in part}
    graph=defaultdict(set)
    for a,b in added:
        ra,rb=roots[a],roots[b];graph[ra].add(rb);graph[rb].add(ra)
    seen=set();parts=[]
    for root in blocks:
        if root in seen:continue
        todo=[root];seen.add(root);part=set()
        while todo:
            r=todo.pop();part.update(blocks[r])
            for w in graph[r]-seen:seen.add(w);todo.append(w)
        if len(part)>1:parts.append(sorted(part))
    return sorted(parts)

def orders(result):
    """Intermediate M uses maximal selected-support intervals, documented separately."""
    final=[];increments=defaultdict(set)
    for order in permutations(CATEGORIES):
        edges=set();before=(0,0,0)
        for k in order:
            edges |= result['categories'][k]
            m=metrics(edges,edge_intervals(edges));now=(m['R'],m['J'],m['M'])
            increments[k].add(tuple(x-y for x,y in zip(now,before)))
            before=now
        final.append(before)
    assert len(set(final))==1
    assert final[0]==tuple(result['literal'][k] for k in ('R','J','M'))
    return {k:sorted(v) for k,v in increments.items()}

def unknown_bounds(case,L,s):
    """Independent unknown residuals; union of individually feasible T-windows."""
    known=[]
    for i,body in enumerate(case['bodies']):
        known.append([None if p is None else c for c,p in zip(body,case['provenance'][i])])
    lower=set();upper=set();T=L+s
    for i,a in enumerate(known):
        for j in range(i+1,len(known)):
            b=known[j]
            for p in range(len(a)-T+1):
                for q in range(len(b)-T+1):
                    if p==q:continue
                    pairs=list(zip(a[p:p+T],b[q:q+T]))
                    if all(x is None or y is None or x==y for x,y in pairs):
                        upper.update(((i,p+t),(j,q+t)) for t in range(s,T))
                    if all(x is not None and y is not None and x==y for x,y in pairs):
                        lower.update(((i,p+t),(j,q+t)) for t in range(s,T))
    return lower,upper
