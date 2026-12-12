"""Minimum omissions by graph recursion and type-group dynamic programming."""
from collections import Counter,defaultdict
from itertools import product,combinations
import time,json
import screen,replay

def card(mask):
    return bin(mask).count('1')

def graph(t,w):
    p,q=defaultdict(int),defaultdict(int)
    for i,(a,b) in enumerate(zip(t,w)):
        p[a]|=1<<i
        q[b]|=1<<i
    return [p[a]^q[b] for a,b in zip(t,w)]

def cover(adj,lock=0):
    # Cover all edges incident on protected vertices from their other end.
    forced=0
    for i in range(lock):
        forced|=adj[i]
    if forced & ((1<<lock)-1):
        return None
    memo={0:0}
    def solve(mask):
        if mask in memo:
            return memo[mask]
        # split disconnected components before branching
        seed=mask&-mask
        comp=seed
        todo=seed
        while todo:
            bit=todo&-todo
            new=adj[bit.bit_length()-1]&mask&~comp
            comp|=new
            todo=(todo^bit)|new
        if comp!=mask:
            cost=solve(comp)+solve(mask^comp)
        elif comp==seed:
            cost=0
        else:
            neighbors=adj[seed.bit_length()-1]&mask
            # Keep the first cell or discard it.
            cost=card(neighbors)+solve(mask^seed^neighbors)
            if neighbors&(neighbors-1):
                cost=min(cost,1+solve(mask^seed))
        memo[mask]=cost
        return cost
    return card(forced)+solve(((1<<len(adj))-1)^forced)

def grouped(t,w,lock=0):
    # Partition each type into compatible sets. Only signs shared by
    # multiple types have to be remembered for the remaining groups.
    groups=defaultdict(Counter)
    signs=defaultdict(Counter)
    for c,v in zip(t,w):
        groups[c][v]+=1
        signs[v][c]+=1
    split=len(t)-sum(max(d.values()) for d in groups.values())
    merge=len(t)-sum(max(d.values()) for d in signs.values())
    used=0
    keep=0
    for c,v in zip(t[:lock],w[:lock]):
        assert c in groups and not (used>>v)&1
        used|=1<<v
        keep+=groups.pop(c)[v]
    dp={used:keep}
    for group in groups.values():
        private=max((n for v,n in group.items() if len(signs[v])==1),default=0)
        options=[(1<<v,n) for v,n in group.items() if len(signs[v])>1 and n>private]
        new={mask:s+private for mask,s in dp.items()}
        for bit,n in options:
            for mask,s in dp.items():
                if mask&bit==0:
                    new[mask|bit]=max(new.get(mask|bit,0),s+n)
        dp=new
    return len(t)-max(dp.values()),split,merge

def verify(t,w,protected=False):
    adj=graph(t,w)
    result=grouped(t,w)
    assert cover(adj)==result[0]
    if protected:
        value=cover(adj,8)
        assert value==grouped(t,w,8)[0]
        return result+(value,)
    return result

def tiny():
    count=0
    for t in product(range(2),repeat=5):
        for w in product(range(3),repeat=5):
            best=[5]*3
            for mask in range(32):
                ix=[i for i in range(5) if mask>>i&1]
                err={(t[i]==t[j],w[i]==w[j]) for i,j in combinations(ix,2)}
                split=(True,False) in err
                merge=(False,True) in err
                for z,invalid in enumerate((split or merge,split,merge)):
                    if not invalid:
                        best[z]=min(best[z],5-len(ix))
            assert list(verify(t,w))==best
            count+=1
    for t in replay.phrases(screen.MID):
        w=replay.sig(t)
        assert verify(t,w,True)==(0,0,0,0)
        w[-1]=82
        assert verify(t,w,True)==(1,1,0,1)
    return count

def main():
    start=time.monotonic()
    report={'tiny':tiny()}
    b,s=screen.load()
    for mode,t in zip(screen.MODES,replay.phrases(screen.MID)):
        rows=report[mode]={'fixed':[]}
        for scope in ['joint','clause']:
            hist=[Counter(),Counter(),Counter()]
            for k,v in b.items():
                for j in range(1,len(v)-19):
                    clause=v[j:j+20]
                    for i in (range(1,j-7) if scope=='joint' else [None]):
                        if i is None:
                            r=verify(t[8:],clause)
                        else:
                            fixed=i==1 and j in [9,s[k]]
                            r=verify(t,v[i:i+8]+clause,fixed)
                            if fixed:
                                rows['fixed'].append([k,j,*r])
                        for h,n in zip(hist,r):
                            h[n]+=1
            rows[scope]=hist
            print(mode,scope,hist,flush=True)
        assert len(rows['fixed'])==18
    report['seconds']=time.monotonic()-start
    print(report['seconds'])
    (screen.OUT/'damage.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    main()
