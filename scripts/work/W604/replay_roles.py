"""Re-enumerate all rank masks up through the claimed optimum, using
endpoint constraints then a forward nondeterministic stack on each panel."""
import json
from itertools import combinations
from common import OUT,eyes
from roles import replay

data=json.loads((OUT/'roles.json').read_text())
rows,_=eyes()
parity=[]
for x in range(83):
    parity.append({i for i,r in enumerate(rows) if r.count(x)%2})
by_ends={}
def options(left,right):
    if (left,right) not in by_ends:
        subsets=[]
        for n in range(4,5+data['minimum']):
            for indices in combinations(range(16),n):
                if len({x//4 for x in indices})!=4 or len({x%4 for x in indices})!=4:continue
                allowed=[sum(1<<(j%4) for j in indices if j//4==i) for i in range(4)]
                if any(not (allowed[i]&5) for i in left): continue
                if any(not (allowed[i]&10) for i in right): continue
                swapped=[sum(1<<((j%4)^2) for j in indices if j//4==i) for i in range(4)]
                if allowed<=swapped:subsets.append(allowed)
        by_ends[left,right]=subsets
    return by_ends[left,right]

hits=[]
tests=0
for a,b,c,d in combinations(range(83),4):
    if parity[a]^parity[b]^parity[c]^parity[d]:continue
    ranks=[a,b,c,d]
    ts=[[(i,ranks.index(x)) for i,x in enumerate(r) if x in ranks] for r in rows]
    if not all(ts):continue
    left=frozenset(t[0][1] for t in ts)
    right=frozenset(t[-1][1] for t in ts)
    if len(left&right)>data['minimum']:continue
    for m in options(left,right):
        tests+=1
        if replay(ts,m):hits.append([ranks,m])
assert hits==data['opt']
print(len(by_ends),tests,hits)
