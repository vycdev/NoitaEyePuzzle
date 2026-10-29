"""Independent certificate, product and member validators."""
from math import factorial,prod
from collections import deque

def verify_rooted(n,readers,actions,choices,parents):
    roots=set(readers)
    if set(parents)!=set(range(n)): return False
    for site in range(n):
        visited=set(); x=site
        while parents[x] is not None:
            if x in visited: return False
            visited.add(x)
            try: previous,letter=parents[x]
            except (ValueError,TypeError): return False
            if previous not in parents or not 0<=letter<len(actions) or len(choices[letter])!=1 or actions[letter][previous]!=x: return False
            x=previous
        if x not in roots: return False
    return True

def count_check(n,I,choices,count):
    if not set(I)<=set(range(n)): return False
    if any(len(set(c))!=len(c) or not c for c in choices): return False
    return factorial(n-len(I))*prod(len(c) for c in choices)==count

def equivalent(d1,a1,d2,a2,readers):
    # Exhaust the paired permutation state graph; outputs compared before action.
    start=(tuple(d1),tuple(d2)); seen={start}; q=deque([start])
    while q:
        x,y=q.popleft()
        if any(x[r]!=y[r] for r in readers): return False
        for u,v in zip(a1,a2):
            z=(tuple(x[u[i]] for i in range(len(x))),tuple(y[v[i]] for i in range(len(y))))
            if z not in seen: seen.add(z); q.append(z)
    return True

def menu_check(deck,actions,readers,words,menu):
    def enc(d,aa,w):
        out=[]
        for x in w:
            out.append(d[readers[x]]); d=tuple(d[aa[x][i]] for i in range(len(d)))
        return out
    return all(all(enc(deck,actions,w)==enc(d,aa,w) for w in words) for d,aa in menu)

def classify(input_ok,certificate_ok,physical_ok,full):
    if not input_ok: return 'BLOCKED_INPUT'
    if not certificate_ok or not physical_ok: return 'DISCREPANCY'
    return 'PASS' if full else 'UNKNOWN'

def scatter(deck,actions,readers,word):
    # Each card moves from old position x to inverse-action[x].
    d=list(deck); result=[]
    for a in word:
        result.append(d[readers[a]])
        inv=[0]*len(d)
        for target,source in enumerate(actions[a]): inv[source]=target
        updated=[None]*len(d)
        for source,card in enumerate(d): updated[inv[source]]=card
        d=updated
    return tuple(result)

def validate_component(shuffle,recipe,claimed,readers,reader):
    n=len(shuffle)
    if sorted(shuffle)!=list(range(n)) or len(recipe)==0: return False
    u=tuple(shuffle)
    for pair in recipe:
        if len(pair)!=2 or not 0<=pair[0]<pair[1]<n: return False
        p=list(range(n)); p[pair[0]],p[pair[1]]=p[pair[1]],p[pair[0]]
        u=tuple(u[p[i]] for i in range(n))
    return u==tuple(claimed) and all(u[r]!=reader for r in readers)

def verify_packet(n,I,choices,readers,actions,parents,count,deck,words,menu):
    if not count_check(n,I,choices,count): return False,False,False
    full=len(parents)==n
    if full and not verify_rooted(n,readers,actions,choices,parents): return False,False,full
    if not full: # A deficient certificate must still have valid rooted paths on its sites.
        subset=set(parents)
        if not set(readers)<=subset: return False,False,False
        for x in subset:
            seen=set(); y=x
            while parents[y] is not None:
                if y in seen: return False,False,False
                seen.add(y); p,a=parents[y]
                if p not in subset or len(choices[a])!=1 or actions[a][p]!=y: return False,False,False
                y=p
            if y not in readers: return False,False,False
    physical=all(all(scatter(deck,actions,readers,w)==scatter(d,aa,readers,w) for w in words) for d,aa in menu)
    return True,physical,full
