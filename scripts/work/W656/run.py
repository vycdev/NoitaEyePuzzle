from itertools import permutations, product
from time import process_time as cpu
import sys
from pack import rows, verify, search, rng, save


def tiny():
    counts = {}
    for n in range(2,6):
        arcs = list(permutations(range(n),2))
        # BFS on unions of complete successor tables with p^3 = I.
        forms = {sum(1<<j for j,(x,y) in enumerate(arcs) if p[x]==y)
                 for p in permutations(range(n)) if all(p[p[p[i]]]==i for i in range(n))}
        samples = (range(1<<len(arcs)) if n<=4 else
                   [rng('tiny',i).randrange(1<<len(arcs)) for i in range(128)])
        best = {0:0}
        frontier = {0}
        while frontier:
            frontier = {m|p for m,p in product(frontier,forms)}-best.keys()
            best.update(dict.fromkeys(frontier,max(best.values())+1))
        counts[n] = [len(samples),len(forms),len(best)]
        for m in samples:
            optimum = min((k for a,k in best.items() if a&m==m),default=None)
            edges = [e for i,e in enumerate(arcs) if m>>i&1]
            for k in ([len(edges)] if optimum is None else range(max(0,optimum-1),optimum+1)):
                proof = search(edges,n,k,cpu()+10)
                assert (proof is not None)==(k==optimum)
                if proof is not None:
                    for f in (False,True):
                        verify(rows(proof,n,f),edges,n,k,f)
    return counts


def controls():
    counts = {}
    for k in (27,30):
        for arm in ('sparse','saturated'):
            total = tested = 0
            for i in range(24):
                rand = rng(arm+str(k),i)
                pool = rand.sample(range(1,83),82)
                planted = []
                for j in range(k):
                    x,y = pool[2*j:2*j+2]
                    rest = [a for a in range(1,83) if a not in (x,y)]
                    rand.shuffle(rest)
                    it = iter(rest)
                    planted.append([(0,x,y)]+list(zip(it,it,it))[:(3 if arm=='sparse' else 26)])
                p = rows(planted,83,False)
                full = {(a,b) for row in p for a,b in enumerate(row) if a!=b}
                verify(p,full,83,k,arm=='saturated')
                total+=len(full)
                demand = full if arm=='sparse' else {e for e in full if 0 in e}
                tested+=len(demand)
                proof = search(demand,83,k,cpu()+10,True)
                assert proof
                for f in (False,True):
                    verify(rows(proof,83,f),full if arm=='sparse' else demand,83,k,f)
                extra = demand|{(0,pool[-1])}
                assert len({y for x,y in extra if x==0})==k+1
                assert search(extra,83,k,cpu()+10) is None
            counts[arm+str(k)] = [24,total,tested]
    return counts


def main():
    start = cpu()
    small = tiny()
    print(small,flush=True)
    tests = controls()
    save('controls',dict(tiny=small,plants=tests,cpu=cpu()-start))
    print(tests,flush=True)
    sys.path.insert(0,'scripts/work/W634')
    from run import load
    packet = load()
    arcs = [list((x,y) for b in packet for x,y in zip(b[t:],b[t+1:])) for t in (0,1)]
    assert set(arcs[1])<=set(arcs[0])
    start = cpu()
    for i in range(32):
        proof = search(arcs[0],83,27,start+900,True,rng('main',i))
        if proof:
            break
    if not proof:
        proof = search(arcs[0],83,27,start+900)
    assert proof
    for k,f,t in product((27,30),(False,True),(0,1)):
        verify(rows(proof+[[]]*(k-27),83,f),arcs[t],83,k,f)
    record = dict(attempt=i,counts=[[len(a),len(set(a))] for a in arcs],cpu=cpu()-start)
    print(record)
    save('main',dict(record,triples=proof))


if __name__=='__main__':
    main()
