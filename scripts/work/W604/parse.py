"""Exact dedicated paired punctuation, with type names interchangeable."""
from collections import Counter, defaultdict
from itertools import permutations, combinations

def stack(row,p,q):
    """0 malformed, 1 flat or only like-type nesting, 2 unlike nesting."""
    opening={p[0]:p[1],q[0]:q[1]}
    ends=set(opening.values())
    pending=[]
    value=1
    for i,x in enumerate(row):
        if x in opening:
            if pending and pending[-1][0]!=opening[x]:
                value=2
            pending.append((opening[x],i))
        elif x in ends:
            if not pending: return 0
            match,j=pending.pop()
            if x!=match or i==j+1: return 0
    return 0 if pending else value

def grammar(row,p,q):
    # S := (ordinary | A S+ a | B S+ b)* , where S+ consumes >=1 item.
    def sequence(i,close):
        start=i
        nested=False
        while i<len(row):
            x=row[i]
            if x==p[1] or x==q[1]:
                if x!=close or i==start: raise ValueError
                return i+1,nested
            if x==p[0] or x==q[0]:
                end=p[1] if x==p[0] else q[1]
                i,child=sequence(i+1,end)
                if child or (close is not None and end!=close): nested=True
            else:
                i+=1
        if close is not None: raise ValueError
        return i,nested
    try:
        return 1+sequence(0,None)[1]
    except ValueError:
        return 0

def prefix(r,a,b):
    level=0
    for x in r:
        level+=(x==a)-(x==b)
        if level<0: return False
    return level==0

def disjoint(ps):
    for p,q in combinations(sorted(ps),2):
        if not set(p).intersection(q): yield p,q

def scan(rows,minimum=3):
    counts=list(map(Counter,rows))
    letters=sorted(set().union(*counts))
    vec={a:tuple(c[a] for c in counts) for a in letters}
    matched=[(a,b) for a,b in permutations(letters,2) if vec[a]==vec[b]]
    pref=[(a,b) for a,b in matched if all(prefix(r,a,b) for r in rows)]
    freq=[p for p in pref if sum(bool(n) for n in vec[p[0]])>=minimum]
    eligible=[(p,q) for p,q in disjoint(freq)
              if all(c[p[0]] or c[q[0]] for c in counts)]
    d=dict(equal=len(matched),equal_disjoint=sum(1 for _ in disjoint(matched)),
           prefix=len(pref),support=len(freq),disjoint=sum(1 for _ in disjoint(freq)),
           cover=len(eligible),balanced=0,nonempty=0,hits=0)
    hits=[]
    for p,q in eligible:
        close={p[0]:p[1],q[0]:q[1]}
        empty=any(close.get(x)==y for r in rows for x,y in zip(r,r[1:]))
        # Insert a neutral cell after each sign for the empty-allowed count.
        if all(stack([z for x in r for z in (x,-1)],p,q) for r in rows):
            d['balanced']+=1
        parsed=[stack(r,p,q) for r in rows]
        assert parsed==[grammar(r,p,q) for r in rows]
        if all(parsed):
            assert not empty
            d['nonempty']+=1
            if 2 in parsed: hits.append((p,q))
    d['hits']=len(hits)
    # Independent route: signed sparse panel sums by occurrence, no
    # prefix test. Grammar on every disjoint assignment surviving equality.
    positions=defaultdict(list)
    for i,r in enumerate(rows):
        for x in r: positions[x].append(i)
    groups=defaultdict(list)
    for x,where in positions.items(): groups[tuple(where)].append(x)
    pairs=[p for group in groups.values() for p in permutations(group,2)]
    assert sorted(pairs)==matched
    check=[]
    for a,b in pairs:
        for c,e in pairs:
            if a>=c or a==e or b in (c,e): continue
            states=[grammar(r,(a,b),(c,e)) for r in rows]
            if 0 in states or 2 not in states: continue
            if min(sum(x in r for r in rows) for x in (a,c))<minimum: continue
            if all(a in r or c in r for r in rows): check.append(((a,b),(c,e)))
    assert sorted(check)==hits
    return d,hits

def patterns(n,s=()):
    if len(s)==n:
        yield s
    else:
        for x in range(max(s,default=-1)+2):
            yield from patterns(n,s+(x,))

def tiny():
    from itertools import product
    states=Counter()
    for n in range(8):
        for r in product(range(5),repeat=n):
            t=stack(r,(0,1),(2,3))
            assert t==grammar(r,(0,1),(2,3))
            states[t]+=1
    words=trials=passed=0
    for n in range(8):
        for r in patterns(n):
            words+=1
            brute=[]
            for a,b,c,d in permutations(sorted(set(r)),4):
                if a>c: continue
                trials+=1
                if grammar(r,(a,b),(c,d))==2: brute.append(((a,b),(c,d)))
            assert scan([r],1)[1]==brute
            passed+=len(brute)
    return dict(states=states,patterns=words,trials=trials,hits=passed)
