"""Small independent checker of W800's conditional four-stretch rejection.
Run from the repository root with Python 3. No solver or prior scripts needed.
"""
import csv
import json
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from time import process_time

# Zero-based raw coordinates, including c0.
names = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
P = 2147483647
L, R = 61, 98
given = [(1,64,2,74,19), (6,72,7,75,18), (6,61,8,62,13), (7,72,8,70,27)]
required = [(1,64,2,74,19), (6,69,7,72,21), (6,61,8,62,29), (7,72,8,70,27)]

def pairs(runs):
    return {((p,a+j),(q,b+j)) for p,a,q,b,n in runs for j in range(n)}

def inputs():
    with open('results/schedprice_2027_20261128/TIES.json') as f:
        edges = json.load(f)['trim_edges']
    raw = {((p,i+1),(q,j+1)) for (p,i),(q,j) in edges}
    assert pairs(given) <= raw
    # In a three-way column, two ties imply the third. Check each derived
    # link has a length-two proof using the original four stretches.
    links = pairs(given)
    both = links | {(y,x) for x,y in links}
    for i,j in pairs(required) - links:
        assert any(p==i and (q,j) in both for p,q in both)
    assert links <= pairs(required)
    g = {}
    with open('data/derived/trigrams.csv',newline='') as f:
        for row in csv.DictReader(f):
            v = names.index(row['message']), int(row['index'])
            assert v not in g
            g[v] = int(row['digits_base5'],5)
    assert len(g)==1036 and set(g.values())==set(range(83))
    return g

@lru_cache(None)
def completions(left,age):
    """Number of ways to add 'left' clocks after 'age' uses of this row."""
    if not left:
        return 1
    hold = completions(left-1,age+1) if age<16 else 0
    cut = completions(left-1,1) if age>=2 else 0
    return hold+cut

def run(g,stop,frame,inverse):
    # Compute only the rows that could be used. Jump over all earlier draws.
    rows = {}
    for s in range(L-15,R+1):
        state = 234899046*pow(16807,stop+82*(s-frame),P)%P
        q = list(range(83))
        for i in range(82,0,-1):
            state = state*16807%P
            j = (i*state+P//2)//P
            q[i],q[j] = q[j],q[i]
        rows[s] = q if inverse else [q.index(i) for i in range(83)]
    # At t, both sides of each listed column pair have become known.
    panels = sorted({v for p,a,q,b,n in required for v in (p,q)})
    checks = [[] for _ in range(R+1)]
    for number,(p,a,q,b,n) in enumerate(required,1):
        for i,j in combinations(range(n),2):
            checks[max(a,b)+j].append((number,p,a+i,a+j,q,b+i,b+j))
    z = [[None]*(R+1) for _ in names]
    fail = Counter()
    first = Counter()
    starts = [None]*(R+1)
    nodes = 0
    def add(t,s):
        nonlocal nodes
        nodes += 1
        starts[t] = s
        for p in panels:
            z[p][t] = rows[s][g[p,t]]
        age = t-s+1
        for number,p,i,j,q,k,l in checks[t]:
            if (z[p][i]==z[p][j]) != (z[q][k]==z[q][l]):
                cut = int(starts[i]!=starts[j])+2*int(starts[k]!=starts[l])
                assert cut, 'no change of row on either comparison'
                weight = completions(R-t,age)
                fail[t] += weight
                first[number,cut] += weight
                return
        assert t<R, 'a complete schedule survived the four stretches'
        if age>=2:
            add(t+1,t+1)
        if age<16:
            add(t+1,s)
    for s in range(L-15,L+1):
        add(L,s)
    total = sum(completions(R-L,age) for age in range(1,17))
    assert sum(fail.values())==sum(first.values())==total
    return dict(stop=stop,frame=frame,direction='I' if inverse else 'W',
                paths=total,nodes=nodes,last=max(fail),failed_at=dict(sorted(fail.items())),
                first_by_run_cut=[[i,j,n] for (i,j),n in sorted(first.items())])

if __name__=='__main__':
    tic = process_time()
    g = inputs()
    cells = [run(g,*c) for c in product([9,82,83],[1,3],[False,True])]
    print('Paths per cell',cells[0]['paths'],'last clock per cell',[d['last'] for d in cells])
    with open('results/work/W800/four.json','w') as f:
        json.dump(dict(given=given,required=required,cells=cells,cpu=process_time()-tic),f,indent=1)
        f.write('\n')
