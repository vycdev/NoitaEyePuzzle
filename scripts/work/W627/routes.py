"""Count all queue-index sequences with identical affine inverse on every wire."""
import itertools, time, json
from alias import coefficients
from trial import MENU, SEEDS, OUT, route
LIMIT=2000000

def split(key):
    # The last earlier nonzero coefficient is the direct parent.
    chains=[]
    parents=[]
    tags=[]
    law=None
    for t,row in enumerate(coefficients(key,135)):
        older=[u for u in range(t) if row[u+1]]
        if older:
            u=max(older)
            assert row[u+1]==82
            k=parents[u]
            assert chains[k][-1]==u
            if len(chains[k])>1:
                has_ancestor=len(older)>1
                kind='P' if has_ancestor else 'C'
                assert law is None or law==kind
                law=kind
            chains[k].append(t)
        else:
            k=len(chains)
            chains.append([t])
            tags.append(-row[0]%83)
        parents.append(k)
    assert law==key[-1]
    return chains,tags

def symbolic(r,words):
    # Each entry is either an unused seed or a uniquely tagged prior time.
    queues=[list(w) for w in words]
    out=[]
    for t,j in enumerate(r):
        out.append(queues[j].pop(0))
        queues[j].append(-t-1)
    return out

def first(chains,tags,words):
    # Each lane consists of roots in increasing order. Their occurrence
    # lists must alternate pairwise, the earlier root going first.
    n=len(chains)
    def before(a,b):
        return len(b)<=len(a)<=len(b)+1 and all(x<y for x,y in zip(a,b)) and all(x<y for x,y in zip(b,a[1:]))
    later=[sum(1<<j for j in range(i+1,n) if before(a,chains[j])) for i,a in enumerate(chains)]
    cap=(1<<n)-1
    pools=[]
    for seed in words:
        candidates=[]
        def build(mask,available,k,single):
            if k==len(seed) or single:
                candidates.append(mask)
                assert len(candidates)<LIMIT
            if k==len(seed):return
            while available:
                lo=available&-available
                j=lo.bit_length()-1
                if tags[j]==seed[k]:
                    build(mask|lo,available&later[j],k+1,single and len(chains[j])==1)
                available^=lo
        build(0,cap,0,True)
        pools.append(candidates)
    order=sorted(range(len(words)),key=lambda j:len(pools[j]))
    size=sum(map(len,chains))
    seq=[-1]*size
    pairs=set()
    def cover(mask,k):
        if k==len(words):
            if mask==cap:pairs.add(bytes(seq))
            return
        j=order[k]
        for x in pools[j]:
            if x&mask:continue
            bits=x
            while bits:
                lo=bits&-bits
                for t in chains[lo.bit_length()-1]:seq[t]=j
                bits^=lo
            cover(mask|x,k+1)
    cover(0,0)
    return pairs,list(map(len,pools))

def second(want,words):
    # Build the queue histories in real clock order. For an unseen seed
    # branch on all available heads. A numbered item has only one owner.
    depth=len(words[0])
    seq=bytearray(len(want))
    lanes=[[] for _ in words]
    solutions=set()
    # If two initial entries are assigned to a lane, every later round
    # must preserve the order of those two entries after projection.
    traces=[[i] for i in range(len(want))]
    for t in reversed(range(len(want))):
        if want[t]<0:traces[-want[t]-1]+=traces[t]
    calls=0
    def visit(t):
        nonlocal calls
        calls+=1
        if t==len(seq):
            solutions.add(bytes(seq))
            return
        x=want[t]
        for j in (range(len(words)) if x>=0 else [seq[-x-1]]):
            q=lanes[j]
            n=len(q)
            if n<depth:
                if x!=words[j][n]:continue
                ids=q+[t]
                flat=sorted((v,k) for k,i in enumerate(ids) for v in traces[i])
                if any(k!=i%len(ids) for i,(_,k) in enumerate(flat)):continue
            elif x!=-1-q[n-depth]:continue
            q.append(t)
            seq[t]=j
            visit(t+1)
            q.pop()
    visit(0)
    return solutions,calls

def periods(seq):
    return [p for p in range(1,17) if seq[:-p]==seq[p:]]

def tiny():
    words=[[2,3],[2,4],[2,5]]
    groups={}
    for seq in itertools.product(range(3),repeat=7):
        groups.setdefault(tuple(symbolic(seq,words)),set()).add(bytes(seq))
    assert max(map(len,groups.values()))>1
    for want,seqs in groups.items():
        chains=[];tags=[];ids=[]
        for t,x in enumerate(want):
            if x>=0:
                tags.append(x);idx=len(chains);chains.append([])
            else:idx=ids[-x-1]
            chains[idx].append(t);ids.append(idx)
        assert first(chains,tags,words)[0]==seqs==second(want,words)[0]
    return len(groups)

def run():
    start=time.perf_counter()
    data={}
    print('tiny',tiny(),flush=True)
    for i,key in enumerate(MENU):
        seq=bytes(itertools.islice(itertools.cycle(route(key)),135))
        chains,tags=split(key)
        for s in (1,-1):
            words=[[ord(c)%83 for c in w[::s]] for w in SEEDS]
            want=symbolic(seq,[[ord(c)%83 for c in w[::key[3]]] for w in SEEDS])
            solutions,pools=first(chains,tags,words)
            others,nodes=second(want,words)
            assert solutions==others and (seq in solutions)==(s==key[3])
            assert all(symbolic(r,words)==want for r in solutions)
            per=[periods(r) for r in sorted(solutions) if periods(r)]
            data[f'{i}/{s}']=dict(roots=len(chains),pools=pools,count=len(solutions),periods=per,nodes=nodes)
            if i%2==0 and solutions:print(i,s,pools,len(solutions),len(per),nodes,flush=True)
        assert time.perf_counter()-start<600
    data['seconds']=time.perf_counter()-start
    print(data['seconds'])
    (OUT/'routes.json').write_text(json.dumps(data)+'\n')
if __name__=='__main__':run()
