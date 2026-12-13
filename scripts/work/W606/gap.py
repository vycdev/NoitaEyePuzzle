"""Reversible reassignment of pooled gaps. No external dependencies."""
from main import *
from itertools import permutations
from functools import lru_cache

@lru_cache(maxsize=32768)
def bits(mask):
    return tuple(i for i,c in enumerate(bin(mask)[:1:-1]) if c=='1')

def profile(m):
    pos=defaultdict(list)
    for i,v in enumerate(m):
        pos[v].append(i)
    return {v:tuple(b-a for a,b in zip(L,L[1:])) for v,L in pos.items()}

class Board:
    def __init__(self,m,left,right):
        self.m=m
        self.n=len(m)
        self.left,self.right=left,right
        self.signs=[v for v,k in Counter(m).items() if k>=2]
        self.singles=[v for v in m if v not in self.signs and v not in (left,right)]
        self.pins={i:v for i,v in enumerate(m) if v in (left,right) and v not in self.signs}
        self.base=sum(1<<i for i in self.pins)
        self.full=(1<<len(m))-1
        self.gaps=profile(m)
        self.start=tuple((self.gaps[v],sum(1<<i for i,a in enumerate(m) if a==v)) for v in self.signs)
        assert len(self.signs)>=2

    def options(self,free,j,gaps):
        if self.signs[j]==self.left: free&=~1
        if self.signs[j]==self.right: free&=~(1<<(self.n-1))
        choices=free
        off=0
        tile=1
        for d in gaps:
            off+=d
            choices&=free>>off
            tile|=1<<off
        return bits(choices),tile

    def walk(self,state,r,rounds):
        cur=list(state)
        free=self.full^(self.base+sum(t for g,t in state))
        changed=0
        n=len(cur)
        for _ in range(rounds*n):
            i=r.randrange(n)
            j=(i+1+r.randrange(n-1))%n
            a,u=cur[i]
            b,v=cur[j]
            free0=free|u|v
            bag=list(a+b)
            r.shuffle(bag)
            c,d=tuple(bag[:len(a)]),tuple(bag[len(a):])
            P,t=self.options(free0,i,c)
            if not P: continue
            U=t<<r.choice(P)
            Q,t=self.options(free0^U,j,d)
            if not Q: continue
            V=t<<r.choice(Q)
            f=len(P)*len(Q)
            g=len(self.options(free0,i,a)[0])*len(self.options(free0^u,j,b)[0])
            assert g
            if r.randrange(g)<f:
                changed+=int(U!=u or V!=v)
                cur[i]=(c,U)
                cur[j]=(d,V)
                free=free0^U^V
        return tuple(cur),changed

    def materialize(self,state):
        m=[None]*self.n
        for i,v in self.pins.items(): m[i]=v
        for v,(g,t) in zip(self.signs,state):
            for i in bits(t):
                assert m[i] is None
                m[i]=v
        tail=iter(self.singles)
        m=[v if v is not None else next(tail) for v in m]
        assert Counter(m)==Counter(self.m) and legal([self.left]+m+[self.right])
        assert Counter(d for g in profile(m).values() for d in g)==Counter(d for g in self.gaps.values() for d in g)
        return m

def tiny():
    # Two repeated signs, three gaps, one exchangeable singleton.
    B=Board(list('abacba'),'b','z')
    def proposals(state):
        q=Counter()
        for i,j in [(0,1),(1,0)]:
            k=len(state[i][0])
            for seq in permutations(state[i][0]+state[j][0]):
                a,b=seq[:k],seq[k:]
                P,u=B.options(B.full,i,a)
                for s in P:
                    Q,v=B.options(B.full^(u<<s),j,b)
                    for t in Q:
                        new=[None,None]
                        new[i]=(a,u<<s)
                        new[j]=(b,v<<t)
                        oldprod=len(B.options(B.full,i,state[i][0])[0])*len(B.options(B.full^state[i][1],j,state[j][0])[0])
                        q[tuple(new)]+=Fraction(1,12*max(oldprod,len(P)*len(Q)))
        assert sum(q.values())<=1
        q[state]+=1-sum(q.values())
        return q
    states=set()
    for w in set(permutations(B.m)):
        if not legal(['b']+list(w)): continue
        if sorted(d for g in profile(w).values() for d in g)!=[2,3,3]: continue
        states.add(tuple((profile(w)[v],sum(1<<i for i,a in enumerate(w) if a==v)) for v in B.signs))
    assert B.start in states and len(states)>1
    matrix={s:proposals(s) for s in states}
    for s,row in matrix.items():
        assert set(row)<=states
        for t in states: assert row[t]==matrix[t][s]
    return len(states)

def run(x,runs,rounds):
    boards={(p,a,b):Board(x[p][a:b],x[p][a-1],next(iter(x[p][b:b+1]),None))
            for p,a,b in runs if max(Counter(x[p][a:b]).values())>=3}
    arm=f'gap{rounds}'
    r=rng(arm,0)
    anc={k:B.walk(B.start,r,rounds)[0] for k,B in boards.items()}
    hist=Counter()
    changed=Counter()
    diff=Counter()
    hits=Counter()
    for i in range(1,1000):
        r=rng(arm,i)
        y=[m[:] for m in x]
        for k,B in boards.items():
            p,a,b=k
            state,changes=B.walk(anc[k],r,rounds)
            y[p][a:b]=B.materialize(state)
            diff[k]+=sum(u!=v for (g,t),(h,w) in zip(B.start,state) for u,v in zip(g,h))
            changed[k]+=changes
            hits[k]+=len(events(y,[k]))
        hist[count(y,runs)]+=1
    stats={names[p]+'.'+str(a):dict(change=changed[k]/(999*rounds*len(B.signs)),
             gap_diff=diff[k]/(999*sum(map(len,B.gaps.values()))),hits=hits[k])
           for k,B in boards.items() for p,a,b in [k]}
    return dict(hist=dict(sorted(hist.items())),tail=(1000-hist[0])/1000,stats=stats)

if __name__=='__main__':
    start=time.perf_counter()
    x,runs=load()
    result=dict(tiny=tiny())
    for rounds in (5,50):
        result[rounds]=run(x,runs,rounds)
        print(rounds,result[rounds],flush=True)
    result['seconds']=time.perf_counter()-start
    (OUT/'gap.json').write_text(json.dumps(result,indent=1)+'\n')
