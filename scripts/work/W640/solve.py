"""One changed read. SAT selectors versus deletion and reverse reconstruction."""
import signal
from time import process_time as cpu
from collections import defaultdict
from pysat.solvers import Solver
from pysat.card import CardEnc
from pysat.formula import IDPool
from transport import trace
from link import paths

def menu(p,k,h):
    names=sorted(set(sum(p['crib'],[]))-{k-1})
    return {(i,j):[t for t in names if t!=old]
            for i,r in enumerate(p['crib']) for j,old in enumerate(r)
            if j>=h and old!=k-1}

def change(p,e):
    if e is None: return p
    a,b,t=e
    text=[r[:] for r in p['crib']]
    text[a][b]=t
    return dict(crib=text,glyphs=p['glyphs'])

def complete(n,k,m,sites,orig):
    used=set(sites.values())
    for t in range(k):
        if t in sites: continue
        for s in range(1,n):
            if m[s]!=n-1 and all((s+d)%n not in used for d in (-1,0,1)):
                sites[t]=s
                used.add(s)
                break
        else: return
    cards={s:g for g,s in orig.items()}
    spare=iter(sorted(set(range(n))-orig.keys()))
    return dict(sites=[sites[t] for t in range(k)],
                deck=[cards[s] if s in cards else next(spare) for s in range(n)])

def forward(p,m,k=27,h=30):
    n=len(m)
    pool=IDPool()
    with Solver(name='g4') as sat:
        add=sat.add_clause
        def atmost(xs):
            if len(xs)>1: sat.append_formula(CardEnc.atmost(xs,1,vpool=pool))
        def one(xs):
            add(xs)
            atmost(xs)
            return xs
        def matrix(labels):
            rows={t:one([pool.id() for _ in m]) for t in labels}
            for col in zip(*rows.values()): atmost(list(col))
            return rows
        sites=matrix(range(k))
        orig=matrix(sorted(set(sum(p['glyphs'],[]))))
        add([sites[k-1][0]])
        bank=[pool.id() for _ in m]
        for x in range(n):
            add([-bank[x],-bank[x-1]])
            if m[x]==n-1: add([-bank[x]])
            for row in sites.values(): add([-row[x],bank[x]])
        choices=menu(p,k,h) if h is not None else {}
        flips={c:pool.id() for c in choices}
        replacements={t:pool.id() for ts in choices.values() for t in ts}
        if h is not None:
            one(list(flips.values()))
            one(list(replacements.values()))
        stream=iter(paths(p['crib'],m,k))
        for i,row in enumerate(p['glyphs']):
            for j,g in enumerate(row):
                clock,t,board=next(stream)
                assert j==clock
                c=i,j
                clause=[flips[c]] if c in flips else []
                for x,y in enumerate(board):
                    add(clause+[-sites[t][x],orig[g][y]])
                if c in flips:
                    add([-flips[c]]+[replacements[u] for u in choices[c]])
                    for u in choices[c]:
                        for x,y in enumerate(board):
                            add([-flips[c],-replacements[u],-sites[u][x],orig[g][y]])
        result={}
        while sat.solve():
            model=set(sat.get_model())
            def pick(d): return next(t for t,x in d.items() if x in model)
            def pos(d): return {t:pick(dict(enumerate(r))) for t,r in d.items()}
            w=complete(n,k,m,pos(sites),pos(orig))
            if h is None: return {None:w}
            c=pick(flips)
            t=pick(replacements)
            assert (*c,t) not in result
            result[*c,t]=w
            add([-flips[c],-replacements[t]])
        return result

def backslot(m,r,j,s,k):
    if len(m)==83 and k==27: return trace(m,r,j,s)
    for t in r[:j][::-1]:
        s=((m[s] if t==k-1 else s)+1)%len(m)
    return s

def reverse(p,m,k=27,h=30):
    # Build edges once. Omit the disputed edge then restore with a new endpoint.
    n=len(m)
    edges=defaultdict(list)
    lookup={}
    tokens=set()
    for i,r in enumerate(p['crib']):
        for j,t in enumerate(r):
            g=k+p['glyphs'][i][j]
            perm=[backslot(m,r,j,x,k) for x in range(n)]
            inv=[0]*n
            for x,y in enumerate(perm): inv[y]=x
            edges[t].append(((i,j),g,perm))
            edges[g].append(((i,j),t,inv))
            lookup[i,j]=(g,perm,inv)
            tokens.add(t)

    def visit(todo,fixed,occupied,taken,omit,other):
        while todo:
            u,x=todo.pop()
            if u in fixed:
                if x!=fixed[u]: return
                continue
            if u<k:
                if m[x]==n-1 or any((x+d)%n in occupied for d in (-1,0,1)): return
                occupied.add(x)
            else:
                if x in taken: return
                taken.add(x)
            fixed[u]=x
            for c,v,a in edges[u]:
                if c!=omit: todo.append((v,a[x]))
            if omit is not None:
                g,f,b=lookup[omit]
                if u==other: todo.append((g,f[x]))
                if u==g: todo.append((other,b[x]))
        left=tokens-fixed.keys()
        if left:
            u=max(left,key=lambda t:len(edges[t]))
            for x in range(1,n):
                w=visit([(u,x)],fixed.copy(),occupied.copy(),taken.copy(),omit,other)
                if w: return w
            return
        return complete(n,k,m,{t:x for t,x in fixed.items() if t<k},
                        {g-k:x for g,x in fixed.items() if g>=k})

    ans={}
    for c,ts in (menu(p,k,h) if h is not None else {None:[None]}).items():
        for u in ts:
            w=visit([(k-1,0)],{},set(),set(),c,u)
            if w: ans[None if c is None else (*c,u)]=w
    return ans

def replay(p,m,w):
    sites,deck=w['sites'],w['deck']
    n,k=len(m),len(sites)
    assert sorted(deck)==sorted(m)==list(range(n))
    assert len(set(sites))==k and sites[-1]==0
    assert all(0<=s<n and m[s]!=n-1 and (s+1)%n not in sites for s in sites)
    for r,wire in zip(p['crib'],p['glyphs'],strict=True):
        cards=deck[:]
        for j,(t,g) in enumerate(zip(r,wire,strict=True)):
            assert cards[sites[t]]==g==deck[backslot(m,r,j,sites[t],k)]
            cards=cards[1:]+cards[:1]
            if t==k-1: cards=[cards[x] for x in m]

def timed(fn,*args,limit=12):
    def expire(*args): raise TimeoutError
    prev=signal.signal(signal.SIGPROF,expire)
    start=cpu()
    signal.setitimer(signal.ITIMER_PROF,limit-.1)
    try:
        result=fn(*args)
    finally:
        signal.setitimer(signal.ITIMER_PROF,0)
        signal.signal(signal.SIGPROF,prev)
    duration=cpu()-start
    if duration>=limit: raise TimeoutError
    return result,round(duration,6)
