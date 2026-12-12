"""Position-only adversary. No source letters enter the design objective."""
import time
from itertools import permutations
from draws import *

start = time.process_time()
def moved(p,d):
    return tuple((c+d)%6 for c in p)

def weight(p,n,d):
    route = audit.path(n,moved(p,d))
    ids = running.restore(route,p)
    return sum(ids[i:i+4]==list(range(ids[i],ids[i]+4)) for i in range(n-4))

def design(p):
    dp = {0:(0,())}
    for n in LENGTHS:
        nxt = {}
        for d in range(1,6):
            w = weight(p,n,d)
            for mask,(cost,ds) in dp.items():
                m = mask | 1<<(d-1)
                nxt[m] = min((cost-w,ds+(d,)),nxt.get(m,(1,())))
        dp = nxt
    return dp[31][0],p,dp[31][1]

designs = sorted(map(design,running.ORDERS))
books,counts,replay = sources()
tables = running.tables_for(counts)
cases = generate(books,'development',False)
for j,(cost,p,ds) in enumerate(designs):
    cols = [moved(p,d) for d in ds]
    wires = [[emit([b],(u,b[0]))[0] for u,b in zip(cols,c['plain'])] for c in cases]
    if all(map(samples.full,wires)):
        break
else:
    raise RuntimeError
assert len(set(cols))==5 and p not in cols
# Assign one representative body for each displacement, optimize others freely.
weights = []
for n in LENGTHS:
    row = []
    for order in [moved(p,d) for d in range(1,6)]:
        indices = [i for c in order for i in range(c,n-1,6)]
        src = [a for _,a in sorted(zip(audit.path(n,p),indices))]
        row.append(sum(all(src[i+t]==src[i]+t for t in (1,2,3)) for i in range(n-4)))
    weights.append(row)
def objective(reps):
    default = [r.index(max(r)) for r in weights]
    for d,i in enumerate(reps):
        default[i]=d
    return -sum(r[t] for r,t in zip(weights,default)),tuple(t+1 for t in default)
assert min(map(objective,permutations(range(9),5)))==(cost,ds)
print(j,cost,p,ds,flush=True)
rows = []
for wire,c in zip(wires,cases):
    assert [audit.forward([b],(u,b[0]))[0] for u,b in zip(cols,c['plain'])]==wire
    o = running.solve(wire,tables)
    audit.verify(wire,o,replay)
    sel = o['offer']
    exact = [i for i,b in enumerate(c['plain']) if sel and b[1:]==sel['text'][i][1:]]
    print(sel and sel['key'],exact,flush=True)
    rows.append(dict(exact=exact,out=o))
write(OUT/'adversary.json',dict(rank=j,kept=-cost,target=p,displacements=ds,
      data=rows,cpu=time.process_time()-start))
