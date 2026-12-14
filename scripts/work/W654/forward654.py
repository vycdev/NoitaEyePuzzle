"""Insert explicitly. Fit token by token on all invariant clocks, then emit."""
from collections import defaultdict

def advance(board,move,space):
    b=board[1:]+board[:1]
    return tuple(b[x] for x in move) if space else b

def slots(t,reads,move,sites,roots):
    n=len(move)
    if t in sites:
        yield sites[t]
        return
    occupied=sites.values()
    for b,g in reads:
        if g in roots:
            choices=(b.index(roots[g]),)
            break
    else:
        choices=range(n)
    for x in choices:
        if move[x]!=n-1 and all((x+i)%n not in occupied for i in (-1,0,1)):
            yield x

def put(t,reads,m,sites,roots):
    for x in slots(t,reads,m,sites,roots):
        d=roots.copy()
        for b,g in reads:
            a=b[x]
            if g in d:
                if d[g]!=a: break
            elif a in d.values(): break
            else: d[g]=a
        else: yield sites|{t:x},d

def fixed(text,wire,m,k):
    if m[0]==len(m)-1: return
    facts=defaultdict(list)
    for row,w in zip(text,wire,strict=True):
        b=tuple(range(len(m)))
        for t,g in zip(row,w):
            facts[t].append((b,g))
            b=advance(b,m,t==k-1)
    def dfs(s,d,left):
        if not left:
            yield s,d
            return
        t=max(left,key=lambda a:(a in s,any(g in d for _,g in facts[a]),len(facts[a]),-a))
        for u,v in put(t,facts[t],m,s,d):
            yield from dfs(u,v,left-{t})
    yield from dfs({k-1:0},{},set(facts))

def key(m,k,s,d):
    # Slot zero is occupied. Free runs are paths, so taking the first
    # free vertex in each successive run attains maximum cardinality.
    n=len(m)
    avail=[t for t in range(k) if t not in s]
    s=s.copy()
    for x in range(1,n):
        if not avail: break
        if m[x]!=n-1 and all((x+i)%n not in s.values() for i in (-1,0,1)):
            s[avail.pop()]=x
    if avail: return
    deck=[None]*n
    for g,x in d.items(): deck[x]=g
    other=iter(sorted(set(range(n))-d.keys(),reverse=True))
    return dict(sites=[s[t] for t in range(k)],deck=[next(other) if g is None else g for g in deck])

def emit(m,k,b,tokens,glyphs,s,d):
    if not tokens: return key(m,k,s,d)
    t=tokens[0]
    for u,v in put(t,[(b,glyphs[0])],m,s,d):
        ans=emit(m,k,advance(b,m,t==k-1),tokens[1:],glyphs[1:],u,v)
        if ans: return ans

def search(text,wire,i,candidates,m,k,h):
    # text[i] contains only the invariant prefix. No original location.
    b=tuple(range(len(m)))
    for t in text[i]: b=advance(b,m,t==k-1)
    remaining=set(candidates)
    out={}
    for s,d in fixed(text,wire,m,k):
        for tail in sorted(remaining):
            w=emit(m,k,b,tail,wire[i][h:],s,d)
            if w:
                remaining.remove(tail)
                out[tail]=w
        if not remaining: break
    return out

def solve_panel(text,wire,i,obs,m,k,h):
    groups=defaultdict(list)
    for a,short in enumerate(obs):
        for j in range(h,len(short)+1):
            for t in range(k):
                tail=short[h:j]+(t,)+short[j:]
                groups[tail].append((a,j,t))
    fit=search(text,wire,i,groups,m,k,h)
    return {e:w for tail,w in fit.items() for e in groups[tail]}

def clean(text,wire,m,k):
    for s,d in fixed(text,wire,m,k):
        w=key(m,k,s,d)
        if w: return w
