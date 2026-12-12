"""Variable-length suffix sensitivity under the fixed prefix."""
import itertools
import json
import time
import trial as t
import paths


def tiny():
    for s in itertools.product(range(4),repeat=4):
        moves=[{(j+1)%4} if i%2==0 else set(range(4)) for i,j in enumerate(s)]
        graph=paths.graph(4,s,moves)
        got=paths.upper(4,graph,{0},1)['deficit']
        scores=[]
        for dest in itertools.product(*moves):
            deck=list(range(4))
            hits=[0]*4
            for j,q in zip(s,dest):
                item=deck.pop(j)
                hits[item]+=1
                deck.insert(q,item)
            scores.append(len(s)-hits[0]-max(hits[1:]))
        assert got<=min(scores)
        assert got==min(paths.upper(4,graph,{0,v})['deficit'] for v in range(1,4))


def check(parents,tolls,k):
    # Recompute the certificate by forward scores, independently for each source.
    n=83
    profits=[]
    for src in range(n):
        best=[-10000]*n
        best[src]=0
        for p,w in zip(parents,tolls):
            best.append(max(best[j] for j in paths.bits(p))+1-w)
        profits.append(max(best))
    limit=sum(profits[:30])+sum(tolls)
    if k>30:
        limit+=sum(profits[68:])
    if k==56:
        limit+=sum(sorted(profits[30:68])[-11:])
    return len(parents)-limit


def bounds(s,length):
    shift=[t.ABC.index(c)+1 for c in t.B[:-5]]
    moves=[]
    for i,j in enumerate(s):
        phase=i%(22+length)
        moves.append({(j+shift[phase])%83} if phase<22 else set(range(83)))
    parents=paths.graph(83,s,moves)
    assert paths.independent(83,s,moves)==parents
    rows=[]
    for k in (30,45,56):
        good=set(range(30))
        if k>30:
            good.update(range(68,83))
        r=paths.upper(83,parents,good,11 if k==56 else 0)
        assert check(parents,r['paid'],k)==r['deficit']
        rows.append(r)
    return rows


if __name__=='__main__':
    start=time.perf_counter()
    tiny()
    for text in t.verse():
        assert all(r['deficit']==0 for r in bounds(t.inverse(text,'AB+'),5))
    result=[]
    packet=t.inputs()
    for length in range(6):
        rows=[bounds(s[2:],length) for s in packet]
        total=[sum(r['deficit'] for r in support) for support in zip(*rows)]
        print(length,total,flush=True)
        result.append(dict(bounds=total,panels=rows))
    elapsed=time.perf_counter()-start
    print(elapsed)
    (t.OUT/'variable.json').write_text(json.dumps(dict(seconds=elapsed,result=result))+'\n')
