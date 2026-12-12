from screen import *
from graphlib import TopologicalSorter, CycleError

def feasible(orders):
    graph=TopologicalSorter()
    for seq in orders:
        for a,b in zip(seq,seq[1:]): graph.add(b,a)
    try:
        witness=list(graph.static_order())
    except CycleError:
        return False
    return all(len(seq)<2 or sorted(seq,key=witness.index)==seq for seq in orders)

def closure(orders):
    reach=[0]*83
    for seq in orders:
        for a,b in combinations(seq,2): reach[a]|=1<<b
    for i,mask in enumerate(reach):
        for j,row in enumerate(reach):
            if row>>i&1: reach[j]|=mask
    return not any(row>>j&1 for j,row in enumerate(reach))

def run():
    start=time.monotonic()
    x,fixed=load()
    sets=json.loads((OUT/'screen.json').read_text())['names']
    assert sets==[sorted(k for k,n in Counter(w).items() if n>=2 and not m.intersection(j for j,v in enumerate(w) if v==k)) for m,w in zip(fixed,x)]
    seq=[sorted(s,key=w.index) for s,w in zip(sets,x)]
    for sample,expected in [([[0,1],[1,2],[2,0]],False),([[0,2],[0,1,2]],True),
                            ([sorted(s,key=w.index) for s,w in zip(sets,plant(setup(x,fixed),sets,rng('proof',0),True))],True)]:
        assert feasible(sample)==closure(sample)==expected
    incidence={}
    for i,s in enumerate(sets):
        for p in combinations(s,2): incidence.setdefault(p,set()).add(i)
    counts=Counter(map(len,incidence.values()))
    splits=Counter()
    for train in combinations(range(9),5):
        bound=sum(len(p.difference(train)) for p in incidence.values() if len(p.intersection(train))>=2)
        direct=sum(sum(a in sets[i] and b in sets[i] for i in train)>=2
                   for j in range(9) if j not in train for a,b in combinations(sets[j],2))
        assert bound==direct
        splits[bound]+=1
    overlap=[]
    for (a,b),panels in incidence.items():
        if len(panels)<2: continue
        rows=[[NAMES[i],x[i].index(a),x[i].index(b)] for i in sorted(panels)]
        overlap.append([a,b,rows,len({j<k for _,j,k in rows})>1])
    good=[]
    for mask in range(512):
        subset=[s for i,s in enumerate(seq) if mask>>i&1]
        ok=feasible(subset)
        assert ok==closure(subset)
        if ok: good.append([name for i,name in enumerate(NAMES) if not mask>>i&1])
    best=min(map(len,good))
    result=dict(incidence=counts,splits=splits,overlap=overlap,compatible=len(good),
                min_drop=[d for d in good if len(d)==best],seconds=time.monotonic()-start)
    print(result)
    (OUT/'support.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__': run()
