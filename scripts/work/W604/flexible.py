"""Types may allow orientation changes or both orientation and type changes."""
from itertools import combinations,product
from functools import lru_cache
import json
from common import eyes,OUT

def masks(tokens):
    # each token is (position, allowed type mask)
    @lru_cache(None)
    def rec(i,end):
        if i==end: return {0}
        out=set()
        x,u=tokens[i]
        for j in range(i+1,end,2):
            y,v=tokens[j]
            if y==x+1:continue
            for t in (1,2):
                if not t&u&v:continue
                for inside in rec(i+1,j):
                    z=inside|t
                    if z&3==3:z|=4
                    for tail in rec(j+1,end):
                        out.add(z|tail)
        return out
    return rec(0,len(tokens)) if len(tokens)%2==0 else set()

def dfs(tokens):
    out=set()
    def f(i,stack,flags):
        if len(stack)>len(tokens)-i:return
        if i==len(tokens):
            out.add(flags)
            return
        x,u=tokens[i]
        if stack and stack[-1][1]+1<x and stack[-1][0]&u:
            f(i+1,stack[:-1],flags)
        for t in (1,2):
            if t&u:
                f(i+1,stack+[(t,x)],flags|t|(4 if stack and stack[-1][0]!=t else 0))
    f(0,[],0)
    return out

def valid(packet):
    states={(0,0,False)}
    for t in packet:
        m=masks(t)
        assert dfs(t)==m
        states={(min(3,i+(x&1)),min(3,j+bool(x&2)),n or bool(x&4))
                for i,j,n in states for x in m if x}
        if not states:return False
    return (3,3,True) in states

def run():
    for k in range(8):
        for r in product(range(4),repeat=k):
            tokens=[(i,x) for i,x in enumerate(r) if x]
            assert masks(tokens)==dfs(tokens)
    rows,_=eyes()
    parity=[sum((r.count(x)%2)<<j for j,r in enumerate(rows)) for x in range(83)]
    even=[(x,) for x in range(83) if not parity[x]]
    even.extend((x,y) for x,y in combinations(range(83),2) if parity[x]==parity[y])
    def packet(roles):
        return [[(i,roles[x]) for i,x in enumerate(r) if x in roles] for r in rows]
    fixed=[]
    for a,b in combinations(even,2):
        if set(a)&set(b): continue
        if valid(packet({**dict.fromkeys(a,1),**dict.fromkeys(b,2)})):fixed.append((a,b))
    n=covered=0
    hits=[]
    for a,b,c,d in combinations(range(83),4):
        if parity[a]^parity[b]^parity[c]^parity[d]:continue
        n+=1
        ranks=(a,b,c,d)
        p=packet(dict.fromkeys(ranks,3))
        if min(map(len,p))<2 or sum(map(len,p))<20:continue
        covered+=1
        if valid(p):hits.append(ranks)
    print(even,fixed,n,covered,len(hits))
    (OUT/'flexible.json').write_text(json.dumps(dict(even=even,fixed=fixed,quartets=n,covered=covered,hits=hits))+'\n')
if __name__=='__main__':run()
