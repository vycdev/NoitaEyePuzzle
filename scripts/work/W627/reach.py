"""Reachability and bounds on number of unsupported clocks per clean stretch."""
from trial import OUT, books, MENU, ring, load, L
from windows import BANKS, KEYS
import json,time,itertools

def reach(rows,bank):
    clocks=list(zip(*rows))
    pops={(s,)*len(rows) for s in range(83)}
    counts=[]
    for col in clocks:
        generated={tuple((x-y)%83 for x,y in zip(col,v)) for v in pops
                   if all((x-y)%83 in bank for x,y in zip(col,v))}
        counts.append(len(generated))
        pops.update(generated)
        pops.add(col)
    return counts

def projection(rows,bank,miss,ids):
    # For paths consisting entirely of P edges, predecessors are determined
    # by the desired endpoint vector and the current ciphertext.
    alphabet=list(itertools.product(bank,repeat=len(ids)))
    prev={}
    for t,col in enumerate(zip(*(rows[i] for i in ids))):
        cur={}
        for p in alphabet:
            before=tuple((a-b)%83 for a,b in zip(col,p))
            cur[p]=max(prev.get(p,0),int(miss[t])+prev.get(before,0))
        prev=cur
    return max(prev.values())
def run():
    start=time.perf_counter()
    rows=[v[1:98] for v in load().values()]
    data={}
    for bank in BANKS:
        for book in books():
            for idx in KEYS:
                planted=[ring(x[:97],MENU[idx],True)[0] for x in book[:9]]
                assert min(reach(planted,bank))>0
        counts=reach(rows,bank)
        miss=[c==0 for c in counts]
        print(len(bank),sum(miss),max(counts),[t for t,x in enumerate(miss) if x],flush=True)
        projections=[]
        for r in (1,2):
            bounds=[(projection(rows,bank,miss,g),g) for g in itertools.combinations(range(9),r)]
            projections.append(bounds)
            print(min(bounds),flush=True)
        data[len(bank)]=dict(counts=counts,bounds=projections)
    data['seconds']=time.perf_counter()-start
    print(data['seconds'])
    (OUT/'reach.json').write_text(json.dumps(data)+'\n')
if __name__=='__main__':run()
