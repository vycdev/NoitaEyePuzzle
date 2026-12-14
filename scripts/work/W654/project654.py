"""Cross-move filter using only old reader names on unaffected panels."""
from collections import defaultdict, Counter
from itertools import combinations
from common654 import data, cpu, allmoves, solve, save
from forward654 import advance, fixed
from continuations import canonical
from large import oldrows

def old_forward(p,m):
    short=[r[:30] for r in p['crib']]
    old=set(sum(short,[]))
    result=set()
    for sites,orig in fixed(short,p['glyphs'],m,27):
        deck=[x+83 for x in range(83)]
        for g,x in orig.items(): deck[x]=g
        raw=[]
        for row in p['crib']:
            board=deck
            for j,t in enumerate(row):
                if j>=30 and t in old: raw.append(board[sites[t]])
                board=advance(board,m,t==26)
        result.add(canonical(raw))
    return result

def project(p,moves):
    old={x for r in p['crib'] for x in r[:30]}
    panels=[i for i,r in enumerate(p['crib']) for x in r[30:] if x in old]
    buckets=defaultdict(set)
    direct=[]
    runs=[]
    for j,m in enumerate(moves,1):
        a,t=solve.timed(old_forward,p,m,limit=30)
        b,u=solve.timed(oldrows,p,m,limit=30)
        assert a==b and a
        for w in a:
            for i in range(9): buckets[i,canonical([v for v,y in zip(w,panels,strict=True) if y!=i])].add(j)
        for w in b:
            named=bytes(min(x,83) for x in w)
            repeats=frozenset((z,q) for z,v in enumerate(w) for q in range(z) if v>=83 and v==w[q])
            direct.append((j,named,repeats))
        runs.append([len(a),t,u])
    pairs={(i,a,b) for (i,sig),group in buckets.items() for a,b in combinations(sorted(group),2)}
    check=set()
    for (a,x,rx),(b,y,ry) in combinations(direct,2):
        if a==b: continue
        conflict={panels[z] for z in range(len(x)) if x[z]!=y[z]}
        if len(conflict)>1: continue
        possible=conflict or set(range(9))
        for z,q in rx^ry: possible.intersection_update((panels[z],panels[q]))
        for i in possible: check.add((i,a,b))
    assert check==pairs
    return dict(pairs=sorted(pairs),runs=runs)

def run():
    start=cpu()
    rows={}
    for i,(p,r) in enumerate(data(),1):
        moves,_=allmoves(i,r)
        if len(moves)<2: continue
        row=rows[i]=project(p,moves)
        print(i,Counter(x[0] for x in row['pairs']),cpu()-start,flush=True)
        save('project.json',dict(cpu=cpu()-start,rows=rows))
if __name__=='__main__': run()
