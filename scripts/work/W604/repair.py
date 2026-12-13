"""Exact minimum number of ordinary readings of the four marks."""
from itertools import permutations, product, combinations
from functools import lru_cache
import random,json
from common import eyes,OUT,seed,PANELS
from parse import stack,grammar

def keep(d,k,s):
    if k not in d or (len(s),s)>(len(d[k]),d[k]): d[k]=s

def interval(tokens):
    # flags: 1 first pair, 2 second pair, 4 unlike nesting
    @lru_cache(None)
    def rec(i,end):
        if i==end: return {0:()}
        res=rec(i+1,end).copy()
        pos,x=tokens[i]
        if x%2: return res
        flag=1+x//2
        for j in range(i+1,end):
            right,y=tokens[j]
            if y!=x+1 or right==pos+1: continue
            for inside,sub in rec(i+1,j).items():
                m=inside|flag
                if m&3==3: m|=4
                for extra,tail in rec(j+1,end).items():
                    keep(res,m|extra,(pos,)+sub+(right,)+tail)
        return res
    return rec(0,len(tokens))

def brute(tokens):
    res={}
    for mask in range(1<<len(tokens)):
        w=[-1]*(tokens[-1][0]+1 if tokens else 0)
        kept=[]
        for i,(pos,x) in enumerate(tokens):
            if mask>>i&1: w[pos]=x;kept.append(pos)
        state=stack(w,(0,1),(2,3))
        if state: keep(res,(0 in w)+2*(2 in w)+4*(state==2),tuple(kept))
    return res

def packet(rows,marks,fn=interval,support=3):
    mapping={x:i for i,x in enumerate(marks)}
    dp={(0,0,False):(0,())}
    for r in rows:
        toks=[(i,mapping[x]) for i,x in enumerate(r) if x in mapping]
        options=fn(toks)
        nxt={}
        for (u,v,n),(cost,hidden) in dp.items():
            for flag,seen in options.items():
                if not flag: continue
                new=(min(support,u+(flag&1)),min(support,v+bool(flag&2)),n or bool(flag&4))
                skip=tuple(i for i,_ in toks if i not in seen)
                nxt[new]=min(nxt.get(new,(99999,())),(cost+len(skip),hidden+(skip,)))
        dp=nxt
        if not dp: return None
    return dp.get((support,support,True))

def candidates(rows,letters,support):
    # Single type optimum independently per panel. Removing the other
    # type preserves positions, so no valid joint parse can improve it.
    pairs=[]
    for a,b in permutations(letters,2):
        cost=mask=0
        for j,r in enumerate(rows):
            t=[(i,int(x==b)) for i,x in enumerate(r) if x in (a,b)]
            k=len(interval(t).get(1,()))
            if k: mask|=1<<j
            cost+=len(t)-k
        if bin(mask).count('1')>=support: pairs.append((cost,mask,(a,b)))
    return sorted(pairs)

def solve(rows,letters,support):
    pairs=candidates(rows,letters,support)
    best=99999
    hits={}
    checked=0
    for i,(cost,mask,p) in enumerate(pairs):
        if cost*2>best: break
        for other,m,q in pairs[i+1:]:
            if cost+other>best: break
            if (mask|m)+1 != 1<<len(rows) or not mask&m or set(p)&set(q): continue
            a,b=sorted((p,q))
            result=packet(rows,a+b,support=support)
            checked+=1
            if not result: continue
            loss,skips=result
            assert loss>=cost+other
            if loss<best: best,hits=loss,{}
            if loss==best: hits[a+b]=skips
    return best,hits,checked,len(pairs)

def tiny():
    for n in range(8):
        for r in product(range(5),repeat=n):
            t=[(i,x) for i,x in enumerate(r) if x!=4]
            assert interval(t)==brute(t)
    rng=random.Random(seed('repair',0))
    positive=0
    for i in range(80):
        rows=[[rng.randrange(5) for j in range(7)] for k in range(3)]
        if i%2: rows[0]=[0,2,4,3,1,1,2]
        best,hits,_,_=solve(rows,range(5),1)
        full={}
        for a,b,c,d in permutations(range(5),4):
            if a<c:
                h=packet(rows,(a,b,c,d),brute,1)
                if h: full[a,b,c,d]=h[0]
        if full: positive+=1
        assert best==min(full.values(),default=99999)
        assert sorted(hits)==sorted(k for k in full if full[k]==best)
    return positive

if __name__=='__main__':
    positives=tiny()
    rows,_=eyes()
    best,hits,checks,pairs=solve(rows,range(83),3)
    print(positives,best,len(hits),checks,pairs)
    witnesses=[]
    for marks,skips in sorted(hits.items()):
        p,q=marks[:2],marks[2:]
        use=[0,0]
        depths=[]
        for r,drop in zip(rows,skips):
            revised=[-1 if i in drop else x for i,x in enumerate(r)]
            state=grammar(revised,p,q)
            assert state and state==stack(revised,p,q)
            depths.append(state)
            u,v=p[0] in revised,q[0] in revised
            assert u or v
            use[0]+=u
            use[1]+=v
        assert min(use)>=3 and 2 in depths and sum(map(len,skips))==best
        witnesses.append(dict(marks=marks,hidden=dict(zip(PANELS,skips)),use=use,
                              frequency=sum(x in marks for r in rows for x in r)))
    print(witnesses[:1])
    (OUT/'repair.json').write_text(json.dumps(dict(tiny_possible=positives,best=best,
        checked=checks,pairs=pairs,witnesses=witnesses))+'\n')
