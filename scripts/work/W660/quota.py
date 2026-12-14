"""Minimum erasures leaving a quota of aligned cells. No key is returned.
Upper bound by independent one-class maxima with a capped link budget.
If the maximizing subset collides, every feasible subset excludes at least
one of the two conflicting atoms. Branch on those exclusions only.
"""
from source import *
from anchor import common
from itertools import combinations
from functools import lru_cache

def groups(t,w,eq):
    joint=Counter(zip(t,w))
    bonus=Counter((t[i],w[i]) for i,j in eq if t[i]==t[j] and w[i]==w[j])
    # Anonymous atom = all sites of one local product class.
    options=defaultdict(list)
    for num,((u,v),freq) in enumerate(joint.items()):
        options[u].append((num,v,freq,bonus[u,v]))
    return list(options.values())

def relaxed(rows,q,ban=0):
    dp={0:(0,())}
    for row in rows:
        nxt=dict(dp)
        for num,v,n,b in row:
            if ban>>num&1:continue
            for k,(score,path) in dp.items():
                h=min(q,k+b)
                if h not in nxt or nxt[h][0]<score+n:
                    nxt[h]=(score+n,path+((num,v),))
        dp=nxt
    return dp.get(q,(-1,()))

def decision(rows,q,need):
    @lru_cache(None)
    def visit(ban):
        score,path=relaxed(rows,q,ban)
        if score<need:return False
        used={}
        for i,v in path:
            if v in used:return visit(ban|(1<<i)) or visit(ban|(1<<used[v]))
            used[v]=i
        return True
    return visit(0)

def tests():
    for k in range(1,151):
        r=rng('quota',k)
        t=r.choices('ABC',k=5)*2
        w=r.choices(range(4),k=10)
        e=[(i,i+5) for i in range(5)]
        q=r.randrange(3)
        best=-1
        for n in range(10,-1,-1):
            if any(sum(i in u and j in u for i,j in e)>=q and code([w[i] for i in u])==code([t[i] for i in u]) for u in combinations(range(10),n)):
                best=n;break
        rows=groups(t,w,e)
        if best>=0:assert decision(rows,q,best)
        assert not decision(rows,q,best+1)

def run():
    t0=time.perf_counter()
    tests()
    arms,lines,_,_=roster()
    seq={i:''.join(v) for i,v in encode(lines).items()}
    X=physical()[0]
    table=json.loads((OUT/'links.json').read_text())
    erasure=json.loads((OUT/'erasure.json').read_text())
    def frame(i,j,p,s,q,t):
        a,b=seq[i],seq[j]
        w=X[p][s:s+len(a)]+X[q][t:t+len(b)]
        e=[(m,r+len(a)) for m,r in common(lines[i][0],lines[j][0])]
        return len(w),groups(a+b,w,e)
    out={}
    for arm in arms:
        lower=Counter();base=[]
        for i,j,p,s,q,t,n in erasure[arm]['firstPerPair']:
            l,rows=frame(i,j,p,s,q,t)
            assert l==n
            base.append(decision(rows,0,l-35))
        records=[]
        for i,j,p,s,q,t,h in table[arm]['qual']:
            l,rows=frame(i,j,p,s,q,t)
            best,_=relaxed(rows,12)
            assert best>=24
            lower[l-best]+=1
            records.append((l-best,i,j,p,s,q,t,l))
        print(arm,'floor',base,'quota lower bounds',lower,flush=True)
        for cost in range(min(lower),max(r[-1] for r in records)+1):
            wins=[]
            for lb,i,j,p,s,q,t,l in sorted(records):
                if lb>cost:break
                _,rows=frame(i,j,p,s,q,t)
                if decision(rows,12,l-cost):
                    wins.append([i,j,p,s,q,t,l])
            if wins:break
        assert wins
        print(arm,cost,len(wins),wins[:3],flush=True)
        out[arm]=dict(floor=base,lower=lower,minimum=cost,winners=wins)
    out['seconds']=time.perf_counter()-t0
    save('quota',out)
if __name__=='__main__':run()
