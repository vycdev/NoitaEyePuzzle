"""Reversible conditional gap translation, with exchangeable branches."""
from main import *

def profile(s):
    d=defaultdict(list)
    for i,a in enumerate(s):
        d[a].append(i)
    return {a:tuple(v-u for u,v in zip(P,P[1:])) for a,P in d.items()}

class Board:
    def __init__(self,s,fixed):
        self.s=tuple(s)
        self.gaps=profile(s)
        self.frozen={i:a for i,a in enumerate(s) if a in fixed}
        self.singles=[v for v,g in self.gaps.items() if not g and v not in fixed]
        self.keys=[v for v,g in self.gaps.items() if g and v not in fixed]
        self.mask=sum(1<<i for i in self.frozen)
        self.offset=[]
        self.tiles=[]
        self.starts=[]
        self.state=[]
        for a in self.keys:
            P=[i for i,t in enumerate(s) if t==a]
            offsets=[i-P[0] for i in P]
            self.offset.append(offsets)
            self.tiles.append(sum(1<<i for i in offsets))
            self.starts.append((1<<(len(s)-offsets[-1]))-1)
            self.state.append(P[0])
        self.state=tuple(self.state)
        self.m=len(self.keys)

    def options(self,occ,j):
        mask=self.starts[j]
        for k in self.offset[j]:
            mask&=~(occ>>k)
        return mask

    def occupied(self,state):
        occ=self.mask
        for t,start in zip(self.tiles,state):
            assert not occ & (t<<start)
            occ|=t<<start
        return occ

    def walk(self,state,k,r):
        occ=self.occupied(state)
        cur=list(state)
        changes=0
        for _ in range(k*self.m):
            j=r.randrange(self.m)
            t=self.tiles[j]
            occ^=t<<cur[j]
            choices=self.options(occ,j)
            assert choices&(1<<cur[j])
            # Python 3.9 has no int.bit_count.
            for _ in range(r.randrange(bin(choices).count('1'))):
                choices&=choices-1
            q=(choices&-choices).bit_length()-1
            changes+=int(q!=cur[j])
            cur[j]=q
            occ|=t<<q
        return tuple(cur),changes

    def unpack(self,state,r):
        s=[None]*len(self.s)
        for i,a in self.frozen.items(): s[i]=a
        for i,(a,off) in enumerate(zip(self.keys,self.offset)):
            for k in off:
                assert s[state[i]+k] is None
                s[state[i]+k]=a
        singles=self.singles[:]
        r.shuffle(singles)
        for i,v in enumerate(s):
            if v is None: s[i]=singles.pop()
        assert profile(s)==self.gaps and not singles
        assert all(a!=b for a,b in zip(s,s[1:]))
        return tuple(s)

def check():
    out=[]
    for s,f in [('abcadbec',set()),('abacdabef',set('c')),('abcbdaef',set())]:
        b=Board(s,f)
        from itertools import permutations
        states={tuple(z.index(a) for a in b.keys) for z in permutations(s)
                if profile(z)==b.gaps and all(z[i]==a for i,a in b.frozen.items())}
        entries=Counter()
        for u in states:
            for j in range(b.m):
                allowed=[v for v in states if all(v[i]==u[i] for i in range(b.m) if i!=j)]
                assert sum(1<<v[j] for v in allowed)==b.options(b.occupied(u)^(b.tiles[j]<<u[j]),j)
                for v in allowed: entries[u,v]+=Fraction(1,b.m*len(allowed))
        assert all(entries[u,v]==entries[v,u] for u,v in entries)
        assert sum(entries.values())==len(states)
        out.append([len(states),len(entries)])
    return out

def draw(x,runs,k):
    boards=[Board(x[p][a:b],{x[p][a-1]}|set(x[p][b:b+1])) for p,a,b in runs]
    seed=rng('gaps'+str(k),'root')
    root=[b.walk(b.state,k,seed)[0] for b in boards]
    local=[set() for _ in runs]
    tot=set()
    vals=[]
    moves=sum(b.m for b in boards)
    changes=0
    dist=[]
    hist=Counter()
    for j in range(999):
        r=rng('gaps'+str(k),j)
        paths=[]
        n=c=0
        diff=0
        for (p,a,e),b,start,uniq in zip(runs,boards,root,local):
            u,d=b.walk(start,k,r)
            s=b.unpack(u,r)
            assert s[0]!=x[p][a-1] and s[-1] not in x[p][e:e+1]
            changes+=d
            diff+=sum(t!=v for t,v in zip(b.state,u))
            uniq.add(u)
            paths.append(u)
            i,l=quad(s)
            assert (i,l)==sweep(s)
            n+=i
            c+=l
        tot.add(tuple(paths))
        dist.append(diff)
        vals.append(score(n,c))
        hist[n,c]+=1
    t=score(*map(sum,zip(*(quad(b.s) for b in boards))))
    return dict(infer(t,vals),eligible=moves,changed_rate=changes/(999*k*moves),
                distinct=len(tot),local=list(map(len,local)),mean_displaced=statistics.fmean(dist),
                min_displaced=min(dist),max_displaced=max(dist),bins=len(hist))

if __name__=='__main__':
    start=time.monotonic()
    res={'tiny':check()}
    x,_,runs=load()
    for k in (40,4):
        res[str(k)]=draw(x,runs,k)
    res.update(seconds=time.monotonic()-start)
    print(res)
    (OUT/'gaps.json').write_text(json.dumps(res,indent=1)+'\n')
