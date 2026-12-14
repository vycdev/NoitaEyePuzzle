"""Universal no-double repertoire sizes and independent occurrence covers."""
from collections import Counter
import sys
from screen import R,KEYS,NAMES,LENGTHS,OUT,eyes,it,json,tables,time
from capacity import rng_for
sys.path.insert(0,'scripts/work/W387')
import repertoire as graph
import repertoire_proof as proof


def certify(n,pairs,second):
    g=graph.collision_graph(n,pairs)
    witness,state,visits=graph.coloring_search(g,time.perf_counter()+30)
    active={x for x in range(n) if (x,x) not in second}
    adj={x:{y for y in active if (x,y) in second or (y,x) in second} for x in active}
    assert not any((x,y) in second for x in witness for y in witness)
    if state=='cap':
        return [witness,state,visits,0]
    end=time.perf_counter()+30
    try:
        tree=proof.build(g[0],len(witness)+1,g[1],end)
        nodes=proof.verify(tree,active,len(witness)+1,adj,end)
    except AssertionError:
        if time.perf_counter()<end:
            raise
        return [witness,'proof cap',visits,0]
    return [witness,state,visits,nodes]


def cost(weights,ring):
    # vertex cover. State = preceding vertex kept outside / inside cover.
    def line(first):
        no,yes=(10**8,weights[0]) if first else (0,10**8)
        for v in weights[1:]:
            no,yes=yes,min(no,yes)+v
        return min(no,yes) if first or not ring else yes
    return min(line(0),line(1))


def matching(edges):
    owner={}
    def add(i,blocked):
        for j in edges[i]:
            if j in blocked:
                continue
            blocked.add(j)
            if j not in owner or add(owner[j],blocked):
                owner[j]=i
                return True
        return False
    return sum(add(i,set()) for i in edges)


def calculate(packet,d):
    count=Counter()
    left={}
    right={}
    for i,row in enumerate(packet):
        for t,y in enumerate(row):
            a,x=(t,y) if d is None else (t%10,(y-t//10*d)%83)
            count[a,x]+=1
            if t%2:
                right.setdefault((a,x),[]).append((i,t))
            else:
                left[i,t]=a,x
    if d is None:
        loss=sum(cost([count[t,x] for t in range(max(map(len,packet)))],False) for x in R)
    else:
        loss=0
        # The cycle runs forward through each block of 10, subtracting d at wrap.
        for start in (R if d==0 else [0]):
            weights=[count[a,(start-q*d)%83] for q in range(1 if d==0 else 83) for a in range(10)]
            loss+=cost(weights,True)
    neighbors={}
    for node,(a,x) in left.items():
        before=(9,(x+d)%83) if a==0 and d is not None else (a-1,x)
        neighbors[node]=right.get(before,[])+right.get((a+1,x),[])
    assert matching(neighbors)==loss
    return loss


def main():
    start=time.perf_counter()
    rng=rng_for('guard')
    for rep in range(96):
        n=2+rep%8
        pairs={(i,j) for i in range(n) for j in range(n) if rng.random()<0.2}
        result=certify(n,pairs,pairs)
        optimum=max(len(s) for k in range(n+1) for s in it.combinations(range(n),k)
                    if all((i,j) not in pairs for i in s for j in s))
        assert result[1]=='exact' and len(result[0])==optimum
        weights=[rng.randrange(5) for i in range(n)]
        for ring in [False,True]:
            assert cost(weights,ring)==min(sum(x*y for x,y in zip(bits,weights))
                   for bits in it.product([0,1],repeat=n)
                   if all(bits[j] or bits[j-1] for j in range(0 if ring else 1,n)))
    results={}
    for key in KEYS:
        f,g,_=tables(key)
        pairs={(x,g[t+1][f[t][x]]) for t in range(10) for x in R}
        direct={(x,y) for t in range(10) for x in R for y in R if f[t][x]==f[t+1][y]}
        assert pairs==direct
        res=certify(83,pairs,direct)
        assert all({a[x] for x in res[0]}.isdisjoint(b[y] for y in res[0])
                   for a,b in zip(f,f[1:]))
        print(key,len(res[0]),res[1:],flush=True)
        results[key]=res
    for d in R:
        even=list(range(27))
        odd=sorted(set(R)-set(even)-{(x+d)%83 for x in even})[:27]
        assert len(odd)==27
        fake=[[(rng.choice(odd if t%2 else even)+t//10*d)%83 for t in range(n-1)]
              for n in LENGTHS]
        assert calculate(fake,d)==calculate(fake,None)==0
    packet,_,_=eyes()
    paths={}
    for n in [2,3,9]:
        vals={','.join(NAMES[i] for i in group):calculate([packet[i] for i in group],None)
              for group in it.combinations(range(9),n)}
        paths.update(vals)
        print(n,min(vals.values()),max(vals.values()),list(vals.values()).count(0))
    drift=[calculate(packet,d) for d in R]
    print(drift[0],min(drift),max(drift))
    elapsed=time.perf_counter()-start
    print(elapsed)
    (OUT/'guard.json').write_text(json.dumps(dict(bounds=results,paths=paths,drift=drift,seconds=elapsed))+'\n')

if __name__=='__main__':
    main()
