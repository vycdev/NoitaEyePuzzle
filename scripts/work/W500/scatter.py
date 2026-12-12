"""Pairwise compatibility of registered verse fragments."""
from time import monotonic
from itertools import combinations
import json
import screen, replay

LIMIT=2_000_000


def bits(m):
    while m:
        b=m&-m
        yield b.bit_length()-1
        m^=b


def solve(s,cuts,bodies,starts):
    domains=[]
    for i,(l,h) in enumerate(zip(cuts,cuts[1:])):
        possible={(name,p+l-prev) for name,js in starts.items() for p in js
                  for prev in cuts[:i+1] if p+h-prev<=len(bodies[name])}
        ds=[]
        for name,j in sorted(possible):
            y=bodies[name][j:j+h-l]
            if replay.edges(y)<=replay.edges(s[l:h]):
                ds.append((name,j,y))
        domains.append(ds)
    masks=[(1<<len(row))-1 for row in domains]
    # Remove all windows that have the same glyph on a different letter.
    index={}
    for i,row in enumerate(domains):
        for a,(_,_,y) in enumerate(row):
            for g,c in zip(y,s[cuts[i]:]):
                index.setdefault(g,{}).setdefault(c,[0]*len(domains))[i]|=1<<a
    compat={}
    for i,row in enumerate(domains):
        for a,(name,p,y) in enumerate(row):
            ok=masks.copy()
            for g,c in zip(y,s[cuts[i]:]):
                for d,blocked in index[g].items():
                    if c!=d:
                        ok=[x&~v for x,v in zip(ok,blocked)]
            if i and p not in starts[name]:
                ok[i-1]&=sum(1<<b for b,(m,j,z) in enumerate(domains[i-1])
                             if m==name and j+len(z)==p)
            if i+1<len(domains):
                ok[i+1]&=sum(1<<b for b,(m,j,z) in enumerate(domains[i+1])
                             if j in starts[m] or (m==name and j==p+len(y)))
            compat[i,a]=ok

    nodes=0
    def dfs(left,allowed):
        nonlocal nodes
        nodes+=1
        if nodes>LIMIT:
            raise TimeoutError
        if not left:
            return []
        i=min(left,key=lambda j:bin(allowed[j]).count('1'))
        rest=[j for j in left if j!=i]
        for a in bits(allowed[i]):
            nxt=[x&v for x,v in zip(allowed,compat[i,a])]
            if all(nxt[j] for j in rest):
                path=dfs(rest,nxt)
                if path is not None:
                    return [(i,*domains[i][a][:2])]+path
        return None
    try:
        hit=dfs(list(range(len(masks))),masks)
        return [list(map(len,domains)),nodes,sorted(hit) if hit else None]
    except TimeoutError:
        return [list(map(len,domains)),LIMIT,'cap']


def chronological(s,cuts,bodies,starts):
    # Group complete pieces, not individual lines. An allowed cut is
    # tested by concatenating its glyph list with the previous pieces.
    candidates=[]
    for i,l in enumerate(cuts[:-1]):
        group=[]
        for name,js in starts.items():
            for j in js:
                for k in range(i+1,len(cuts)):
                    y=bodies[name][j:j+cuts[k]-l]
                    if len(y)<cuts[k]-l or replay.online(s[l:cuts[k]],y,True):
                        break
                    group.append((k,name,j,y))
        candidates.append(sorted(group,reverse=True))
    nodes=0
    def rec(i,x):
        nonlocal nodes
        nodes+=1
        if nodes>LIMIT:
            raise TimeoutError
        if i==len(candidates):
            return []
        for k,name,j,y in candidates[i]:
            z=x+y
            if replay.online(s[:cuts[k]],z,True) is None:
                p=rec(k,z)
                if p is not None:
                    return [(i,k,name,j)]+p
        return None
    try:
        return [rec(0,[]),nodes]
    except TimeoutError:
        return ['cap',LIMIT]


def main():
    t=monotonic()
    report=[]
    for a in range(2):
        s,cuts=screen.project(screen.source(),a)
        y=[ord(c)+100*(i%2) for i,c in enumerate(s)]
        for broken in [False,True]:
            z=y.copy()
            if broken:
                z[cuts[-3]]=y[s.index('N')]
            b={'p':z}
            starts={'p':[0]}
            assert bool(solve(s,cuts,b,starts)[2])==bool(chronological(s,cuts,b,starts)[0])==(not broken)
        res=solve(s,cuts,*screen.eyes())
        print(a,res,monotonic()-t,flush=True)
        other=chronological(*replay.spell(replay.lines(),a),*replay.physical())
        print(other,monotonic()-t,flush=True)
        if 'cap' not in [res[2],other[0]]:
            assert bool(res[2])==bool(other[0])
        report.append([res,other])
    (screen.OUT/'scatter.json').write_text(json.dumps(report)+'\n')


if __name__=='__main__':
    main()
