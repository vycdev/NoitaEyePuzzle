"""Structural upper bounds on an arbitrary subset of shared reserve names."""
from screen import *
from support import feasible,closure

CAP=5000000

def bits(mask):
    while mask:
        b=mask&-mask
        yield b.bit_length()-1
        mask-=b

def build(seq):
    edges=[0]*83
    for row in seq:
        after=0
        for v in reversed(row):
            edges[v]|=after
            after|=1<<v
    return edges

def cycle(edges,mask):
    # First a two-cycle, otherwise a DFS back-edge.
    for u in bits(mask):
        for v in bits(edges[u]&mask):
            if edges[v]>>u&1: return (1<<u)|(1<<v)
    active=0
    done=0
    order=[]
    def visit(u):
        nonlocal active,done
        if active>>u&1: return sum(1<<j for j in order[order.index(u):])
        if done>>u&1: return 0
        active|=1<<u
        order.append(u)
        for v in bits(edges[u]&mask):
            result=visit(v)
            if result: return result
        order.pop()
        active^=1<<u
        done|=1<<u
        return 0
    for i in bits(mask):
        result=visit(i)
        if result: return result
    return 0

def pop(m):
    return bin(m).count('1')

def branch(seq,names):
    edges=build(seq)
    partners=[sum(1<<v for v in bits(row) if edges[v]>>u&1) for u,row in enumerate(edges)]
    best=0
    calls=0
    def search(mask):
        nonlocal best,calls
        calls+=1
        if calls>CAP: raise OverflowError
        slack=pop(mask)-pop(best)
        if slack<=0: return
        available=mask
        cuts=[]
        while available:
            hit=cycle(edges,available)
            if not hit: break
            cuts.append(hit)
            if len(cuts)>=slack: return
            available^=hit
        if not cuts:
            best=mask
            return
        v=max(bits(mask),key=lambda j:pop(mask&partners[j]))
        if mask&partners[v]:
            search(mask^(1<<v))
            search(mask&~partners[v])
        else:
            for j in bits(cuts[0]): search(mask^(1<<j))
    search(sum(1<<v for v in names))
    assert closure([[v for v in s if best>>v&1] for s in seq])
    return pop(best),calls

def clique(seq,names):
    # New construction from pair ballots. A candidate must be a clique
    # in the no-direct-conflict graph and every prefix must admit a sort.
    adj={u:set() for u in names}
    for u,v in combinations(names,2):
        votes={s.index(u)<s.index(v) for s in seq if u in s and v in s}
        if len(votes)<2:
            adj[u].add(v)
            adj[v].add(u)
    best=calls=0
    def extend(chosen,left):
        nonlocal best,calls
        calls+=1
        if calls>CAP: raise OverflowError
        if len(chosen)+len(left)<=best: return
        if not feasible([[u for u in s if u in chosen] for s in seq]): return
        best=max(best,len(chosen))
        # Greedily color the candidates. Each color can contribute at most one.
        remain=left.copy()
        order=[]
        color=0
        while remain:
            color+=1
            same=remain.copy()
            while same:
                u=min(same)
                order.append((u,color))
                remain.remove(u)
                same.remove(u)
                same-=adj[u]
        for u,c in reversed(order):
            if len(chosen)+c<=best: break
            left.remove(u)
            extend(chosen|{u},left&adj[u])
    extend(set(),names.copy())
    return best,calls

def run():
    t=time.monotonic()
    for i in range(100):
        g=rng('subset',i)
        n=g.randint(2,8)
        seq=[g.sample(range(n),g.randint(1,n)) for _ in range(g.randint(1,7))]
        names=set(range(n))
        optimum=max(pop(m) for m in range(1<<n) if feasible([[v for v in s if m>>v&1] for s in seq]))
        assert optimum==branch(seq,names)[0]==clique(seq,names)[0]
    x,fixed=load()
    out={}
    for arm in ['repeat','free']:
        for end in ['first','last']:
            seq=[]
            for w,s in zip(x,eligible(x,fixed)):
                order=w if end=='first' else w[::-1]
                seq.append(sorted((v for v in s if arm=='free' or w.count(v)>=2),key=order.index))
            freq=Counter(v for s in seq for v in s)
            names={v for v in freq if freq[v]>=2}
            row=dict(appearing=len(freq),testable=len(names))
            for method in (branch,clique):
                try:
                    row[method.__name__]=method(seq,names)
                except OverflowError: row[method.__name__]=None
            if row['branch'] and row['clique']:
                assert row['branch'][0]==row['clique'][0]
                row['exceptions']=len(names)-row['branch'][0]
            print(arm,end,row,flush=True)
            out[arm+'-'+end]=row
    out['seconds']=time.monotonic()-t
    (OUT/'subset.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__': run()
