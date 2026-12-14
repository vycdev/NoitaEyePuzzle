"""Unknown-order first-visit replay and the arbitrary permutation relaxation."""
from itertools import permutations, product
from functools import lru_cache
from collections import Counter
from common import C,GEN,OUT,P,S,I,bind,BOOKS,book,panels,random,time,write,indep,json

retrieve=bind(C.CDLL(str(GEN/'free_index.dylib')),'get_pairs',[S,I,S,S,I,I,P],I)
CAP=2000000

def first_pair(a,b):
    if not a or not b: return True
    p,x=a[0]
    q,y=b[0]
    for g in (x,p):
        if g<0 or g not in (q,y): continue
        if g==q==p and x!=y: continue
        return True
    return False

def emissions(word,wire,prev):
    d={}
    for c,x in zip(word,wire):
        d.setdefault(c,[]).append((prev,x))
        prev=x
    return {k:tuple(v) for k,v in d.items()}

def options(visits):
    # All legal distinct-card tape prefixes. An omitted first card means
    # precisely the preceding glyph was consumed before the observed one.
    def rec(t,acc):
        if t==len(visits):
            yield acc
            return
        p,x=visits[t]
        if x in acc: return
        yield from rec(t+1,acc+(x,))
        if p>=0 and p not in acc:
            yield from rec(t+1,acc+(p,x))
    yield from rec(0,())

def enumerate_heads(a,b):
    if not a: a,b=b,a
    # Index the left transcript by exact consumed list. If the second
    # transcript is empty, the first card alone suffices.
    if not b:
        return {r[0] for r in options(a)}
    left=list(options(a))
    if not left: return set()
    ends=set(left)
    prefixes={q[:j] for q in ends for j in range(1,len(q)+1)}
    return {r[0] for r in options(b) if r in prefixes or any(r[:i] in ends for i in range(1,len(r)+1))}

def states_heads(a,b):
    # Two independent stream readers. At a skip, lock that side to the
    # specified output for the next physical tape position.
    def edges(v,i,locked):
        if i==len(v): return None
        p,x=v[i]
        e={x:(i+1,False)}
        if p>=0 and not locked: e[p]=(i,True)
        return e
    def search(i,f,j,g,seen):
        s,t=edges(a,i,f),edges(b,j,g)
        if s is None and t is None: return True
        labels=(s if s is not None else t).keys()
        if t is not None: labels=labels & t.keys()
        ok=set()
        for x in labels:
            if x in seen: continue
            if search(*(s[x] if s else (i,f)),*(t[x] if t else (j,g)),seen|{x}):
                if seen: return True
                ok.add(x)
        return ok
    return search(0,False,0,False,set())

def inject(groups):
    owned={}
    def augment(i,seen):
        for c in groups[i]:
            if c in seen: continue
            seen.add(c)
            if c not in owned or augment(owned[c],seen):
                owned[c]=i
                return True
        return False
    return all(augment(i,set()) for i in range(len(groups)))

def branch(groups,taken=frozenset()):
    if not groups: return True
    g,*other=sorted(groups,key=lambda s:len(s-taken))
    return any(branch(other,taken|{x}) for x in g-taken)

@lru_cache(maxsize=200000)
def compare(a,b):
    first=enumerate_heads(a,b)
    assert first==states_heads(a,b)
    return frozenset(first)

def assess(a,b):
    groups=[]
    for c in a.keys()|b.keys():
        possible=compare(a.get(c,()),b.get(c,()))
        if not possible: return 0
        groups.append(possible)
    ok=inject(groups)
    assert ok==branch(groups)
    return 2 if ok else 1

def checks():
    # Up to two visits consumes at most four of five cards.
    rng=random.Random(710)
    n=5
    def sample():
        return tuple((p,rng.choice([x for x in range(n) if x!=p]))
                     for p in (rng.randrange(-1,n),rng.randrange(n)))
    def fits(v,q):
        i=0
        for p,x in v:
            if q[i]==p: i+=1
            if q[i]!=x: return False
            i+=1
        return True
    for _ in range(2000):
        a,b=sample(),sample()
        expected={t[0] for t in permutations(range(n)) if fits(a,t) and fits(b,t)}
        assert expected==compare(a,b)
    for _ in range(500):
        groups=[set(rng.sample(range(6),rng.randint(1,2))) for _ in range(6)]
        assert branch(groups)==inject(groups)==any(len(set(x))==6 for x in product(*groups))
    skips=0
    for lang in BOOKS:
        codes,_=book(lang)
        for rep in range(32):
            start=rng.randrange(len(codes)-130)
            text=codes[start:start+130]
            bank=[rng.sample(range(83),83) for _ in range(30)]
            slots=rng.sample(range(83),30)
            for x,tape in enumerate(bank):
                j=tape.index(slots[x])
                tape[0],tape[j]=tape[j],tape[0]
            prev=bank[text[0]][0]
            a,b=text[:32],text[66:98]
            u,v=bytes(indep.encode(bank,a,prev)),bytes(indep.encode(bank,b,prev))
            assert assess(emissions(a,u,prev),emissions(b,v,prev))==2
            # Force a repeat skip following a distinct letter, then verify the same
            # letter on an unskipped visit in the other reset.
            bank[0][1]=bank[1][0]
            if len(set(bank[0]))<83:
                j=bank[0].index(bank[0][1],2)
                bank[0][j]=next(iter(set(range(83))-set(bank[0])))
            x,y=[0,1,0],[0,0]
            c=indep.encode(bank,x,-1)
            assert c[-1]==bank[0][2]
            assert assess(emissions(x,c,-1),emissions(y,indep.encode(bank,y,-1),-1))==2
            skips+=1
            buff=(I*(2*10000))()
            m=retrieve(text,len(text),u,v,prev,10000,buff)
            assert 0<m<=67**2 and (0,66) in set(zip(buff[:2*m:2],buff[1:2*m:2]))
    return dict(permutations=2000*120,matching=500,first_skips=skips,repeat_skips=skips)

def analyze(text,f,u,v,expected):
    prev=-1 if f==1 else 5
    buff=(I*(2*CAP))()
    start=time.monotonic()
    n=retrieve(text,len(text),u,v,prev,CAP,buff)
    assert n<=CAP and n==expected[0]
    assert len(set(zip(buff[:2*n:2],buff[1:2*n:2])))==n
    print('pairs',n,time.monotonic()-start,flush=True)
    stats=Counter()
    for h in range(n):
        i,j=buff[2*h],buff[2*h+1]
        for k in (32,48,64):
            a=emissions(text[i:i+k],u,prev)
            b=emissions(text[j:j+k],v,prev)
            if not all(first_pair(a[c],b[c]) for c in a.keys()&b.keys()):
                assert k>32
                break
            stats['first'+str(k)]+=1
            if k==32:
                outcome=assess(a,b)
                stats[['impossible_tape','start_collision','possible'][outcome]]+=1
    assert [stats['first'+str(t)] for t in (32,48,64)]==expected
    return dict(counts=stats,seconds=time.monotonic()-start)

def main():
    start=time.monotonic()
    controls=checks()
    print(controls,flush=True)
    earlier=json.loads((OUT/'free.json').read_text())
    rows={}
    for lang in BOOKS:
        text,_=book(lang)
        for f,(u,v) in panels()[0].items():
            name=f'{lang}-c{f}'
            wanted=[r[1] for r in earlier['eye'][name]['rows']]
            rows[name]=analyze(text,f,u,v,wanted+[0]*(3-len(wanted)))
            print(name,rows[name],flush=True)
    write('private.json',dict(eye=rows,controls=controls,seconds=time.monotonic()-start))

if __name__=='__main__':
    main()
