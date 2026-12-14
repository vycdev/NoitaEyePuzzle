from arcs import *
from local import limit
from functools import reduce
from operator import or_

def union(z):
    return reduce(or_,z,0)

def graph(a,sets):
    m=union(sets)
    h=[dict.fromkeys(bits(m),0) for _ in range(2)]
    for w in sets:
        for i,j in itertools.combinations(bits(w),2):
            t=a[i][1]>a[j][1]
            h[t][i]|=1<<j
            h[t][j]|=1<<i
    return h

def valid(a,sets,z):
    # At a single instant, read each lane in opening order. Empty stacks
    # backwards and queues forwards. End times must then increase strictly.
    for w in sets:
        line=[[] for _ in range(4)]
        for i in bits(w):line[z[i]].append(a[i][1])
        for j,l in enumerate(line):
            if l!=sorted(l,reverse=j<2):return False
    return True

def witness(a,sets):
    g=graph(a,sets)
    z=dsatur(g,2,2)
    if z['status']=='SAT':
        assert valid(a,sets,z['route'])
        return z['route']
    assert boolean(g,2,2)['status']=='UNSAT'
    return None

def minimum(a,maxima):
    tests=[]
    for k in range(1,len(maxima)+1):
        bad=[]
        tested=0
        for times in itertools.combinations(maxima,k):
            sets=[maxima[t] for t in times]
            tested+=1
            if witness(a,sets) is None:bad.append(times)
        tests.append(tested)
        if bad:
            best=min(bad,key=lambda ts:(size(union(maxima[t] for t in ts)),ts))
            return dict(tests=tests,bad=bad,best=best)
    raise AssertionError

def mus(a,sets,rev=False):
    # Enumerate inclusion-minimal obstructions. At every node, all answers
    # must include 'must' and be subsets of 'pool'.
    g=graph(a,sets)
    memo={}
    answers=set()
    def ok(m):
        if m not in memo:
            if rev:
                route=other(limit(g,m),2,2)
            else:route=dsatur(limit(g,m),2,2)
            assert route['status']!='UNKNOWN'
            memo[m]=route['status']=='SAT'
            if memo[m]:assert valid(a,[m&c for c in sets],route['route'])
        return memo[m]
    count=0
    def branch(pool,must):
        nonlocal count
        count+=1
        if ok(pool):return
        r=pool
        order=sorted(bits(pool^must),reverse=rev)
        for i in order:
            if not ok(r^(1<<i)):r^=1<<i
        if all(ok(r^(1<<i)) for i in bits(must)):
            answers.add(r)
        for i in sorted(bits(r^must),reverse=rev):
            branch(pool^(1<<i),must)
            must|=1<<i
    branch(union(sets),0)
    return dict(calls=len(memo),nodes=count,cores=sorted(answers,key=lambda m:(size(m),m)))

def project(a,sets):
    common=sets[0]&sets[1]
    d=[]
    for m in sets:
        possible=Counter()
        def visit(remaining,route):
            if remaining==0:
                possible[''.join(str(route[i]) for i in bits(common))]+=1
                return
            i=next(bits(remaining))
            for j in range(4):
                route[i]=j
                if valid(a,[m&(m^remaining|1<<i)],route):
                    visit(remaining^(1<<i),route)
                del route[i]
        visit(m,{})
        d.append(possible)
    assert d[0] and d[1] and not (d[0].keys()&d[1].keys())
    # Smallest projection still giving disjoint supports.
    ids=list(bits(common))
    for k in range(1,len(ids)+1):
        for sub in itertools.combinations(range(len(ids)),k):
            codes=[sorted({''.join(z[i] for i in sub) for z in c}) for c in d]
            if not set(codes[0])&set(codes[1]):
                return dict(common=ids,counts=list(map(lambda x:sum(x.values()),d)),
                            support=list(map(len,d)),on=[ids[i] for i in sub],codes=codes)

def repack(a,cuts):
    z=list(cuts)
    # Adjacent blocks separated after a given cut. A split can discard
    # all earlier assignments before processing the next cut.
    ends=[]
    for i in range(len(z)):
        lo=i
        hi=len(z)+1
        while hi-lo>1:
            j=(lo+hi)//2
            if witness(a,[cuts[t] for t in z[i:j]]) is not None:lo=j
            else:hi=j
        ends.append(lo)
    path=[0]
    while path[-1]<len(z):
        assert ends[path[-1]]>path[-1]
        path.append(ends[path[-1]])
    dp=[0]
    for j in range(1,len(z)+1):
        dp.append(1+min(dp[i] for i in range(j) if ends[i]>=j))
    assert dp[-1]==len(path)-1
    routes=[witness(a,[cuts[t] for t in z[i:j]]) for i,j in zip(path,path[1:])]
    return dict(path=[z[0]+i for i in path],routes=routes,
                single=[z[0]+i for i in range(1,len(z)) if ends[0]>=i and ends[i]==len(z)])

if __name__=='__main__':
    p,offset,x=next(r for r in frames()['M'] if r[0]==5)
    a=[(i+offset,j+offset) for i,j in links(x)]
    cuts={t:sum(1<<i for i,(l,r) in enumerate(a) if l<=t<r) for t in range(offset,offset+len(x))}
    maxima={t:m for t,m in cuts.items() if not any((m&~u)==0 and (m!=u or j<t) for j,u in cuts.items())}
    d=dict(arcs=a,maxima=maxima)
    d['min']=budget(minimum,a,maxima)
    print(d['min'],flush=True)
    sets=[maxima[t] for t in d['min']['best']]
    other=Native('partition')
    d['enumeration']=[budget(mus,a,sets,rev) for rev in (False,True)]
    other.close()
    assert d['enumeration'][0]['cores']==d['enumeration'][1]['cores']
    m=d['enumeration'][0]['cores'][0]
    d['signs']={i:x[a[i][0]-offset] for i in bits(m)}
    restricted=[u&m for u in sets]
    assert witness(a,restricted) is None
    d['deletions']={i:witness(a,[u&~(1<<i) for u in restricted]) for i in bits(m)}
    assert all(d['deletions'].values())
    if len(sets)==2:d['projection']=budget(project,a,restricted)
    d['repack']=budget(repack,a,cuts)
    print(d['signs'],d.get('projection'),d['repack'])
    (out/'instants.json').write_text(json.dumps(d,indent=1)+'\n')
